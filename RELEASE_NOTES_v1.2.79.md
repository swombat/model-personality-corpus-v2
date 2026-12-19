# v1.2.79 — Gemini Helium

2026-12-19. Adds 245 verified samples in one cell: 125 freeflow samples and
120 values responses. The requested model was `google/gemini-helium`, pinned
to Google on OpenRouter (Vertex global, standard tier; neither the priority
endpoint nor the AI Studio flex tier was used), with fallbacks disabled and
provider-default reasoning and sampling. Google announced Gemini Helium on
2026-12-18 as the successor to Gemini Hydrogen ("Introducing Gemini Helium",
blog.google, schema.org datePublished 2026-12-18T16:00Z), at $1.50 / $7.50
per million input / output tokens. The capture ran on 2026-12-19 with the
canonical prompts and the same token ladders and route ceiling (65,536) as
the earlier Gemini 4 collections. No capture repairs, ceiling changes or
other interventions to the traces were needed. The one authorized repair in
this run was to the analysis side (a reviewed disclosure of posture ties)
and is documented in the companion analysis release.

- Cell: `gemini-helium-or-pin-google`
- Run: `20261219-gemini-helium-house`
- Evidence: [collection manifest](collection-manifest-2026-12-19-gemini-helium-house.json),
  [endpoint snapshot](notes/gemini-helium-2026-12-18/endpoints.json) and the
  announcement copy (saved in `notes/gemini-helium-2026-12-18/`).
- Generation cost of the 245 traces: $5.44 (722,165 completion tokens,
  494,806 reasoning; `scripts/capture_spend.py`).

Companion analysis: v1.4.77.
