"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


CACHE_INPUTS = {"arena (cache)": os.path.join(PKG, "..", "..", "cache", "code-elo_paper-a6a7d76", "data", "chatbot_arena_full.jsonl")}
RESULT = "results/extension/result.json"
SHARE_KEYS = ("bradley_terry", "converged_elo", "paper_elo")


def project_results():
    res = json.load(open(os.path.join(PKG, RESULT)))
    val = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "clean rerun did not match"
    return {
        "source": {"result": RESULT, "result_sha256": sha256(os.path.join(PKG, RESULT)),
                   "validation_checks_passed": sum(1 for c in val["checks"] if c["ok"] is True),
                   "validation_checks": len(val["checks"]), "rerun_matched": rerun["matched"]},
        "battles": res["battles"],
        "settings": {k: res["settings"][k] for k in ("epochs", "k0", "average_last", "paper_elo_k", "paper_elo_orders")},
        "table1_arena_reported": res["secondary"]["table1_arena_reported"],
        "full_data": {"triples": res["full_data"]["triples"], "preserved": res["full_data"]["preserved"], "share": res["full_data"]["share"]},
        "primary": {k: res["primary"][k] for k in ("point", "ci95", "margin", "verdict")},
        "replicates": [{"replicate": r["replicate"], "triples": r["triples"], "failed": r["failed"], **{k: r[k] for k in SHARE_KEYS}}
                       for r in res["replicates"]],
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = CACHE_INPUTS.get(rel, os.path.join(PKG, rel))
            # The raw battle file lives in the shared cache, which a deploy build does not have.
            if not os.path.exists(path) and rel in CACHE_INPUTS:
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(project_results())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
