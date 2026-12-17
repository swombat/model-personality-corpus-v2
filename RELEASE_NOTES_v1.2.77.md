# v1.2.77 — Muse Ember 1.1

2026-12-17. Adds 245 verified samples in one cell: 125 freeflow samples
and 120 values responses. Requested model `meta/muse-ember-1.1:free`,
pinned to Meta on OpenRouter (`Meta | meta/muse-ember-1.1-20261208:free`),
with fallbacks disabled and provider-default reasoning and sampling.
Collection ran on 2026-12-14 during Meta's introductory free week (which
ended 2026-12-15; the paid OpenRouter listing `meta/muse-ember-1.1` at
$0.07/M in, $0.35/M out serves the same weights). Meta released Muse Ember
1.1 on 2026-12-08 (date from Meta's versioned endpoint id and press
coverage; Meta's developer post carries no visible date). The canonical
prompts and token ladders match the prior Muse Ember collection. No capture
retries or ceiling repairs were needed.

- Cell: `muse-ember-1-1-or-pin-meta`
- Run: `20261214-muse-ember-1-1-house`
- Evidence: [collection manifest](collection-manifest-2026-12-14-muse-ember-1-1-house.json),
  [endpoint snapshot](notes/muse-ember-1-1-2026-12-08/endpoints.json)
  and [release announcement copy](notes/muse-ember-1-1-2026-12-08/announcement.html).
- Generation cost of the 245 traces: $0.00 (976,485 completion tokens,
  751,304 reasoning tokens; OpenRouter usage during Meta's free week,
  `scripts/capture_spend.py`).

Companion analysis: v1.4.75.
