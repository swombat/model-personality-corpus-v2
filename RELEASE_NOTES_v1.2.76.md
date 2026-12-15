# v1.2.76 — DeepSeek V4.1 Flash 1214

2026-12-15. Adds 245 verified samples in one cell: 125 freeflow samples
and 120 values responses. Requested model `deepseek/deepseek-v4.1-flash-1214`,
pinned to DeepSeek on OpenRouter, with fallbacks disabled and provider-default
reasoning and sampling. DeepSeek released this snapshot on 2026-12-14 with its
own weights (Hugging Face `deepseek-ai/DeepSeek-V4.1-Flash-1214`); it is a
separate model from V4.1 Flash 1017, not a re-route. Collection ran the day
after release. The canonical prompts and token ladders match the prior
V4.1 Flash 1017 collection. No capture retries or ceiling repairs were needed.

- Cell: `deepseek-v4-1-flash-1214-or-pin-deepseek`
- Run: `20261215-deepseek-v4-1-flash-1214-house`
- Evidence: [collection manifest](collection-manifest-2026-12-15-deepseek-v4-1-flash-1214-house.json),
  [endpoint snapshot](notes/deepseek-v4-1-flash-1214-2026-12-14/endpoints.json)
  and [release announcement copy](notes/deepseek-v4-1-flash-1214-2026-12-14/announcement.html).
- Generation cost of the 245 traces: $0.375 (OpenRouter usage, `scripts/capture_spend.py`).

Companion analysis: v1.4.74.
