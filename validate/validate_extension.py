"""Independent validator for results/extension/ (PROTOCOL.md and Table 1 of arXiv 2411.14483v2).

Recomputes from the raw Arena file: the triple count, the Bradley-Terry preserved count, every bootstrap replicate's
triple count and Bradley-Terry share, then the primary endpoint, its interval, the verdict and the secondary measures
from the stored replicate shares. Does not import the producer code. Four planted corruptions must each be rejected.

Usage: python3 validate/validate_extension.py <package_dir> [--dry]  (--dry prints without writing the record)
"""
import copy
import gzip
import hashlib
import json
import os
import sys

import numpy as np

# ELO_PAPER_DIR points at a clone of daynauth/elo_paper at a6a7d76; the sha256 check below still applies.
ARENA = os.path.join(os.environ.get("ELO_PAPER_DIR", "../../cache/code-elo_paper-a6a7d76"), "data", "chatbot_arena_full.jsonl")
ARENA_SHA = "1f6c17b02a98d9e65efa6dde0ad0020f2f9c3c2bd96bd5b8c158e86fd3ab5bc9"
MARGIN, LL_REL_TOL, MAX_FAILED, N_BOOT, BOOT_SEED = 0.02, 1e-4, 5, 50, 1
EPS = 1e-12


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    names, a, b, w = {}, [], [], []
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            i = names.setdefault(r["model1"], len(names))
            j = names.setdefault(r["model2"], len(names))
            a.append(i)
            b.append(j)
            w.append(0 if r["selected"] == "tie" else (1 if r["selected"] == r["model1"] else 2))
    return len(names), np.array(a), np.array(b), np.array(w)


def tallies(n, a, b, w):
    """Decisive win counts and half-tie-weighted win counts, each [winner, loser]."""
    dec = np.zeros((n, n))
    np.add.at(dec, (a[w == 1], b[w == 1]), 1)
    np.add.at(dec, (b[w == 2], a[w == 2]), 1)
    tie = np.zeros((n, n))
    np.add.at(tie, (a[w == 0], b[w == 0]), 0.5)
    np.add.at(tie, (b[w == 0], a[w == 0]), 0.5)
    return dec, dec + tie


def bt_fit(soft, iters=20000, tol=1e-13):
    """Bradley-Terry maximum likelihood by the MM update (Hunter 2004) on half-tie-weighted wins."""
    games = soft + soft.T
    wins = soft.sum(axis=1)
    p = np.ones(len(soft))
    for _ in range(iters):
        denom = (games / (p[:, None] + p[None, :])).sum(axis=1)
        new = wins / denom
        new /= np.exp(np.log(new).mean())
        if np.max(np.abs(np.log(new) - np.log(p))) < tol:
            p = new
            break
        p = new
    return np.log(p)


def triples_and_preserved(dec, score):
    beats = (dec > dec.T).astype(np.int64)
    t = int(((beats @ beats) * beats).sum())
    if score is None:
        return t, None
    above = (score[:, None] - score[None, :] > EPS).astype(np.int64)
    k = beats * above
    return t, int(((k @ k) * beats).sum())


def recompute(pkg):
    n, a, b, w = load(ARENA)
    dec, soft = tallies(n, a, b, w)
    t, p_bt = triples_and_preserved(dec, bt_fit(soft))
    m = len(a)
    idx = np.random.default_rng(BOOT_SEED).integers(0, m, size=(N_BOOT, m))
    reps = []
    for r in range(N_BOOT):
        d_r, s_r = tallies(n, a[idx[r]], b[idx[r]], w[idx[r]])
        ok = bool(np.all(s_r.sum(axis=1) > 0))
        tr, pr = triples_and_preserved(d_r, bt_fit(s_r) if ok else None)
        reps.append({"triples": tr, "bt_share": (pr / tr) if ok else None, "failed": not ok})
    return {"models": n, "battles": m, "triples": t, "bt_preserved": p_bt, "replicates": reps}


def verdict(ci, mech):
    if not mech:
        return "inconclusive: mechanism check failed"
    if -MARGIN <= ci[0] and ci[1] <= MARGIN:
        return "supports H: equivalent within 2 points"
    if ci[1] < -MARGIN:
        return "refutes H: converged Elo below Bradley-Terry by more than 2 points"
    if ci[0] > MARGIN:
        return "refutes H: converged Elo above Bradley-Terry by more than 2 points"
    return "inconclusive: interval crosses the margin"


def checks(res, progress, receipt_stdout, rc):
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    fd, pr, reps = res["full_data"], res["primary"], res["replicates"]
    add("model and battle counts", res["models"] == rc["models"] and res["battles"] == rc["battles"],
        f"{res['models']} models, {res['battles']} battles; recomputed {rc['models']}, {rc['battles']}")
    add("full-data triple count", fd["triples"] == rc["triples"], f"{fd['triples']} vs recomputed {rc['triples']}")
    add("full-data Bradley-Terry preserved count", fd["preserved"]["bradley_terry"] == rc["bt_preserved"],
        f"{fd['preserved']['bradley_terry']} vs recomputed {rc['bt_preserved']}")
    add("shares equal preserved over triples",
        all(abs(fd["share"][k] - fd["preserved"][k] / fd["triples"]) < 1e-12 for k in fd["preserved"]), "")
    add("discordant identity", fd["preserved"]["converged_elo"] - fd["preserved"]["bradley_terry"]
        == fd["discordant"]["converged_only"] - fd["discordant"]["bradley_terry_only"],
        f"{fd['preserved']['converged_elo']} - {fd['preserved']['bradley_terry']} vs "
        f"{fd['discordant']['converged_only']} - {fd['discordant']['bradley_terry_only']}")
    add("discordant counts within bounds", fd["discordant"]["converged_only"] <= fd["preserved"]["converged_elo"]
        and fd["discordant"]["bradley_terry_only"] <= fd["preserved"]["bradley_terry"], "")
    add("primary point estimate", abs(pr["point"] - (fd["share"]["converged_elo"] - fd["share"]["bradley_terry"])) < 1e-12,
        f"{pr['point']}")
    add("replicate split: 50 replicates indexed 0 to 49 in order",
        len(reps) == N_BOOT and [x["replicate"] for x in reps] == list(range(N_BOOT)), "")
    add("progress.jsonl equals the replicate list", progress == reps, f"{len(progress)} lines")
    add("replicate triple counts recomputed",
        all(x["triples"] == y["triples"] for x, y in zip(reps, rc["replicates"])), "50 of 50 compared")
    bt_diff = max(abs(x["bradley_terry"] - y["bt_share"]) for x, y in zip(reps, rc["replicates"]) if y["bt_share"] is not None)
    add("replicate Bradley-Terry shares recomputed", bt_diff < 1e-9, f"max abs difference {bt_diff:.3g}")
    add("failed flags recomputed", all(x["failed"] == y["failed"] for x, y in zip(reps, rc["replicates"])), "")
    good = [x for x in reps if not x["failed"]]
    d = np.array([x["converged_elo"] - x["bradley_terry"] for x in good])
    g = np.array([x["bradley_terry"] - x["paper_elo"] for x in good])
    ci = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    add("failed replicate count", pr["failed_replicates"] == len(reps) - len(good), f"{pr['failed_replicates']}")
    add("bootstrap mean of D", abs(pr["bootstrap_mean"] - d.mean()) < 1e-12, f"{d.mean()}")
    add("95% percentile interval of D", np.allclose(pr["ci95"], ci, atol=1e-12, rtol=0), f"{ci}")
    mech = (fd["log_likelihood"]["bradley_terry"] - fd["log_likelihood"]["converged_elo"]) <= LL_REL_TOL * abs(
        fd["log_likelihood"]["bradley_terry"])
    add("mechanism check flag", res["mechanism_check_passed"] == mech, f"{mech}")
    call = verdict(ci, mech) if len(reps) - len(good) <= MAX_FAILED else "inconclusive: too many failed replicates"
    add("verdict follows the coded rule", pr["verdict"] == call, call)
    add("secondary interval", np.allclose(res["secondary"]["bt_minus_paper_elo_ci95"],
                                          [np.percentile(g, 2.5), np.percentile(g, 97.5)], atol=1e-12, rtol=0), "")
    add("secondary count of replicates with Bradley-Terry ahead",
        res["secondary"]["replicates_bt_above_paper_elo"] == int((g > 0).sum()), f"{int((g > 0).sum())} of {len(g)}")
    add("Table 1 reported values", res["secondary"]["table1_arena_reported"] == {"bradley_terry": 0.7729, "elo": 0.6824}, "")
    add("receipt stdout matches result.json",
        json.loads(receipt_stdout) == {k: res[k] for k in ("full_data", "mechanism_check_passed", "primary", "secondary")}, "")
    return out


def corrupt(res, progress, kind):
    r, p = copy.deepcopy(res), copy.deepcopy(progress)
    if kind == "reorder replicates":
        r["replicates"][0], r["replicates"][1] = r["replicates"][1], r["replicates"][0]
    elif kind == "change one Bradley-Terry score":
        r["replicates"][3]["bradley_terry"] += 0.001
        p[3]["bradley_terry"] += 0.001
    elif kind == "drop one replicate (membership change)":
        r["replicates"].pop(7)
        p.pop(7)
    elif kind == "swap ranker labels (label flip)":
        pr = r["full_data"]["preserved"]
        pr["bradley_terry"], pr["converged_elo"] = pr["converged_elo"], pr["bradley_terry"]
    elif kind == "flip a failed flag":
        r["replicates"][5]["failed"] = True
        p[5]["failed"] = True
    return r, p


def main(pkg, dry=False):
    rpath = os.path.join(pkg, "results/extension/result.json")
    ppath = os.path.join(pkg, "results/extension/progress.jsonl")
    cpath = os.path.join(pkg, "results/extension-receipt.json.gz")
    res = json.load(open(rpath))
    progress = [json.loads(x) for x in open(ppath) if x.strip()]
    receipt = json.load(gzip.open(cpath))
    data_ok = sha(ARENA) == ARENA_SHA
    rc = recompute(pkg)
    cs = [{"name": "Arena file sha256 matches PROTOCOL.md", "ok": data_ok, "detail": ARENA_SHA}]
    cs += [{"name": "receipt return code 0", "ok": receipt["returncode"] == 0, "detail": ""}]
    cs += checks(res, progress, receipt["stdout"], rc)
    tests = []
    for kind in ("reorder replicates", "change one Bradley-Terry score", "drop one replicate (membership change)",
                 "swap ranker labels (label flip)", "flip a failed flag"):
        r, p = corrupt(res, progress, kind)
        try:
            bad = [c["name"] for c in checks(r, p, receipt["stdout"], rc) if not c["ok"]]
        except Exception as e:  # a crash on corrupted input also counts as rejection
            bad = [f"error: {type(e).__name__}"]
        tests.append({"name": kind, "rejected": bool(bad), "caught_by": bad})
    fd = res["full_data"]
    rec = {
        "validator": "validate/validate_extension.py",
        "inputs": {os.path.relpath(x, pkg): sha(x) for x in (rpath, ppath, cpath)} | {"arena (cache)": sha(ARENA)},
        "passed": all(c["ok"] for c in cs) and all(t["rejected"] for t in tests),
        "checks": cs,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": fd["share"]["converged_elo"] - fd["share"]["bradley_terry"],
                       "primary_ci95": [float(x) for x in np.percentile(
                           [x["converged_elo"] - x["bradley_terry"] for x in res["replicates"] if not x["failed"]], [2.5, 97.5])],
                       "triples": rc["triples"], "bradley_terry_preserved": rc["bt_preserved"],
                       "replicate_triples": [x["triples"] for x in rc["replicates"]]},
        "not_recomputed": "converged Elo and paper Elo ratings are stochastic and not stored, so their preserved counts, "
                          "replicate shares, log-likelihoods and Kendall tau are checked only through identities and the clean rerun",
    }
    if not dry:
        with open(os.path.join(pkg, "results/extension-validation.json"), "x") as f:
            json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed_checks": [c for c in cs if not c["ok"]],
                      "corruption_tests": [(t["name"], t["rejected"]) for t in tests]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], dry="--dry" in sys.argv[2:])
