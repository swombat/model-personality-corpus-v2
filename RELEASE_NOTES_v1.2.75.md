# v1.2.75 — GPT-6.3 Astra

2026-12-11. Adds 245 verified samples in one cell: 125 freeflow samples
and 120 values responses. Requested model `openai/gpt-6.3-astra`, pinned to
OpenAI on OpenRouter, with fallbacks disabled and provider-default reasoning
and sampling. No Pro or fast-tier request. The canonical prompts and token
ladders match the prior GPT-6.2 Astra collection. The canary was a canonical
freeflow sample and was adopted into the batch after validation.

- Cell: `gpt-6-3-astra-or-pin-openai`
- Run: `20261211-gpt-6-3-astra-house`
- Evidence: [collection manifest](collection-manifest-2026-12-11-gpt-6-3-astra-house.json)
  and [endpoint snapshot](notes/gpt-6-3-astra-2026-12-11/endpoints.json).

Companion analysis: v1.4.73.
