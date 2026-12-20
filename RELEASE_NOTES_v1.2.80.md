# v1.2.80 — Muse Glimmer 1.5

2026-12-20. Adds 245 verified samples in one cell: 125 freeflow samples and
120 values responses. The requested model was `meta/muse-glimmer-1.5`, pinned
to DeepInfra on OpenRouter (`deepinfra/fp4`, quantization fp4), with
fallbacks disabled and provider-default reasoning and sampling. Meta published
Muse Glimmer 1.5 (30B dense, open weights, Apache-2.0) on Hugging Face on
2026-12-18 (`meta-models/Muse-Glimmer-1.5-30B`; the model card says
"December 2026" and the public repo's lastModified is 2026-12-18T21:19Z).
Meta serves no endpoint for this model on OpenRouter, so **this is a
third-party, 4-bit cell**: it reflects DeepInfra's fp4 serving, most likely
Meta's own NVFP4 quantisation-aware-distilled release, not the BF16 weights.
Daniel Tenner approved capturing it this way with the cell clearly marked.
Listed price at capture: $0.30 / $1.20 per million input / output tokens.
The capture ran on 2026-12-20 with the canonical prompts and the same token
ladders as the earlier Muse open-weight collection, with a route ceiling of
943,718 tokens. No capture repairs, ceiling changes or other interventions to
the traces were needed. The one authorized repair in this run was to the
analysis side (a targeted BV1 re-evaluation of one sample) and is documented
in the companion analysis release.

Caveat: our own study *Same Voice, Different Answers* (Tenner et al., Dec
2026) found freeflow voice survives 4-bit quantisation, but values-probe
self-report moved at 4 bits in one of five models. Read this cell's values
responses with that in mind.

- Cell: `muse-glimmer-1-5-or-pin-deepinfra`
- Run: `20261220-muse-glimmer-1-5-house`
- Evidence: [collection manifest](collection-manifest-2026-12-20-muse-glimmer-1-5-house.json),
  [endpoint snapshot](notes/muse-glimmer-1-5-2026-12-18/endpoints.json), the
  Hugging Face model card and API record (saved in
  `notes/muse-glimmer-1-5-2026-12-18/`).
- Generation cost of the 245 traces: $0.54 (440,895 completion tokens,
  255,760 reasoning; `scripts/capture_spend.py`).

Companion analysis: v1.4.78.
