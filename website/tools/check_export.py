"""Check an exported resample record against the site's data.json and claims.json. Exit 1 on any mismatch.

Usage, from the package folder: python3 website/tools/check_export.py <export.json>
"""
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
RANKERS = ("bradley_terry", "converged_elo", "paper_elo")


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def close(a, b):
    return abs(a - b) < 1e-12


def check(rec, data):
    problems = []
    if rec.get("schema") != 1 or rec.get("kind") != "arena resample record":
        problems.append("not an arena resample record")
    if rec.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match this site's data.json")
    if rec.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in claims.json")
    reps = {r["replicate"]: r for r in data["replicates"]}
    mine = rec.get("replicate", {})
    if reps.get(mine.get("replicate")) != mine:
        problems.append("replicate values differ from data.json")
        return problems
    if not close(rec.get("d_converged_minus_bt", 1e9), mine["converged_elo"] - mine["bradley_terry"]):
        problems.append("d_converged_minus_bt is not converged_elo minus bradley_terry")
    cmp = rec.get("compare_with", {})
    if cmp.get("full_data"):
        if cmp.get("share") != data["full_data"]["share"] or cmp.get("triples") != data["full_data"]["triples"]:
            problems.append("full-data comparison differs from data.json")
        other = data["full_data"]["share"]
    elif "replicate" in cmp and reps.get(cmp["replicate"].get("replicate")) == cmp["replicate"]:
        other = cmp["replicate"]
    else:
        problems.append("comparison target missing or differs from data.json")
        return problems
    for k in RANKERS:
        if not close(rec.get("change_vs_compare", {}).get(k, 1e9), mine[k] - other[k]):
            problems.append(f"change_vs_compare.{k} is wrong")
    return problems


def main():
    rec = json.load(open(sys.argv[1]))
    problems = check(rec, load_data())
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
