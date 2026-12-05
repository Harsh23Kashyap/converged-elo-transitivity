"""Clean rerun of the sealed extension into a new directory (PROTOCOL.md, Rerun tolerance).

Usage: python -B rerun_extension.py <package_dir> <new_out_dir_name>. Calls the sealed runner's analyse() with the
sealed SETTINGS; only the output directory differs. Refuses to start if the seal is broken or the directory exists.
"""
import json
import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run_extension as rx  # noqa: E402


def main(pkg, name):
    out_dir = os.path.join(pkg, "results", name)
    rx.preflight(pkg, out_dir)
    path, digest = rx.ranking.DATA_FILES["arena"]
    if os.environ.get("ELO_PAPER_DIR"):
        path = os.path.join(os.environ["ELO_PAPER_DIR"], "data", "chatbot_arena_full.jsonl")
    if rx.integrity.sha256_file(path) != digest:
        raise SystemExit("refusing to run: Arena file hash mismatch")
    os.makedirs(out_dir)
    log = os.path.join(out_dir, "progress.jsonl")
    t0 = time.time()
    models, a, b, out = rx.ranking.load_battles(path)
    result = rx.analyse(models, a, b, out, rx.SETTINGS, progress=lambda rec: rx.integrity.append_progress(log, rec))
    result["seconds"] = round(time.time() - t0, 1)
    with rx.integrity.open_new(os.path.join(out_dir, "result.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result["primary"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
