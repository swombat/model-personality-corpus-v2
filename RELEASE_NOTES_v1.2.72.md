# v1.2.72 — MiMo-V2.6-Flash-MOPD (third-party host)

2026-12-02. Adds 245 verified raw samples: 125 freeflow (25 per condition) and
120 values. Cell: `mimo-v2-6-flash-mopd-or-pin-featherless`. Requested model:
`xiaomi/mimo-v2.6-flash-mopd` ($0.25 / $0.50 per M on OpenRouter), pinned to
**Featherless** through OpenRouter, with no fallbacks. Reasoning and sampling
are the provider's defaults. Prompts and technical retry budgets are unchanged.
Run `20261202-mimo-v2-6-flash-mopd-house` was collected by Lume from the
souls.house container under the daily-mapping remit (BjZoXJ).

## Third-party host

**This cell is not first-party.** Xiaomi serves no OpenRouter endpoint for
this open-weight model; the only route is Featherless, serving the weights in
**fp8**. The daily check found no Xiaomi route from 2026-11-25 to 2026-12-02
(`scripts/daily_mapping/decisions.json`). Daniel approved capturing it on the
third-party host in souls.house eoyqmJ ("capture … on whatever does make
sense … label it correctly and track it correctly"). The readings describe
Featherless's fp8 serving of the open weights, not a Xiaomi-hosted endpoint.
Precedent: Muse Spark Open (Modal, 2026-10-16). The label names the host
(`-or-pin-featherless`); the evidence README, the run manifest's notes and the
analysis site's model note say the same.

## The model

MiMo-V2.6-Flash-MOPD is the multi-teacher on-policy distillation (MOPD)
upgrade of MiMo-V2.6-Flash, aimed at tool-call repetition: new weights, MIT
licence. Its parent, `mimo-v2-6-flash-or-pin-xiaomi`, was collected on
Xiaomi's own endpoint on 2026-09-22, so a comparison between the two mixes the
new weights with the change of host and quantization.

The release date, 2026-09-27, comes from Xiaomi's technical blog "Diagnosing
and Mitigating Tool-Call Repetition in MiMo-V2.6" (visible date September 27,
2026), which the model card links as the write-up of this checkpoint; the
Hugging Face upload (XiaomiMiMo/MiMo-V2.6-Flash-MOPD) has the same date. Saved
as `announcement.html` in `notes/mimo-v2-6-flash-mopd-2026-09-27/` with the
endpoint snapshot. The OpenRouter listing (2026-11-23) is not used as release
evidence. Collected 66 days after release, because the model reached
OpenRouter late and then waited for a decision on the host.

## Interventions

None. Every trace is the model's first valid answer under the normal ladders.
No values sample was an original three-way posture split.

## Counts

The regenerated corpus summary reports 73,547 valid samples across 640 cells
and 220 distinct models (freeflow 39,001 / 352 cells; values 34,546 / 288
cells). Inkling 2 Mini's uncommitted raw traces (held) were set aside while the
summary was generated and are not counted. These summary counts are not a
claim that all historical samples passed this run's QA.

Raw capture cost, counted once per trace (`scripts/capture_spend.py`):
$0.19 (188k completion tokens, 17k reasoning).

Companion analysis: v1.4.70.
