# Substance

## What an expert learns

On Chatbot Arena, Elo run to convergence preserves 8,266 of 10,714 transitive triples against 8,281 for Bradley-Terry (D = -0.14 points, 95% interval [-1.44, +0.98]), so the 9.05 point gap in Table 1 looks tied to the Elo setting rather than to Elo itself, though the interval half-width of 1.21 points is above the 1 point precision floor we registered.

## Strongest objection

Our rebuild of the paper's own Elo (K = 0.825, 100 shuffled orders) gives 75.22% on Arena, not the 68.24% in Table 1, so we have not reproduced the gap we set out to explain. The comparison shows that converged Elo matches Bradley-Terry; it does not show which part of the authors' setup produced 68.24%. The bootstrap half-width of 1.21 points also misses the registered 1 point floor, so the equivalence claim is inconclusive at the precision we committed to.

## Auditor verdict

Accept. All 11 claims in claims.json trace to the result, validation or rerun files and appear verbatim on the built site. The main result is a measured near-tie between converged Elo and Bradley-Terry on 10,714 Arena triples, stated as inconclusive at the 1 point floor; the failed match to the 68.24% Elo figure is stated plainly. That is enough substance to share as a small replication with one extension, not as a new method.
