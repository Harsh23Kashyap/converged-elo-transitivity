import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import ranking  # noqa: E402


def _toy():
    # 0 beats 1 (2-1), 1 beats 2 (2-0), 0 beats 2 (1-0), one tie between 0 and 1
    a = np.array([0, 0, 1, 1, 1, 0, 0])
    b = np.array([1, 1, 0, 2, 2, 2, 1])
    out = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.5])
    return 3, a, b, out


def test_win_counts_drop_ties():
    n, a, b, out = _toy()
    w = ranking.win_counts(n, a, b, out)
    assert w[0, 1] == 2 and w[1, 0] == 1 and w[1, 2] == 2 and w[0, 2] == 1 and w.sum() == 6


def test_single_transitive_triple():
    n, a, b, out = _toy()
    t = ranking.transitive_triples(ranking.beats(ranking.win_counts(n, a, b, out)))
    assert t.tolist() == [[0, 1, 2]]


def test_cycle_has_no_transitive_triple():
    a, b, out = np.array([0, 1, 2]), np.array([1, 2, 0]), np.ones(3)
    assert len(ranking.transitive_triples(ranking.beats(ranking.win_counts(3, a, b, out)))) == 0


def test_unplayed_pair_is_not_a_win():
    a, b, out = np.array([0, 1]), np.array([1, 2]), np.ones(2)
    bt = ranking.beats(ranking.win_counts(3, a, b, out))
    assert not bt[0, 2] and not bt[2, 0]


def test_preserved_share_strict():
    t = np.array([[0, 1, 2]])
    assert ranking.preserved_share(t, np.array([3.0, 2.0, 1.0]))[0] == 1.0
    assert ranking.preserved_share(t, np.array([3.0, 3.0, 1.0]))[0] == 0.0
    assert ranking.preserved_share(t, np.array([[3.0, 2.0, 1.0], [1.0, 2.0, 3.0]])).tolist() == [1.0, 0.0]


def test_elo_matches_hand_update():
    r = ranking.elo(2, np.array([0]), np.array([1]), np.array([1.0]), k=32.0, orders=np.array([[0]]))
    assert r[0].tolist() == pytest.approx([1016.0, 984.0])


def test_elo_orders_run_independently():
    a, b, out = np.array([0, 0]), np.array([1, 1]), np.array([1.0, 0.0])
    r = ranking.elo(2, a, b, out, k=32.0, orders=np.array([[0, 1], [1, 0]]))
    assert r[0, 0] < 1000.0 < r[1, 0]


def test_bradley_terry_recovers_known_strengths():
    rng = np.random.default_rng(1)
    true = np.array([0.0, 1.0, 2.0])
    a = rng.integers(0, 3, 30000)
    b = (a + rng.integers(1, 3, 30000)) % 3
    p = 1.0 / (1.0 + np.exp(-(true[a] - true[b])))
    out = (rng.random(30000) < p).astype(float)
    s = ranking.bradley_terry(3, a, b, out) * np.log(10.0) / 400.0
    assert (s - s[0]).tolist() == pytest.approx([0.0, 1.0, 2.0], abs=0.06)


def test_copeland_counts_majority_wins():
    n, a, b, out = _toy()
    assert ranking.copeland(ranking.beats(ranking.win_counts(n, a, b, out))).tolist() == [2.0, 1.0, 0.0]
