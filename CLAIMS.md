# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root.

## C1

On the full Chatbot Arena file (57 models, 244,978 battles), 10,714 ordered triples are transitive.

- Label: separately implemented local validation
- Evidence: results/extension/result.json#/models, results/extension/result.json#/battles, results/extension/result.json#/full_data/triples, results/extension-validation.json#/checks
- Display values: 57, 244,978, 10,714

## C2

Converged Elo preserved 8,266 of 10,714 triples (77.15%); Bradley-Terry, the control, preserved 8,281 of 10,714 (77.29%).

- Label: clean rerun
- Evidence: results/extension/result.json#/full_data/preserved, results/rerun.json#/matched
- Display values: 8,266, 10,714, 77.15%, 8,281, 77.29%

## C3

The difference is -0.14 points, with a bootstrap 95% interval of [-1.44, +0.98] points over 50 of 50 replicates.

- Label: separately implemented local validation
- Evidence: results/extension/result.json#/primary/point, results/extension/result.json#/primary/ci95, results/extension/result.json#/primary/failed_replicates, results/extension-validation.json#/checks
- Display values: -0.14, 95%, -1.44, +0.98, 50

## C4

The result is inconclusive at the registered precision: the interval sits inside the 2 point margin, but its half-width of 1.21 points is above the 1 point floor.

- Label: actual local execution
- Evidence: PROTOCOL.md#Analysis plan, results/extension/result.json#/primary/ci95, results/extension/result.json#/primary/verdict
- Display values: 2, 1.21, 1

## C5

The two rankings have a Kendall tau of 0.996 and disagree on 59 triples: 22 preserved only by converged Elo and 37 only by Bradley-Terry.

- Label: clean rerun
- Evidence: results/extension/result.json#/full_data/kendall_tau_converged_vs_bt, results/extension/result.json#/full_data/discordant
- Display values: 0.996, 59, 22, 37

## C6

The converged Elo ratings reach a Bradley-Terry log-likelihood within about 0.0009% of the maximum.

- Label: clean rerun
- Evidence: results/extension/result.json#/full_data/log_likelihood, results/extension/result.json#/mechanism_check_passed
- Display values: 0.0009%

## C7

With the authors' K = 0.825, our Elo rebuild preserved 8,059 of 10,714 triples (75.22%) against 68.24% in Table 1, so it does not match the paper's Arena Elo setup.

- Label: clean rerun
- Evidence: results/extension/result.json#/full_data/preserved/paper_elo, results/extension/result.json#/secondary/table1_arena_reported, results/rerun.json#/matched
- Display values: 0.825, 8,059, 10,714, 75.22%, 68.24%, 1

## C8

On SLAM the rebuild matched Table 1 exactly: Bradley-Terry 68 of 120 triples and Elo 63 of 120 at K = 2.285.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline-dev
- Display values: 68, 120, 63, 2.285, 1

## C9

Bradley-Terry minus the rebuilt paper Elo has a 95% interval of [-0.47, +2.48] points, with Bradley-Terry ahead in 45 of 50 replicates.

- Label: separately implemented local validation
- Evidence: results/extension/result.json#/secondary/bt_minus_paper_elo_ci95, results/extension/result.json#/secondary/replicates_bt_above_paper_elo
- Display values: 95%, -0.47, +2.48, 45, 50

## C10

A clean rerun in the same locked environment matched 336 of 336 compared fields exactly.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/compared
- Display values: 336

## C11

Not yet run: an other-seed check, a larger bootstrap, and the Glicko and Markov rankers.

- Label: unrun
- Evidence: PROTOCOL.md#Unrun, CONTINUATION.md
- Display values: none
