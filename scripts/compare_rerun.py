"""Compare a clean rerun with the sealed run, field by field, by the PROTOCOL.md rule: same seeds and lockfile must
reproduce every value exactly. Only "seconds" (wall time) is excluded. Writes results/rerun.json (exclusive create).

Usage: python3 compare_rerun.py <package_dir> <rerun_dir_name> <command run>
"""
import json
import os
import sys


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def main(pkg, name, command):
    a = json.load(open(os.path.join(pkg, "results/extension/result.json")))
    b = json.load(open(os.path.join(pkg, "results", name, "result.json")))
    pa = open(os.path.join(pkg, "results/extension/progress.jsonl")).read()
    pb = open(os.path.join(pkg, "results", name, "progress.jsonl")).read()
    excluded = ["seconds"]
    la = {p: v for p, v in leaves(a) if p not in excluded}
    lb = {p: v for p, v in leaves(b) if p not in excluded}
    diffs = [{"field": p, "sealed": la.get(p), "rerun": lb.get(p)} for p in sorted(set(la) | set(lb)) if la.get(p) != lb.get(p)]
    if pa != pb:
        diffs.append({"field": "progress.jsonl", "sealed": "differs", "rerun": "differs"})
    rec = {"label": "clean rerun", "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); "
           "python -B -s with PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1; new output directory results/" + name,
           "commands": [command], "compared": [f"results/extension/result.json vs results/{name}/result.json: {len(la)} leaf fields",
                                               "progress.jsonl byte for byte"],
           "excluded_fields": excluded, "tolerances": {"all compared fields": "exact (same seeds and lockfile)"},
           "methods_rerun": ["bradley_terry (control)", "paper_elo (reference)", "converged_elo (treatment)", "50 bootstrap replicates"],
           "seconds": {"sealed": a.get("seconds"), "rerun": b.get("seconds")},
           "matched": not diffs, "differences": diffs[:50], "n_differences": len(diffs)}
    with open(os.path.join(pkg, "results/rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_differences": len(diffs), "fields": len(la)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
