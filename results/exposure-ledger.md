# Exposure ledger

Which data each step saw before the seal.

| Date | Step | Data read | Scored rankers on it | Notes |
|---|---|---|---|---|
| 2026-12-02 | Reading (stage 3) | SLAM and Arena files: row counts, model counts, field names | no | counts only |
| 2026-12-02 | Baseline (`scripts/baseline_dev.py`) | SLAM file, all 2,858 rows | yes | development slice |
| 2026-12-02 | Converged-Elo trial (inline, not saved) | SLAM file | yes | one fit: preserved 64 of 120 against 68 of 120 for Bradley-Terry, log-likelihood gap 0.001 |
| 2026-12-02 | Power check (`scripts/power_dev.py`) | SLAM file, 100 bootstrap resamples | yes | development slice |

The Arena file was not scored by any ranker and no Arena triple was counted before the seal.
