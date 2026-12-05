# Ideas

## Candidates

1. Converged Elo. Run Elo as stochastic gradient ascent to convergence (shuffled passes, K shrinking each pass, ratings averaged over the last passes) and test whether it closes the Arena gap to Bradley-Terry. Mechanism: both target the same likelihood. Cost: minutes of CPU.
2. Uncertainty for Table 1. Battle-bootstrap intervals for each ranker's preserved share and for the Bradley-Terry minus Elo difference on both datasets. Mechanism: sampling noise in near-tied pairs. Cost: minutes of CPU. Folded into candidate 1 as a secondary measure.
3. Tie-aware metric. Score a triple as half preserved when the ranker ties two of its models, and report denominators. Mechanism: strict ordering penalises rankers with integer scores (Copeland preserved 45 of 120 on SLAM, largely from shared win counts). Cost: trivial; changes the metric, so it would need its own rationale.
4. Low-data models. Split Arena triples by whether they contain a model with fewer than the median battle count, and compare rankers on each part. Mechanism: sequential Elo at small K may not move late-added models far enough from the start rating. Cost: trivial once candidate 1 runs.

## Novelty check

Not searched (quick depth). The closest work already met in the reading is the Chatbot Arena paper (Chiang et al. 2024, https://arxiv.org/abs/2403.04132), cited by the chosen paper as the data source and for the Bradley-Terry fit. It was not read, so whether it or a later paper already scores converged Elo on the transitivity metric is unverified.

## Chosen hypothesis

Candidate 1, with candidate 2's paper-ordering interval as a secondary measure.

H: on the Arena data, Elo run to convergence preserves a share of transitive triples within 2 percentage points of Bradley-Terry, because the converged Elo ratings reach the Bradley-Terry maximum-likelihood point.

The outcomes can be told apart: equivalence (interval of converged Elo minus Bradley-Terry inside plus or minus 2 points) supports H; a shortfall (interval entirely below minus 2 points) refutes it; anything else is inconclusive. The mechanism check (log-likelihood of converged Elo within 0.01% of the Bradley-Terry maximum) separates "the optimiser did not converge" from "converged but still differs". On SLAM the mechanism check already holds (gap 0.001 nats out of 1,969), but SLAM cannot resolve the 2 point margin (bootstrap 95% interval about plus or minus 4 points).
