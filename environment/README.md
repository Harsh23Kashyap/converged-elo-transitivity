# Environment

Python 3.12 with numpy 2.2.6 and pytest 8.3.5, locked in `uv.lock`.

On a fresh machine:

```
brew install uv            # or any uv 0.11 install
cd environment
uv sync                    # creates environment/.venv from uv.lock
cd ..
environment/.venv/bin/python -m pytest -q tests
```

Data: clone https://github.com/daynauth/elo_paper and check out commit a6a7d768ab8d0f2f0d88e86ef9fafe796d7b573a into the shared cache path named in `src/ranking.py` (`CACHE_REPO`), then check the two sha256 values listed in `FEASIBILITY.md`. The repository has no license; it is read for its data files only.

Runs:

```
environment/.venv/bin/python scripts/baseline_dev.py results/baseline-dev     # SLAM only
environment/.venv/bin/python scripts/power_dev.py results/power-dev           # SLAM only
environment/.venv/bin/python scripts/run_extension.py .                       # Arena, sealed; refuses if the seal is broken
```

`environment/.venv/` is a local build output and is not part of the package record.
