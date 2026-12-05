"""Development-slice baseline on SLAM: Elo versus Bradley-Terry on transitive triples. Never reads the Arena file."""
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


def main(out_dir):
    path, digest = ranking.DATA_FILES["slam"]
    assert integrity.sha256_file(path) == digest, "SLAM file hash mismatch"
    t0 = time.time()
    models, a, b, out = ranking.load_battles(path)
    n, m = len(models), len(a)
    bt = ranking.beats(ranking.win_counts(n, a, b, out))
    triples = ranking.transitive_triples(bt)

    elo_a = ranking.elo(n, a, b, out, k=32.0, orders=np.arange(m)[None, :])[0]
    rng = np.random.default_rng(0)
    orders = np.stack([rng.permutation(m) for _ in range(100)])
    elo_b_runs = ranking.elo(n, a, b, out, k=2.285, orders=orders)
    elo_b = elo_b_runs.mean(axis=0)
    btl = ranking.bradley_terry(n, a, b, out)
    cop = ranking.copeland(bt)

    shares = {
        "bradley_terry": float(ranking.preserved_share(triples, btl)[0]),
        "elo_k32_file_order": float(ranking.preserved_share(triples, elo_a)[0]),
        "elo_k2.285_mean_of_100_orders": float(ranking.preserved_share(triples, elo_b)[0]),
        "copeland_reference": float(ranking.preserved_share(triples, cop)[0]),
    }
    per_order = ranking.preserved_share(triples, elo_b_runs)
    result = {
        "dataset": "slam", "battles": m, "models": n, "ties": int((out == 0.5).sum()),
        "triples": len(triples), "preserved_share": shares,
        "preserved_count": {k: int(round(v * len(triples))) for k, v in shares.items()},
        "elo_k2.285_single_order_share": {"min": float(per_order.min()), "max": float(per_order.max()),
                                          "mean": float(per_order.mean())},
        "seconds": round(time.time() - t0, 2),
    }
    with integrity.open_new(os.path.join(out_dir, "baseline.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
