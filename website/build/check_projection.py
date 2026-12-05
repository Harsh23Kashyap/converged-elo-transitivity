"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    res = json.load(open(os.path.join(PKG, "results", "extension", "result.json")))
    for key in ("triples", "preserved", "share"):
        if data["full_data"][key] != res["full_data"][key]:
            problems.append(f"full_data.{key} differs from result.json")
    for key in ("point", "ci95", "margin", "verdict"):
        if data["primary"][key] != res["primary"][key]:
            problems.append(f"primary.{key} differs from result.json")
    if data["battles"] != res["battles"] or data["table1_arena_reported"] != res["secondary"]["table1_arena_reported"]:
        problems.append("battles or Table 1 values differ from result.json")
    for key, value in data["settings"].items():
        if res["settings"][key] != value:
            problems.append(f"settings.{key} differs from result.json")
    if len(data["replicates"]) != len(res["replicates"]):
        problems.append("replicate count differs")
    for mine, theirs in zip(data["replicates"], res["replicates"]):
        for key, value in mine.items():
            if theirs.get(key) != value:
                problems.append(f"replicate {theirs['replicate']} {key} differs")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
