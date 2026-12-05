"""Discriminating-power check on the SLAM development slice: battle-bootstrap spread of the planned contrasts."""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402
import ranking  # noqa: E402

B, ORDERS, K_PAPER = 100, 100, 2.285


def main(out_dir):
    path, digest = ranking.DATA_FILES["slam"]
    assert integrity.sha256_file(path) == digest
    models, a, b, out = ranking.load_battles(path)
    n, m = len(models), len(a)
    rng = np.random.default_rng(11)
    idx = rng.integers(0, m, size=(B, m))
    conv = ranking.converged_elo(n, a, b, out, rng, replicates=B, index_sets=idx)
    rows = []
    for r in range(B):
        ia, ib, o = a[idx[r]], b[idx[r]], out[idx[r]]
        t = ranking.transitive_triples(ranking.beats(ranking.win_counts(n, ia, ib, o)))
        btl = ranking.bradley_terry(n, ia, ib, o)
        orders = np.stack([rng.permutation(m) for _ in range(ORDERS)])
        pe = ranking.elo(n, ia, ib, o, K_PAPER, orders).mean(axis=0)
        s_bt, s_pe, s_cv = (float(ranking.preserved_share(t, s)[0]) for s in (btl, pe, conv[r]))
        rows.append({"triples": len(t), "bt": s_bt, "paper_elo": s_pe, "conv_elo": s_cv})

    def summ(v):
        v = np.array(v)
        return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)),
                "ci95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]}

    result = {
        "dataset": "slam", "replicates": B, "battles": m,
        "triples": summ([x["triples"] for x in rows]),
        "bt_minus_paper_elo": summ([x["bt"] - x["paper_elo"] for x in rows]),
        "share_bt_gt_paper_elo": float(np.mean([x["bt"] > x["paper_elo"] for x in rows])),
        "conv_minus_bt": summ([x["conv_elo"] - x["bt"] for x in rows]),
    }
    with integrity.open_new(os.path.join(out_dir, "power.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
