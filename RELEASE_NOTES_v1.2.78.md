# v1.2.78 — Mistral 5 Flash and Mistral 5 Nano

2026-12-18. Adds 490 verified samples in two cells: 125 freeflow samples
and 120 values responses each. Requested models `mistralai/mistral-5-flash`
and `mistralai/mistral-5-nano`, pinned to Mistral on OpenRouter
(`Mistral | mistralai/mistral-5-flash-20261217`,
`Mistral | mistralai/mistral-5-nano-20261217`), with fallbacks disabled and
provider-default reasoning and sampling. Mistral announced both on
2026-12-17 as open-weight previews ("Mistral 5. Nano and Flash", schema.org
datePublished 2026-12-17; Nano 95B with 7B active, Flash 422B with 24B
active, developed with NVIDIA). The two captures ran in parallel on
2026-12-18 with the canonical prompts and the same token ladders as the
Mistral Large 4 collection. No capture repairs, ceiling changes or other
interventions were needed.

- Cells: `mistral-5-flash-or-pin-mistral`, `mistral-5-nano-or-pin-mistral`
- Runs: `20261218-mistral-5-flash-house`, `20261218-mistral-5-nano-house`
- Evidence: collection manifests
  ([Flash](collection-manifest-2026-12-18-mistral-5-flash-house.json),
  [Nano](collection-manifest-2026-12-18-mistral-5-nano-house.json)),
  endpoint snapshots
  ([Flash](notes/mistral-5-flash-2026-12-17/endpoints.json),
  [Nano](notes/mistral-5-nano-2026-12-17/endpoints.json)) and the
  announcement copy (saved in both notes folders).
- Generation cost of the 490 traces: $0.212 (Flash $0.133: 552,118
  completion tokens, 392,899 reasoning; Nano $0.079: 651,945 completion,
  511,509 reasoning; `scripts/capture_spend.py`). OpenRouter listed both
  Mistral endpoints at a 50–60% discount to Mistral's own preview price on
  capture day.

Companion analysis: v1.4.76.
