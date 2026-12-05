# Findings

Paper: Ranking Unraveled (arXiv 2411.14483v2), Table 1, transitive triples preserved on Chatbot Arena. Question: if Elo is run to convergence so match order no longer matters, does its gap to Bradley-Terry close?

## Primary result

On the full Arena file (57 models, 244,978 battles, 10,714 transitive triples), converged Elo preserved 8,266 of 10,714 triples (77.15%). The control, Bradley-Terry fit on the same battles, preserved 8,281 of 10,714 (77.29%). The difference D is -0.14 points, with a bootstrap 95% interval of [-1.44, +0.98] points over 50 of 50 battle-resampling replicates (0 failed).

Verdict: inconclusive at the registered precision. The interval lies inside the 2 point equivalence margin, so the coded verdict rule returns "supports H: equivalent within 2 points". But its half-width is 1.21 points, above the 1 point precision floor set in the Analysis plan, and three times the 0.4 point projected from the SLAM development slice. With 50 replicates, the percentile ends rest on about the 1st and 49th ordered values.

Supporting checks on the full data:

- Mechanism check passed: the Bradley-Terry log-likelihood of the converged Elo ratings is 1.47 below the maximum of 161,138 (in absolute value), about 0.0009%, against a 0.01% limit.
- Kendall tau between the converged Elo and Bradley-Terry rankings is 0.996.
- The two rankers disagree on 59 triples: 22 preserved only by converged Elo and 37 only by Bradley-Terry, above the floor of 10.

## The paper's Elo setting

With the authors' tuned Arena value K = 0.825, ratings averaged over 100 shuffled orders, Elo preserved 8,059 of 10,714 triples (75.22%). Table 1 reports 68.24%. That is a 6.98 point difference, outside the 5 point tolerance used on SLAM, so our paper-Elo rebuild does not match the Arena column. Bradley-Terry does match it (77.29% here and in Table 1). This is a difference in setup: the paper's exact Arena Elo procedure (order handling, averaging or K) is not pinned down by what we read, and the same rule with K = 2.285 matched the SLAM column exactly (63 of 120 triples).

Bradley-Terry minus this paper Elo has a bootstrap 95% interval of [-0.47, +2.48] points, with Bradley-Terry ahead in 45 of 50 replicates.

## Baseline fidelity

On SLAM (11 models, 2,858 battles, 120 triples) the rebuild matched Table 1 exactly: Bradley-Terry 68 of 120, Elo 63 of 120 at K = 2.285 averaged over 100 orders. A single pass at K = 32 gave 51 of 120.

## Validation and rerun

A separate validator, which imports no producer code, recomputed from the raw Arena file the model, battle and triple counts, the Bradley-Terry preserved count, all 50 replicate triple counts and Bradley-Terry shares, D and both intervals: 23 of 23 checks pass, and 5 of 5 planted corruptions were rejected. A clean rerun in the same locked environment matched 336 of 336 compared fields exactly, plus the progress log byte for byte.

## What failed

- The precision floor: half-width 1.21 points against a 1 point floor.
- The Arena fidelity of paper Elo: 75.22% against 68.24% reported.
- The SLAM-based precision projection (0.4 points) underestimated the Arena half-width by a factor of three.

## Limits

- One dataset for the primary endpoint and one converged Elo schedule (30 passes, K = 8 / (1 + pass), last 10 passes averaged).
- Converged and paper Elo ratings are stochastic and were not stored, so their counts were not recomputed by the validator; they rest on the discordant-count identity and the exact rerun.
- Our Bradley-Terry is the MM fit of the likelihood, not the authors' logistic-regression fit; it gives the same Arena share as Table 1 (77.29%).
- Triples share models and pairs, so the battle bootstrap is the only uncertainty measure; it does not cover the choice of models in the file.
- Glicko and Markov rankers from the paper were not rebuilt.

## Unrun

- Other-seed tolerance check (full-data shares within 1 point, verdict unchanged): the sealed runner takes no seed argument, so it needs a new script before it can run.
- A larger bootstrap (more than 50 replicates) to test whether the half-width falls below 1 point.
- Other shuffle seeds for the SLAM paper-Elo match.
- Literature search for prior tests of converged Elo on this metric.
- Upstream Chatbot Arena and SLAM data terms.
