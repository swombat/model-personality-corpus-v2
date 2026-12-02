# v1.2.71 — Amazon Ergo 1.0

2026-12-02. Adds 245 verified raw samples: 125 freeflow (25 per condition) and
120 values. Cell: `amazon-ergo-1-0-or-pin-amazon-bedrock`. Requested model:
`amazon/ergo-1.0` ($1 / $3 per M), pinned to **Amazon Bedrock**, the lab's own
route, through OpenRouter, with no fallbacks. Reasoning and sampling are the
provider's defaults. Prompts and technical retry budgets are unchanged. Run
`20261202-amazon-ergo-1-0-house` was collected the day after release by Lume
from the souls.house container, at Daniel's request (souls.house YZWzpe) under
the daily-mapping remit (BjZoXJ). The first Amazon model in the corpus.

Amazon Ergo is an open-weight mixture-of-experts model (1.1T total, 55B
active parameters; weights on Hugging Face as `Amazon-FMR/Ergo`, with MXFP8
and BF16 variants). Bedrock does not state the serving precision.

The release date, 2026-12-01, comes from Amazon's launch post "Amazon Ergo"
(schema.org datePublished 2026-12-01T17:45:05Z), saved as `announcement.html`
in `notes/amazon-ergo-1-0-2026-12-01/` with the endpoint snapshot and the
Hugging Face model card. The OpenRouter listing timestamp is not used as
release evidence.

Amazon was not among the daily detector's followed labs, which is why the
2026-12-02 morning check did not list this model; `amazon` has been added to
`FOLLOWED_LABS` in `scripts/daily_mapping/new_models.py`.

## Interventions

None. Every trace is the model's first valid answer under the normal ladders.
No values sample was an original three-way posture split.

## Counts

The regenerated corpus summary reports 73,302 valid samples across 638 cells
and 219 distinct models (freeflow 38,876 / 351 cells; values 34,426 / 287
cells). These summary counts are not a claim that all historical samples
passed this run's QA.

Raw capture cost, counted once per trace (`scripts/capture_spend.py`):
$2.46 (815k completion tokens, 642k reasoning).

Companion analysis: v1.4.69.
