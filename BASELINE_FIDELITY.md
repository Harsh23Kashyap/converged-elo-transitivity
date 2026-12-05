# Baseline fidelity

Written 2026-12-02 before the baseline ran. Only the Verdict section was added after the run.

## Reported

Table 1 of arXiv 2411.14483v2 (Section 4.2), share of transitive triples a ranker orders i > j > k:

| Ranker | Arena (57 models, 244,978 battles) | SLAM (11 models, 2,858 battles) |
|---|---|---|
| Bradley-Terry | 77.29% | 56.67% |
| Elo | 68.24% | 52.5% |
| Glicko | 56.54% | 53.33% |
| Markov | 51.38% | 51.67% |

The paper gives no triple denominators and does not state the Elo K or row order behind Table 1. The authors release battle data and ranker code but no rankings, logs or per-triple outputs, and the scoring loop in their code is commented out. So there is no released output to replay; the baseline is a rebuild.

## Ours

- Development slice: the SLAM file only (2,858 battles, 11 models). The Arena file is held out for the sealed extension and is not scored before the seal.
- Rankers: Elo and Bradley-Terry only. Glicko and Markov are not rebuilt.
- Triples: every ordered (i, j, k) where i beats j, j beats k and i beats k, each "beats" meaning a strict majority of decisive games. Ties are dropped and unplayed pairs count as 0.5 (not a win), as in the authors' get_p_matrix.
- Preserved: the ranker's scores satisfy s_i > s_j > s_k strictly.
- Elo setting A (main): K = 32, initial rating 1000, one pass in file order. This is the setting in the authors' transitivity.py; the paper does not confirm it was used for Table 1.
- Elo setting B (sensitivity): K = 2.285 (the authors' tuned SLAM value in utils.py), final ratings averaged over 100 shuffled orders, seed 0.
- Bradley-Terry: maximum likelihood by the MM update, ties as half a win each way. The authors fit an unregularised logistic regression; both target the same likelihood, so the order of the scores should agree.
- Code: own reimplementation in src/ranking.py; the authors' code has no license and is not copied.

## Tolerance

Stated before running:

1. Ordering (pass or fail): Bradley-Terry preserves a larger share than Elo setting A on SLAM.
2. Level (secondary): each of our two SLAM shares within 5 percentage points of Table 1 (Bradley-Terry 56.67%, Elo 52.5%).
3. If the SLAM triple count is 120, that supports the reading that Table 1 used 120 triples (both SLAM shares are multiples of 1/120). A different count is recorded, not forced.

A failure of item 1 means the rebuild does not reproduce the paper's claim, and the extension is redesigned before the seal. A failure of item 2 alone is recorded as a level discrepancy with the unknown Elo setting as the first suspect.

## Verdict

Filled 2026-12-02 after one run (`results/baseline-dev/baseline.json`, receipt `results/baseline-dev/receipt.json.gz`, 0.43 s wall clock). Evidence label: actual local execution, development slice only.

- Triples on SLAM: 120 (2,858 battles, 544 ties dropped from the win matrix). This matches the 1/120 granularity of Table 1.
- Bradley-Terry: 68 of 120 preserved, 56.67%. Table 1: 56.67%. Exact match.
- Elo setting B (K = 2.285, mean rating over 100 shuffled orders, seed 0): 63 of 120, 52.5%. Table 1: 52.5%. Exact match.
- Elo setting A (K = 32, one pass in file order): 51 of 120, 42.5%. 10 points below Table 1, outside tolerance.
- A single shuffled order at K = 2.285 preserves between 30.0% and 58.3% of triples across the 100 orders (mean 45.96%).
- Copeland (count of majority wins, strict ordering): 45 of 120, 37.5%. Many models share a win count, so strict ordering fails on ties.

Verdict: within tolerance. Item 1 passes (68 of 120 against 51 of 120 for setting A, and against 63 of 120 for setting B). Item 2 passes for Bradley-Terry and for Elo setting B, and fails for setting A. Item 3 holds (120 triples). The exact match makes setting B the most likely Table 1 setting, though the 52.5% depends on the shuffle seed and other seeds were not tried. Setting B becomes "paper Elo" in the protocol. The Arena column of Table 1 was not checked before the seal; it is a sealed secondary measure.

Limit found in the discriminating-power check (`results/power-dev/power.json`): under a battle bootstrap on SLAM (100 replicates, seed 11), Bradley-Terry beat paper Elo in 17 of 100 replicates, with a mean difference of -0.17 points (95% interval -5.7 to +6.1). The SLAM ordering in Table 1 is within resampling noise.
