# Gap

## Demonstrated

On two released sets of pairwise human votes (Chatbot Arena, 244,978 battles over 57 models; SLAM, 2,858 battles over 11 models), Table 1 of arXiv 2411.14483v2 reports the share of majority-transitive triples each ranker orders correctly. Bradley-Terry leads on both (77.29% Arena, 56.67% SLAM), ahead of Elo (68.24%, 52.5%). The paper attributes the gap to Elo's dependence on match order, while Bradley-Terry fits all matches at once. The Elo setting, the triple denominators and the scoring code behind Table 1 are not given.

## Reproducible here

The SLAM column for Bradley-Terry and Elo was rebuilt from the definitions on a laptop CPU in under a second and matched exactly: 68 of 120 and 63 of 120 triples, with Elo at the authors' tuned K = 2.285 averaged over 100 shuffled orders (BASELINE_FIDELITY.md). The Arena column has not been scored yet; it is held out for the sealed run.

## Weakness

1. No uncertainty is reported. On SLAM, resampling the battles reverses the Bradley-Terry over Elo ordering in 83 of 100 bootstrap replicates (`results/power-dev/power.json`), so the SLAM ordering is within noise.
2. The order-dependence explanation is stated, not tested. Elo with a shrinking K over shuffled passes is stochastic gradient ascent on the same likelihood Bradley-Terry maximises, so a converged Elo should land on the Bradley-Terry ranking. If it does, the Table 1 gap comes from one setting of an optimiser, not from Elo as a model.
3. The metric uses strict ordering and gives no denominators, so near-tied models move the score by whole triples.

## Prior work

Within the paper, Section 4.4 onward studies Elo's sensitivity to K and to match order (skimmed at quick depth; nothing is claimed from it here). Reading Elo's update as a stochastic gradient step on the logistic likelihood is textbook background, not a claim from the paper. The Chatbot Arena paper (Chiang et al. 2024, arXiv 2403.04132) is cited by the chosen paper for the data and for fitting Bradley-Terry as a logistic regression; it was not read here. No literature search was run at quick depth, so whether a later paper already tests converged Elo against Bradley-Terry on the transitivity metric is not known.

## Outcomes

- Useful: on Arena, converged Elo preserves a share within 2 points of Bradley-Terry with a bootstrap interval inside that margin, while paper Elo stays below. That localises the Table 1 gap in the optimiser setting.
- Also useful: converged Elo stays more than 2 points below Bradley-Terry with an interval that excludes the margin. Then the gap is not only under-convergence and the paper's explanation needs a different mechanism.
- Inconclusive: the interval crosses the margin edge, or the mechanism check fails (converged Elo does not reach the Bradley-Terry likelihood).
