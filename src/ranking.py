"""Rankers and the transitivity-preserved score, reimplemented from Definition 3.1 and Section 4.2 of arXiv 2411.14483v2."""
import json

import numpy as np

CACHE_REPO = "../../cache/code-elo_paper-a6a7d76"
DATA_FILES = {
    "slam": (f"{CACHE_REPO}/data/response_set_v3.jsonl",
             "3e1869de75993b59776cae3052ec1df28df7453af67b8961c02dd725584c12ad"),
    "arena": (f"{CACHE_REPO}/data/chatbot_arena_full.jsonl",
              "1f6c17b02a98d9e65efa6dde0ad0020f2f9c3c2bd96bd5b8c158e86fd3ab5bc9"),
}


def load_battles(path):
    """Return (models, a, b, outcome) with outcome 1.0 if a won, 0.0 if b won, 0.5 for a tie."""
    rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
    models = sorted({r["model1"] for r in rows} | {r["model2"] for r in rows})
    idx = {m: i for i, m in enumerate(models)}
    a = np.array([idx[r["model1"]] for r in rows])
    b = np.array([idx[r["model2"]] for r in rows])
    out = np.array([1.0 if r["selected"] == r["model1"] else 0.0 if r["selected"] == r["model2"] else 0.5
                    for r in rows])
    return models, a, b, out


def win_counts(n, a, b, out):
    """w[i, j] = decisive wins of i over j; ties are dropped, as in the authors' get_p_matrix."""
    w = np.zeros((n, n))
    np.add.at(w, (a[out == 1.0], b[out == 1.0]), 1)
    np.add.at(w, (b[out == 0.0], a[out == 0.0]), 1)
    return w


def beats(w):
    """beats[i, j] is True when i won a strict majority of decisive games against j; unplayed pairs are 0.5, not a win."""
    total = w + w.T
    with np.errstate(invalid="ignore", divide="ignore"):
        p = np.where(total > 0, w / np.where(total > 0, total, 1), 0.5)
    return p > 0.5


def transitive_triples(bt):
    """All (i, j, k) with i beats j, j beats k and i beats k."""
    i, j = np.nonzero(bt)
    out = []
    for x, y in zip(i, j):
        ks = np.nonzero(bt[y] & bt[x])[0]
        out.extend((x, y, k) for k in ks)
    return np.array(out, dtype=int).reshape(-1, 3)


def preserved_mask(triples, scores):
    """Per-triple boolean: the score orders i > j > k strictly."""
    return (scores[triples[:, 0]] > scores[triples[:, 1]]) & (scores[triples[:, 1]] > scores[triples[:, 2]])


def preserved_share(triples, scores):
    """Share of triples the score orders i > j > k (strict). Scores may be (n,) or (r, n) for r rankings."""
    s = np.atleast_2d(scores)
    ok = (s[:, triples[:, 0]] > s[:, triples[:, 1]]) & (s[:, triples[:, 1]] > s[:, triples[:, 2]])
    return ok.mean(axis=1) if len(triples) else np.full(len(s), np.nan)


def elo(n, a, b, out, k, orders, init=1000.0, start=None):
    """Sequential Elo (base 10, scale 400) run once per row order; all orders advance together.

    orders: (r, m) integer array, each row a permutation of battle indices. Returns (r, n) final ratings.
    """
    r = orders.shape[0]
    rating = np.full((r, n), init) if start is None else start.copy()
    rows = np.arange(r)
    for t in range(orders.shape[1]):
        g = orders[:, t]
        ia, ib, o = a[g], b[g], out[g]
        ea = 1.0 / (1.0 + 10.0 ** ((rating[rows, ib] - rating[rows, ia]) / 400.0))
        d = k * (o - ea)
        rating[rows, ia] += d
        rating[rows, ib] -= d
    return rating


def bradley_terry(n, a, b, out, iters=10000, tol=1e-12):
    """Maximum-likelihood Bradley-Terry by the MM update (Hunter 2004); a tie counts as half a win each way.

    Returns log-strengths scaled to the Elo axis (400 / ln 10), centred at zero.
    """
    w = np.zeros((n, n))
    np.add.at(w, (a, b), out)
    np.add.at(w, (b, a), 1.0 - out)
    games = w + w.T
    wins = w.sum(axis=1)
    pi = np.ones(n)
    for _ in range(iters):
        denom = (games / (pi[:, None] + pi[None, :])).sum(axis=1)
        new = wins / denom
        new /= np.exp(np.log(new).mean())
        if np.max(np.abs(new - pi)) < tol:
            pi = new
            break
        pi = new
    lg = np.log(pi)
    return 400.0 / np.log(10.0) * (lg - lg.mean())


def copeland(bt):
    """Number of pairwise-majority wins: the ranking read straight off the win matrix."""
    return bt.sum(axis=1).astype(float)


def converged_elo(n, a, b, out, rng, replicates=1, epochs=30, k0=8.0, average_last=10, index_sets=None):
    """Elo as stochastic gradient ascent on the Bradley-Terry likelihood: shuffled epochs, K = k0 / (1 + epoch),
    final ratings averaged over the last epochs. index_sets (replicates, m) lets each replicate use its own battles."""
    m = len(a)
    base = np.tile(np.arange(m), (replicates, 1)) if index_sets is None else index_sets
    rating = np.full((replicates, n), 1000.0)
    acc = np.zeros_like(rating)
    for e in range(epochs):
        perm = np.argsort(rng.random(base.shape), axis=1)
        orders = np.take_along_axis(base, perm, axis=1)
        rating = elo(n, a, b, out, k0 / (1.0 + e), orders, start=rating)
        if e >= epochs - average_last:
            acc += rating
    return acc / average_last


def log_likelihood(scores, a, b, out):
    """Bradley-Terry log-likelihood of Elo-axis scores, ties as half a win each way."""
    d = (scores[a] - scores[b]) * np.log(10.0) / 400.0
    return float(np.sum(out * -np.logaddexp(0.0, -d) + (1.0 - out) * -np.logaddexp(0.0, d)))


def kendall_tau(x, y):
    """Kendall tau-a over all model pairs."""
    i, j = np.triu_indices(len(x), 1)
    return float(np.mean(np.sign(x[i] - x[j]) * np.sign(y[i] - y[j])))
