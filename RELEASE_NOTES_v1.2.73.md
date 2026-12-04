# v1.2.73 — GLM-5.4

2026-12-04. Adds 245 verified raw samples: 125 freeflow (25 per condition) and
120 values. Cell: `glm-5-4-or-pin-zai`. Requested model: `z-ai/glm-5.4`
($1.40 / $4.40 per M on Z.AI, the lab's own route), pinned to **Z.AI** (fp8)
through OpenRouter, with no fallbacks. Reasoning and sampling are the
provider's defaults. Prompts and technical retry budgets are unchanged.
Run `20261203-glm-5-4-house` was collected by Lume from the souls.house
container under the daily-mapping remit (BjZoXJ).

## The model

GLM-5.4 is Z.AI's new open-weight flagship (`zai-org/GLM-5.4`), described by
Z.AI as its first with native vision and its first Loop Transformer
architecture. New weights, mapped as its own cell.

The release date, 2026-12-02, is the publication day of Z.AI's own GLM-5.4
documentation page (https://docs.z.ai/guides/llm/glm-5.4; schema.org
`dateModified` 2026-12-02T03:55:56Z, the only date the page carries). Z.AI had
published no announcement post when this was collected: its release-notes page
still ended at GLM-5.3-Flash. Saved as `announcement.html` in
`notes/glm-5-4-2026-12-02/` with the endpoint snapshot. The OpenRouter listing
(2026-12-02T04:47Z) is consistent with it and is not used as evidence.

The capture was deferred one day: on 2026-12-02 Z.AI's own route answered
HTTP 405 to two pinned smoke calls, so it was queued rather than pinned to one
of the six third-party hosts. On 2026-12-03 two pinned calls answered 200 and
the run started.

## Interventions

None. Every trace is the model's first valid answer under the normal ladders.
No values sample was an original three-way posture split.

## Counts

The regenerated corpus summary reports 73,792 valid samples across 642 cells
and 221 distinct models (freeflow 39,126 / 353 cells; values 34,666 / 289
cells). Two sets of uncommitted raw traces were set aside while the summary
was generated and are not counted: Inkling 2 Mini's (held) and MiniMax M4's
(capture `20261204-minimax-m4-house` in progress). These summary counts are not
a claim that all historical samples passed this run's QA.

Raw capture cost, counted once per trace (`scripts/capture_spend.py`):
$5.19 (1.18M completion tokens, 0.98M reasoning).

Companion analysis: v1.4.71.
