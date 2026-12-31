# Converged Elo and transitive triples on Chatbot Arena

A reproduction and one extension of Table 1 in "Ranking Unraveled: Recipes for LLM Rankings in Head-to-Head AI Combat" (Daynauth, Clarke, Flautner, Tang and Mars, arXiv 2411.14483v2). The paper scores ranking methods by the share of transitive triples a ranking keeps.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/converged-elo-transitivity/)
- [GitHub repository](https://github.com/Harsh23Kashyap/converged-elo-transitivity)

## Question

How closely does multi-pass Elo match Bradley–Terry on the share of transitive triples preserved?

## Finding

On the full Arena file (57 models, 244,978 battles, 10,714 transitive triples), converged Elo kept 8,266 of 10,714 triples (77.15%). The control, Bradley-Terry fit on the same battles, kept 8,281 of 10,714 (77.29%). The difference is -0.14 points, with a bootstrap 95% interval of [-1.44, +0.98] points over 50 of 50 replicates.

Verdict: inconclusive at the registered precision. The interval sits inside the 2 point equivalence margin, but its half-width of 1.21 points is above the 1 point floor fixed before the run.

## What was reproduced, extended and measured

- Reproduced: on SLAM (11 models, 2,858 battles, 120 triples) the rebuild matched Table 1 exactly, Bradley-Terry 68 of 120 and Elo 63 of 120 at K = 2.285. On Arena, Bradley-Terry matched Table 1 (77.29%).
- Not reproduced: Elo with the authors' Arena K = 0.825 kept 8,059 of 10,714 (75.22%) against 68.24% in Table 1. We read this as a difference in Elo setup that the paper does not pin down, not as an error in the paper.
- Extended: converged Elo (30 passes, K = 8 / (1 + pass), last 10 passes averaged), compared with Bradley-Terry under a sealed protocol (`PROTOCOL.md`, `results/freeze.json`).
- Checked: a separate validator recomputed the counts, all 50 replicates and both intervals from the raw file (23 of 23 checks pass, 5 of 5 planted corruptions rejected). A clean rerun matched 336 of 336 compared fields.
- The site (`website/`) shows the result, the control and each of the 50 resamples, with an export of any resample record.

## Install and run

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests          # 15 tests
environment/.venv/bin/python scripts/run_extension.py .  # sealed Arena run, about 10 minutes on a laptop CPU
environment/.venv/bin/python validate/validate_extension.py .
environment/.venv/bin/python scripts/rerun_extension.py . rerun-2
```

`scripts/compare_rerun.py . <rerun folder> "<command>"` compares a rerun with the first run and rewrites `results/rerun.json`, so point it at a new folder and keep the first record.

The battle files come from https://github.com/daynauth/elo_paper at commit a6a7d768ab8d0f2f0d88e86ef9fafe796d7b573a; see `environment/README.md` for the data path and checksums.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview   # serves on 127.0.0.1
```

## Evidence labels

Each claim in `CLAIMS.md` and `claims.json` carries one label: `actual local execution`, `separately implemented local validation`, `clean rerun` or `unrun`.

## Limits

- One dataset for the primary endpoint and one converged Elo schedule.
- Converged and paper Elo ratings are stochastic and were not stored, so the validator checks their counts through identities and the exact rerun, not by refitting.
- Our Bradley-Terry is an MM fit of the likelihood, not the authors' logistic regression; it gives the same Arena share.
- The battle bootstrap does not cover the choice of models in the file.
- Not run: an other-seed check, a bootstrap larger than 50 replicates, the Glicko and Markov rankers, a literature search, and a check of the upstream data terms.

## Licenses and credits

Our code is MIT (`LICENSE`). The paper and its battle files belong to their authors; the repository has no license, so none of its code is copied here and only aggregate counts are published. See `DATA_AND_LICENSES.md`, `THIRD_PARTY_NOTICES.md` and `SOURCES.md`.

The results come from the recorded local runs. It is not affiliated with or endorsed by the paper's authors or the University of Michigan.
