# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Our code (`src/`, `scripts/`, `tests/`, `validate/`, `website/`) | written for this study | MIT (`LICENSE`) | yes |
| Ranking Unraveled, arXiv 2411.14483v2 | https://arxiv.org/abs/2411.14483v2 | arXiv distribution license | no; cited only |
| Authors' repository | https://github.com/daynauth/elo_paper at a6a7d768ab8d0f2f0d88e86ef9fafe796d7b573a | none stated | no code copied; rankers and the triple count are reimplemented |
| Chatbot Arena battle file (`data/chatbot_arena_full.jsonl`, 244,978 battles, 57 models) | same repository; upstream Chatbot Arena (Chiang et al. 2024) | not stated; upstream terms not yet checked | no; read from a local cache, sha256 1f6c17b02a98d9e65efa6dde0ad0020f2f9c3c2bd96bd5b8c158e86fd3ab5bc9 |
| SLAM battle file (`data/response_set_v3.jsonl`, 2,858 battles, 11 models) | same repository; upstream SLAM (Irugalbandara et al. 2023) | not stated | no; read from a local cache, sha256 3e1869de75993b59776cae3052ec1df28df7453af67b8961c02dd725584c12ad |
| Python dependencies (numpy 2.2.6, pytest 8.3.5) | PyPI, pinned in `environment/uv.lock` | BSD-3-Clause and MIT | not vendored |
| Site build tools (Vite, TypeScript) | npm | MIT and Apache-2.0 | not shipped in `website/dist/` |

Published outputs (`results/`, the site data) hold model names and aggregate counts only. The battle files hold model names and vote outcomes with no user identifiers (checked on all 244,978 and 2,858 rows). Until the upstream data terms are checked, the raw files are not redistributed.
