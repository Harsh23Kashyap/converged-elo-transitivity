"""Sealed extension run on Arena: converged Elo versus Bradley-Terry on transitive triples (PROTOCOL.md).

Usage: run_extension.py <package_dir>. Refuses to start if the seal is broken or results/extension/ exists.
"""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402
import ranking  # noqa: E402

MARGIN = 0.02
LL_REL_TOL = 1e-4
MAX_FAILED = 5
SETTINGS = {"bootstrap": 50, "bootstrap_seed": 1, "fit_seed": 0, "paper_elo_k": 0.825, "paper_elo_orders": 100,
            "epochs": 30, "k0": 8.0, "average_last": 10}


def preflight(pkg, out_dir):
    if not os.path.exists(os.path.join(pkg, "results/freeze.json")):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit(f"refusing to run: seal broken: {problems}")
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to run: {out_dir} exists; results are never overwritten")


def fit_all(n, a, b, out, rng, s):
    t = ranking.transitive_triples(ranking.beats(ranking.win_counts(n, a, b, out)))
    btl = ranking.bradley_terry(n, a, b, out)
    m = len(a)
    orders = np.stack([rng.permutation(m) for _ in range(s["paper_elo_orders"])])
    pe = ranking.elo(n, a, b, out, s["paper_elo_k"], orders).mean(axis=0)
    return t, btl, pe


def verdict(ci, mechanism_ok):
    if not mechanism_ok:
        return "inconclusive: mechanism check failed"
    if -MARGIN <= ci[0] and ci[1] <= MARGIN:
        return "supports H: equivalent within 2 points"
    if ci[1] < -MARGIN:
        return "refutes H: converged Elo below Bradley-Terry by more than 2 points"
    if ci[0] > MARGIN:
        return "refutes H: converged Elo above Bradley-Terry by more than 2 points"
    return "inconclusive: interval crosses the margin"


def analyse(models, a, b, out, s, progress=None):
    n, m = len(models), len(a)
    rng = np.random.default_rng(s["fit_seed"])
    t, btl, pe = fit_all(n, a, b, out, rng, s)
    ce = ranking.converged_elo(n, a, b, out, rng, epochs=s["epochs"], k0=s["k0"], average_last=s["average_last"])[0]
    ll_bt, ll_ce = ranking.log_likelihood(btl, a, b, out), ranking.log_likelihood(ce, a, b, out)
    full = {
        "triples": len(t),
        "preserved": {name: int(round(float(ranking.preserved_share(t, sc)[0]) * len(t)))
                      for name, sc in (("bradley_terry", btl), ("paper_elo", pe), ("converged_elo", ce))},
        "log_likelihood": {"bradley_terry": ll_bt, "converged_elo": ll_ce},
        "kendall_tau_converged_vs_bt": ranking.kendall_tau(ce, btl),
    }
    ok_ce, ok_bt = (ranking.preserved_mask(t, sc) for sc in (ce, btl))
    full["discordant"] = {"converged_only": int((ok_ce & ~ok_bt).sum()), "bradley_terry_only": int((ok_bt & ~ok_ce).sum())}
    full["share"] = {k: v / len(t) for k, v in full["preserved"].items()}
    mechanism_ok = (ll_bt - ll_ce) <= LL_REL_TOL * abs(ll_bt)

    brng = np.random.default_rng(s["bootstrap_seed"])
    idx = brng.integers(0, m, size=(s["bootstrap"], m))
    conv = ranking.converged_elo(n, a, b, out, brng, replicates=s["bootstrap"], epochs=s["epochs"], k0=s["k0"],
                                 average_last=s["average_last"], index_sets=idx)
    reps = []
    for r in range(s["bootstrap"]):
        ia, ib, o = a[idx[r]], b[idx[r]], out[idx[r]]
        tr, bt_r, pe_r = fit_all(n, ia, ib, o, brng, s)
        rec = {"replicate": r, "triples": len(tr), "failed": bool(not np.all(np.isfinite(bt_r))),
               "bradley_terry": float(ranking.preserved_share(tr, bt_r)[0]),
               "paper_elo": float(ranking.preserved_share(tr, pe_r)[0]),
               "converged_elo": float(ranking.preserved_share(tr, conv[r])[0])}
        reps.append(rec)
        if progress:
            progress(rec)
    good = [x for x in reps if not x["failed"]]
    failed = len(reps) - len(good)
    d = np.array([x["converged_elo"] - x["bradley_terry"] for x in good])
    g = np.array([x["bradley_terry"] - x["paper_elo"] for x in good])
    ci = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    call = verdict(ci, mechanism_ok) if failed <= MAX_FAILED else "inconclusive: too many failed replicates"
    return {
        "settings": s, "models": n, "battles": m, "full_data": full, "mechanism_check_passed": bool(mechanism_ok),
        "primary": {"endpoint": "converged_elo share minus bradley_terry share",
                    "point": full["share"]["converged_elo"] - full["share"]["bradley_terry"],
                    "bootstrap_mean": float(d.mean()), "ci95": ci, "margin": MARGIN,
                    "failed_replicates": failed, "verdict": call},
        "secondary": {"bt_minus_paper_elo_ci95": [float(np.percentile(g, 2.5)), float(np.percentile(g, 97.5))],
                      "replicates_bt_above_paper_elo": int((g > 0).sum()),
                      "table1_arena_reported": {"bradley_terry": 0.7729, "elo": 0.6824}},
        "replicates": reps,
    }


def main(pkg):
    out_dir = os.path.join(pkg, "results/extension")
    preflight(pkg, out_dir)
    path, digest = ranking.DATA_FILES["arena"]
    if integrity.sha256_file(path) != digest:
        raise SystemExit("refusing to run: Arena file hash mismatch")
    os.makedirs(out_dir)
    log = os.path.join(out_dir, "progress.jsonl")
    t0 = time.time()
    models, a, b, out = ranking.load_battles(path)
    result = analyse(models, a, b, out, SETTINGS, progress=lambda rec: integrity.append_progress(log, rec))
    result["seconds"] = round(time.time() - t0, 1)
    with integrity.open_new(os.path.join(out_dir, "result.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result[k] for k in ("full_data", "mechanism_check_passed", "primary", "secondary")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
