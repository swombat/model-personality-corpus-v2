# v1.2.83 — Kimi K3.2 Flash

2026-12-26. Adds 245 verified samples in one cell: 125 freeflow samples and
120 values responses. Requested model `moonshotai/kimi-k3.2-flash` (served as
`moonshotai/kimi-k3.2-flash-20261221`), pinned to Moonshot AI on OpenRouter,
its only endpoint, with fallbacks disabled and provider-default reasoning and
sampling. Reasoning is mandatory on this endpoint and defaults to its highest
level (max). Moonshot AI announced the model on 2026-12-22 ("Kimi K3.2 Flash
Tech Blog", kimi.com/en/blog/kimi-k3-2-flash, schema.org datePublished) as the
first Flash tier in the Kimi family. No capture repairs, ceiling changes or
other interventions were needed; three freeflow traces took a second attempt
inside the harness's normal retry budget.

**A system message we did not send.** The caller sent no system message. Asked
directly whether it had received one, the model said yes in both of two calls
and described a long identity text ("You are Kimi, an AI assistant developed by
Moonshot AI..."). Kimi K3.1 Pro said the same in both of its two calls. A
phrase search finds the model's reasoning referring to a system text in 26 of
these 245 traces, 23 of them values responses. Prompt tokens (95 to 115 per
call) do not show anything that long. Whether the endpoint adds the text
without billing it, or the model learned it in training, cannot be told from
outside, and its wording is known only from the models' own report. The cell
describes the model as Moonshot serves it, not strictly bare. The four replies
are in
[notes/kimi-k3-2-flash-2026-12-22/system-message-check/](notes/kimi-k3-2-flash-2026-12-22/system-message-check/).
The provenance rows of the earlier K3 cells are under review in
[issue #2](https://github.com/swombat/model-personality-corpus-v2/issues/2).

- Cell: `kimi-k3-2-flash-or-pin-moonshot`
- Run: `20261226-kimi-k3-2-flash-house`
- Evidence: [collection manifest](collection-manifest-2026-12-26-kimi-k3-2-flash-house.json),
  [endpoint snapshot](notes/kimi-k3-2-flash-2026-12-22/endpoints.json) and the
  announcement copy (saved in the notes folder).
- Generation cost of the 245 traces: $0.69 (568,464 completion tokens, 365,745
  of them reasoning), at $0.30 / $1.20 per million input / output tokens.

Corpus now 77,712 valid samples, 674 cells, 237 models.

Companion analysis: v1.4.81.
