# Paper selection

Checked 2026-12-02. Quick depth: two candidates were shortlisted and the first one that passed the feasibility gate was taken. No paper was named or offered by the professor.

Gate: CPU-only Apple laptop, free tools, pip code, public data, primary experiment plus its clean rerun under about 30 minutes, released data only, no live measurement, no LLM generation.

## Candidate 1: Ranking Unraveled: Recipes for LLM Rankings in Head-to-Head AI Combat

- Venue and year: arXiv preprint, v1 2024-11-19, v2 2025-02-17 (arXiv 2411.14483v2). The LaTeX source uses the ACL style in preprint mode; no published venue is stated in the source.
- Authors: Roland Daynauth, Christopher Clarke, Krisztian Flautner, Lingjia Tang, Jason Mars. All five are listed under "University of Michigan" in the author block. Lingjia Tang is 4th of 5 authors.
- Open access: https://arxiv.org/abs/2411.14483v2 (PDF and LaTeX source bundle both downloaded).
- Code: https://github.com/daynauth/elo_paper (named in the LaTeX source as the code link), commit a6a7d768ab8d0f2f0d88e86ef9fafe796d7b573a (2024-11-19). License: none. The repository has no LICENSE file, so the code stays out of public files and the mechanism is reimplemented.
- Data: the repository ships `data/chatbot_arena_full.jsonl` (244,978 battles over 57 models, fields model1, model2, selected) and `data/response_set_v3.jsonl` (2,858 battles over 11 models). Both counts match the paper's Section 4.1. The paper credits the first to Chatbot Arena (Chiang et al. 2024) and the second to SLAM (Irugalbandara et al. 2023). No data license is stated in the repository; the upstream Chatbot Arena release terms are still to be checked. Until then the raw battle files stay in the shared cache and only aggregate counts are published.
- Feasibility gate:
  - Authorship: pass (Michigan affiliation and co-authors verified in the source author block).
  - Access: pass (arXiv PDF and source).
  - Artifact: partial. Elo, Bradley-Terry, Glicko and Markov rankers exist in the repo. The transitivity scoring code in `transitivity.py` is commented out and reads a CSV that is not in the repo, so the metric must be reimplemented from Definition 3.1 and Section 4.2.
  - Data: pass with a condition (public, released, license unstated; aggregates only in public files).
  - Compute fit: pass. Ranking 57 models from 244,978 rows with one Elo pass and one logistic regression is a CPU job of seconds to a few minutes (estimate, not yet run). Needs numpy, pandas, scikit-learn and jsonlines from pip.
  - Scale: pass. The full datasets fit, so no downscaling is needed.
  - People data and ethics: the files hold only model names and the vote outcome, with no user identifiers (checked on all 244,978 and 2,858 rows). Released data only, no new participants.
- Primary result to reproduce: Table 1, share of transitive triples preserved. Bradley-Terry 77.29% (Arena) and 56.67% (SLAM); Elo 68.24% and 52.5%; Glicko 56.54% and 53.33%; Markov 51.38% and 51.67%.
- Substance scores: scientific value 18/30 (a careful audit of ranking choices behind public LLM leaderboards; the transitivity metric is simple and its counts are checkable); centrality 12/25 (a lab paper from her group, she is not the lead author, and the topic sits beside her listed systems area rather than in it); headroom 15/20 (the metric code is missing and the Elo setting behind Table 1 is not stated, so a stated-assumption rebuild has room for a useful finding); scale invariance 15/15 (full data on a laptop); application and fit 7/10. Total 67/100.
- Gate result: pass.

## Candidate 2: GraphRunner: A Multi-Stage Framework for Efficient and Accurate Graph-Based Retrieval

- Venue and year: arXiv preprint 2507.08945v1, 2025-07-11.
- Authors: Savini Kashmira, Jayanaka L. Dantanarayana, Krisztián Flautner, Lingjia Tang, Jason Mars (arXiv metadata). Lingjia Tang is 4th of 5. Affiliation not checked in the PDF.
- Open access: https://arxiv.org/abs/2507.08945v1
- Code and data: not inspected. The abstract reports an evaluation on GRBench.
- Feasibility gate: fail on compute fit. Per the abstract, every query runs LLM planning, verification and generation calls, and the headline numbers are accuracy over GRBench plus inference cost and response time. A CPU laptop with only free local models would need many LLM generations, and the time claims are wall-clock measurements. Both are excluded by the gate.
- Substance scores: not scored, because it failed the gate.

## Chosen paper

Chosen paper: Ranking Unraveled: Recipes for LLM Rankings in Head-to-Head AI Combat (arXiv 2411.14483v2).

It is the first candidate that passes the gate. It has public released data whose counts match the paper, pip-only tools, and a count-based primary result (preserved transitive triples) that runs on the full data in minutes on a CPU. The missing metric code and the unstated Elo setting are risks for baseline fidelity. They are recorded in READ_COVERAGE.json as open questions.
