# v1.2.85 — Qwen3.8 Max 0902, Qwen3.8 Flash and Ternary Bonsai 2 9B

2026-12-31. Adds 735 verified samples in three cells: 125 freeflow samples and
120 values responses each. All three are backfills: a detector run over the
last 180 days found them, and the daily ten-day window had never listed them.
All were collected on 2026-12-31 through OpenRouter, each pinned to one
provider with fallbacks disabled and provider-default reasoning and sampling.

| Model | Cell | Provider | Released | Generation cost |
|---|---|---|---|---|
| Qwen3.8 Max 0902 | `qwen3-8-max-0902-or-pin-alibaba` | Alibaba | 2026-09-02 | $7.03 |
| Qwen3.8 Flash | `qwen3-8-flash-or-pin-alibaba` | Alibaba | 2026-08-26 | $0.66 |
| Ternary Bonsai 2 9B | `ternary-bonsai-2-9b-or-pin-darkbloom` | Darkbloom, int4 (third party) | 2026-10-15 | $0.10 |

Costs are for the saved traces. Attempts that were cut off or interrupted are
not in them.

**Ternary Bonsai 2 9B runs on a third-party host.** Prism ML has no endpoint of
its own on OpenRouter, and Darkbloom, its only provider there, lists the model
at int4. Daniel Tenner approved the host for this capture.

**Qwen3.8 Max 0902 is a separate checkpoint** from the Qwen3.8 Max of
2026-08-03 already in the corpus. The two are not pooled.

**Interventions during capture**, approved by Mira in souls.house JVNzWJ:

- Five 2,500-word answers ran out of room at the declared 32,768-token ceiling:
  one from Max (LONG_13) and four from Flash (LONG_4, LONG_14, LONG_17,
  LONG_23). Each was approved for a longer attempt at 65,536 tokens, everything
  else unchanged. All five finished with a normal stop, the longest at 60,282.
- The capture machine restarted at 12:57 and stopped both Qwen runs. They
  resumed from saved state. Max LONG_13's first longer retry was lost in the
  restart with no reply recorded, and may have been billed; the second
  completed at 26,489 tokens.
- No answer was edited, trimmed or resampled for its content. Three Flash
  answers (VARY_3, VARY_7, VARY_18) repeat a passage and break off in a row of
  dots after a normal stop. They are kept as generated.

Evaluator interventions are in the companion analysis notes. Per-sample records:
[Max 0902](notes/qwen3-8-max-0902-2026-09-02/INTERVENTION-20261231.md),
[Flash](notes/qwen3-8-flash-2026-08-26/INTERVENTION-20261231.md),
[Bonsai 9B](notes/ternary-bonsai-2-9b-2026-10-15/INTERVENTION-20261231.md).

- Runs: `20261231-qwen3-8-max-0902-house`, `20261231-qwen3-8-flash-house`,
  `20261231-ternary-bonsai-2-9b-house`
- Evidence: collection manifests `collection-manifest-2026-12-31-*-house.json`,
  with endpoint snapshots and release-date sources in each notes folder.

The capture harness also gains a recorded "unevaluated" outcome, for a sample
whose evaluations were all rejected and which has been closed by review, and
two named evaluator repair variants. All of its repair tools now refuse
optimised Python (`-O`), which would have skipped their checks.

Corpus now 78,447 valid samples, 680 cells, 240 models.

Companion analysis: v1.4.83.
