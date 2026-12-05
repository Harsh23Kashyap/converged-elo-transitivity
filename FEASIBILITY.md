# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop, macOS 26.7.3, CPU only, 36 GB free disk at the time of the check.

## Tools

| Tool | Version | Source |
|---|---|---|
| Python | 3.12.13 | uv-managed interpreter |
| uv | 0.11.31 | Homebrew |
| numpy | 2.2.6 | PyPI wheel, pinned in `environment/uv.lock` |
| pytest | 8.3.5 | PyPI wheel, pinned in `environment/uv.lock` |

No other library is used. Bradley-Terry is fit by the MM update in `src/ranking.py`, so scikit-learn is not needed.

## Install commands actually used

```
cd environment
uv lock
uv sync
```

## Inputs

| Input | Revision | sha256 | Where |
|---|---|---|---|
| Paper repository (no license, read only, not copied) | a6a7d768ab8d0f2f0d88e86ef9fafe796d7b573a | n/a | shared cache, `code-elo_paper-a6a7d76/` |
| `data/response_set_v3.jsonl` (SLAM, 2,858 battles) | same commit | 3e1869de75993b59776cae3052ec1df28df7453af67b8961c02dd725584c12ad | same clone |
| `data/chatbot_arena_full.jsonl` (Arena, 244,978 battles) | same commit | 1f6c17b02a98d9e65efa6dde0ad0020f2f9c3c2bd96bd5b8c158e86fd3ab5bc9 | same clone |

The clone was missing from the shared cache at the start of this stage and was cloned again; both data hashes match the ones recorded at reading time. The clone is 185 MB, so it stays in the shared cache and not in the package. Both scripts check the data hash before reading.

## Preflight results

- Unit tests: 15 of 15 passed (`tests/test_ranking.py`, `tests/test_runner.py`), 2.0 s.
- SLAM baseline: 0.43 s wall clock under a receipt.
- SLAM power check (100 bootstrap replicates, 100 Elo orders each, converged Elo for all replicates): 13.0 s wall clock under a receipt.
- One converged-Elo fit on SLAM (30 passes over 2,858 battles): 1.5 s, about 18 microseconds per update.
- Arena extension: not run. Estimate from the SLAM timing: about 7.4 million converged-Elo updates and 12.5 million paper-Elo updates, so 10 to 20 minutes of CPU and under 1 GB of memory. This is an estimate, not a measurement.

## Data terms

The repository states no license for either battle file, and the upstream Chatbot Arena and SLAM terms were not checked in this stage. Only aggregate counts and shares are written to public files; no battle rows are copied into the package.
