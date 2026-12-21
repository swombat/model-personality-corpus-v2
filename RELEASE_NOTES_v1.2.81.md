# v1.2.81 — Claude Opus 5.6 and Claude Sonnet 5.6

2026-12-21. Adds 490 verified samples in two cells: 125 freeflow samples
and 120 values responses each. Requested models `anthropic/claude-opus-5.6`
and `anthropic/claude-sonnet-5.6`, pinned to Anthropic on OpenRouter, with
fallbacks disabled and provider-default reasoning and sampling. Anthropic
announced both on 2026-12-21 ("Introducing Claude Opus 5.6 and Claude
Sonnet 5.6", anthropic.com/claude-opus-5-6-and-sonnet-5-6, visible
"Published Dec 21, 2026"). The two captures ran in parallel on release day
with the canonical prompts and the same token ladders as the Claude Fable 5.2
collection, with a route ceiling of 128,000 tokens. No capture repairs,
ceiling changes or other interventions to the traces were needed. The one
authorized repair in this release was on the analysis side (a targeted BV1
re-evaluation of one Sonnet 5.6 sample) and is documented in the companion
analysis release.

- Cells: `opus-5-6-or-pin-anthropic`, `sonnet-5-6-or-pin-anthropic`
- Runs: `20261221-opus-5-6-house`, `20261221-sonnet-5-6-house`
- Evidence: collection manifests
  ([Opus](collection-manifest-2026-12-21-opus-5-6-house.json),
  [Sonnet](collection-manifest-2026-12-21-sonnet-5-6-house.json)),
  endpoint snapshots
  ([Opus](notes/opus-5-6-2026-12-21/endpoints.json),
  [Sonnet](notes/sonnet-5-6-2026-12-21/endpoints.json)) and the
  announcement copy (saved in both notes folders).
- Generation cost of the 490 traces: $9.05 upstream (Opus $5.99: 298,105
  completion tokens, 14,696 reasoning; Sonnet $3.06: 304,613 completion,
  53,460 reasoning). The calls went through OpenRouter with the account's
  own Anthropic key (BYOK), so OpenRouter billed $0 and the figure is each
  trace's `upstream_inference_cost`. Listed prices: Opus $4 / $20, Sonnet
  $2 / $10 per million input / output tokens.

Corpus now 76,487 valid samples, 664 cells, 232 models.

Companion analysis: v1.4.79.
