# Protocol: does converged Elo close the Arena transitivity gap to Bradley-Terry?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 before any ranker was scored on the Arena file (see `results/exposure-ledger.md`). The seal in `results/freeze.json` covers this file, the runner, the shared module, the tests and the lockfile.

## Question

Table 1 of arXiv 2411.14483v2 reports that Bradley-Terry preserves 77.29% of transitive triples on Chatbot Arena against 68.24% for Elo, and explains the gap by Elo's dependence on match order. If Elo is run to convergence, so that order no longer matters, does the gap close?

## Hypothesis

H: on the Arena file, converged Elo preserves a share of transitive triples within 2 percentage points of Bradley-Terry. Mechanism: Elo with a shrinking K over shuffled passes is stochastic gradient ascent on the Bradley-Terry likelihood, so converged Elo ratings reach the Bradley-Terry maximum-likelihood point and order the models the same way, apart from near-tied pairs.

## Data

`data/chatbot_arena_full.jsonl` from https://github.com/daynauth/elo_paper at commit a6a7d768ab8d0f2f0d88e86ef9fafe796d7b573a, sha256 1f6c17b02a98d9e65efa6dde0ad0020f2f9c3c2bd96bd5b8c158e86fd3ab5bc9: 244,978 battles over 57 models, fields model1, model2, selected (a model name or "tie"). Ties stay in the rankers' fits as half a win each way and are dropped when deciding which model "beats" which, as in the authors' get_p_matrix.

## Evaluation cohort

Rule fixed now: every ordered triple (i, j, k) of the 57 models where i beats j, j beats k and i beats k, each "beats" meaning a strict majority of decisive games; unplayed pairs are not wins. The cohort is the full Arena file. A battle subsample would have the precision (see Analysis plan) but changes which pairs count as wins and so changes the estimand away from Table 1; the full file is the smallest cohort that keeps the estimand.

Development slice used before the seal: the SLAM file only (2,858 battles, 11 models, 120 triples). No Arena triple was counted before the seal.

## Methods

All in `src/ranking.py`, run by `scripts/run_extension.py`:

- Bradley-Terry: maximum likelihood by the MM update, log-strengths on the Elo axis.
- Paper Elo: K = 0.825 (the authors' tuned Arena value in utils.py), initial 1000, final ratings averaged over 100 shuffled orders. The same rule with K = 2.285 reproduced the SLAM Elo share in Table 1 exactly (63 of 120).
- Converged Elo (treatment): initial 1000, 30 shuffled passes, K = 8 / (1 + pass index), final ratings averaged over the last 10 passes.
- Preserved: s_i > s_j > s_k strictly.
- Seeds: full-data fits use seed 0; the bootstrap uses seed 1.

## Control

Bradley-Terry fit on the same battles. It is the strongest equally informed control: it uses every battle at once and is the paper's best ranker on this metric. Paper Elo is a second reference, not the control.

## Primary endpoint

D = share preserved by converged Elo minus share preserved by Bradley-Terry, on the Arena cohort. Numerical target: 95% bootstrap interval of D inside [-0.02, +0.02].

## Analysis plan

- Independent unit: the battle. Triples share models and pairs, so they are not independent; resampling battles with replacement and recomputing the triples, both fits and the shares in each replicate handles that clustering.
- Bootstrap: 50 replicates, seed 1, percentile 95% interval. 50 is a cost choice; with 50 replicates the percentile ends rest on about the 1st and 49th ordered values, which the result file states.
- Minimum detectable effect and precision floor: the interval half-width must be at most 1 point (half the margin). From the SLAM development slice, the bootstrap SD of D was 1.97 points over 2,858 battles. Scaling by the square root of the battle count projects an Arena SD of about 0.21 points and a half-width of about 0.4 points; reaching a 1 point half-width would need about 43,000 battles. This projection is an extrapolation from SLAM, not a measurement.
- Discordant-pair floor: the result reports triples preserved by only one of the two rankers. If fewer than 10 triples are discordant in total, D is reported with the note that the two rankers disagree on almost nothing, and the verdict still follows the interval rule.
- Equivalence margin for a tie: 2 points.
- Verdict rules (coded in `verdict()` in the runner): mechanism check failed gives inconclusive; interval inside the margin supports H; interval entirely below -0.02 or entirely above +0.02 refutes H; anything else is inconclusive.
- Mechanism check: on the full data, the Bradley-Terry log-likelihood of converged Elo ratings must be within 0.01% of the Bradley-Terry maximum. Kendall tau between the two rankings is reported alongside.

## Secondary measures

- Arena fidelity of Table 1: Bradley-Terry and paper Elo shares on the full file, against the reported 77.29% and 68.24%, with the same 5 point tolerance used on SLAM.
- Robustness of the paper's ordering: bootstrap interval of Bradley-Terry minus paper Elo, and the count of replicates (out of 50) where Bradley-Terry is ahead. On SLAM it was ahead in 17 of 100.
- Triple count on Arena (the paper gives none).

## Costs

CPU only. Estimated 10 to 20 minutes and under 1 GB of memory, from the SLAM timing of about 18 microseconds per Elo update; not measured on Arena. Run through `python3 -m prt heavy`.

## Rerun tolerance

A clean rerun with the same seeds and lockfile must reproduce every count in `result.json` exactly. With other seeds, the full-data shares must agree within 1 point and the verdict must not change.

## Failure handling

- The runner refuses to start if the seal is broken, the Arena hash differs, or `results/extension/` exists.
- A crash keeps `progress.jsonl` (one line per finished replicate); the failed directory is renamed with a suffix by hand, an AMENDMENT-1.md records why, and the run goes to a new directory.
- If a bootstrap replicate leaves a model with no wins, the Bradley-Terry fit diverges; that replicate is flagged `failed` in the result and left out of the interval, and more than 5 failed replicates out of 50 makes the primary verdict inconclusive.

## Validation scope

The rebuild matched Table 1 exactly on SLAM for Bradley-Terry and Elo, which validates the triple rule, the strict ordering and the Elo averaging on 11 models. It does not validate the Arena column, the paper's Glicko or Markov rankers, or the authors' logistic-regression Bradley-Terry (ours is the MM fit of the same likelihood). Unit tests cover the win matrix, ties, unplayed pairs, strict ordering, the Elo update, recovery of known Bradley-Terry strengths, and the runner's refusal rules.

## Unrun

- The Arena extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py .`
- Glicko and Markov rankers: not rebuilt.
- Other shuffle seeds for the SLAM paper-Elo match.
- Literature search for prior tests of converged Elo on this metric.
- Upstream Chatbot Arena and SLAM data terms.
