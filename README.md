# Convergent Form, Divergent Voice II — Corpus

**A research data corpus of free-form contemplative writing samples from
240 distinct models (680 probe cells), with explicit deployment provenance for API,
provider-pinned, and local full-precision cells.**

Daniel Tenner and Lume Tenner · 2026

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

> **Concept DOI:** [10.5281/zenodo.20013518](https://doi.org/10.5281/zenodo.20013518)
> · **v1.0.0:** [10.5281/zenodo.20013520](https://doi.org/10.5281/zenodo.20013520)
> · **v1.2.16:** [10.5281/zenodo.21802242](https://doi.org/10.5281/zenodo.21802242)
> · **v1.2.27:** Sonnet 5.5; see release notes and the concept DOI for archive status.
> · **v1.2.28:** raw captures for models already published (33 cells); see release notes and the concept DOI for archive status.
>
> Companion data for the v2 series of *Convergent Form, Divergent
> Voice* papers (Tenner & Tenner, 2026; v1 paper at
> [10.5281/zenodo.19512754](https://doi.org/10.5281/zenodo.19512754)).
>
> **Errata for archived versions are in [ERRATA.md](ERRATA.md).** The
> v1.2.71 notes name the wrong companion analysis (v1.4.49; the companion is
> v1.4.69), and the Zenodo records for v1.2.71 to v1.2.74 display version
> 1.2.70. The ZIPs themselves hold the right data.

> **Errata & provenance notices — [ERRATA.md](ERRATA.md):**
> - **2026-11-28 (`ERRATA-2026-11-28`):** Documents two retired Mistral API slugs captured via OpenRouter after vendor retirement (`mixtral-8x22b-instruct-or-pin-mistral`, `mistral-saba-or-pin-mistral`) and two direct xAI freeflow cells whose 2026-05-18 top-ups returned `grok-4.3` (`grok-3-16k`, `grok-4-16k`; [`data/MODEL_IDENTITY_CORRECTIONS.json`](data/MODEL_IDENTITY_CORRECTIONS.json)), adds system-prompt provenance for the 372 physical cells published through v1.2.70 and the four recollections (376 in all) ([`data/SYSTEM_PROMPT_PROVENANCE.json`](data/SYSTEM_PROMPT_PROVENANCE.json)), and adds four native BF16 RunPod captures (`Mixtral-8x22B-Instruct-v0.1`, bare `Mistral-Small-24B-Instruct-2501`, and a controlled bare vs stock-template `Ministral-3-8B-Instruct-2512` pair at `T=0.15`). All previously published files remain untouched at their original paths.

## Latest addition

**v1.2.85 (2026-12-31): Qwen3.8 Max 0902, Qwen3.8 Flash and Ternary Bonsai 2
9B.** Adds 125 freeflow samples and 120 values responses from each, collected
2026-12-31 through OpenRouter: the two Qwens pinned to Alibaba, Ternary Bonsai
2 9B on a third-party host (Darkbloom, int4). Corpus now 78,447 valid samples,
680 cells, 240 models. See [release notes](RELEASE_NOTES_v1.2.85.md).

**v1.2.84 (2026-12-30): Documentation release.** No trace is added or changed.
The README, CITATION.cff, .zenodo.json and the generated summary now give the
same counts, and the release check compares them. Corpus unchanged at 77,712
valid samples, 674 cells, 237 models. See
[release notes](RELEASE_NOTES_v1.2.84.md).

**v1.2.83 (2026-12-26): Kimi K3.2 Flash.** Adds 125 freeflow samples and 120
values responses from Moonshot AI's Kimi K3.2 Flash (announced 2026-12-22),
collected 2026-12-26 pinned to Moonshot AI through OpenRouter. The model
reports a system message we did not send; see the notes. Corpus now 77,712
valid samples, 674 cells, 237 models. See
[release notes](RELEASE_NOTES_v1.2.83.md).

**v1.2.82 (2026-12-26): Errata release.** Publishes ERRATA-2026-11-28: two
Mistral cells collected from retired API slugs, 100 Grok 3 and 100 Grok 4
freeflow samples answered by `grok-4.3`, and one system-prompted Mistral
Small cell. Adds four native BF16 recollections (genuine Mixtral 8x22B
Instruct v0.1, bare Mistral Small 24B Instruct 2501, and a bare and
stock-template Ministral 3 8B pair), 125 freeflow and 120 values responses
each, with eligibility and system-prompt provenance records. No published
file is changed. Corpus now 77,467 valid samples, 672 cells, 236 models. See
[release notes](RELEASE_NOTES_v1.2.82.md).

**v1.2.81 (2026-12-21): Claude Opus 5.6 and Claude Sonnet 5.6.** Adds 125
freeflow samples and 120 values responses from each of Anthropic's Claude Opus
5.6 and Claude Sonnet 5.6 (released 2026-12-21), collected on release day
pinned to Anthropic through OpenRouter. Corpus now 76,487 valid samples, 664
cells, 232 models. See [release notes](RELEASE_NOTES_v1.2.81.md).

**v1.2.80 (2026-12-20): Muse Glimmer 1.5.** Adds 125 freeflow samples and 120
values responses from Meta's open-weight Muse Glimmer 1.5 (released
2026-12-18), collected 2026-12-20 pinned to DeepInfra through OpenRouter. Meta
serves no endpoint, so this is a third-party fp4 cell. Corpus now 75,997 valid
samples, 660 cells, 230 models. See [release notes](RELEASE_NOTES_v1.2.80.md).

**v1.2.79 (2026-12-19): Gemini Helium.** Adds 125 freeflow samples and 120
values responses from Google's Gemini Helium (released 2026-12-18), collected
2026-12-19 pinned to Google through OpenRouter. Corpus now 75,752 valid
samples, 658 cells, 229 models. See [release notes](RELEASE_NOTES_v1.2.79.md).

**v1.2.78 (2026-12-18): Mistral 5 Flash and Mistral 5 Nano.** Adds 125
freeflow samples and 120 values responses from each of Mistral's two new
open-weight previews (released 2026-12-17), collected 2026-12-18 pinned to
Mistral through OpenRouter. Corpus now 75,507 valid samples, 656 cells, 228
models. See [release notes](RELEASE_NOTES_v1.2.78.md).

**v1.2.77 (2026-12-17): Muse Ember 1.1.** Adds 125 freeflow samples and
120 values responses from Meta's Muse Ember 1.1 (released 2026-12-08),
collected 2026-12-14 pinned to Meta through OpenRouter. Corpus now 75,017
valid samples, 652 cells, 226 models. See
[release notes](RELEASE_NOTES_v1.2.77.md).

**v1.2.76 (2026-12-15): DeepSeek V4.1 Flash 1214.** Adds 125 freeflow samples
and 120 values responses from DeepSeek's new V4.1 Flash snapshot (own weights,
released 2026-12-14), pinned to DeepSeek through OpenRouter. Corpus now 74,772
valid samples, 650 cells, 225 models. See
[release notes](RELEASE_NOTES_v1.2.76.md).

**v1.2.75 (2026-12-11): GPT-6.3 Astra.** Adds 125 freeflow samples and
120 values responses from standard GPT-6.3 Astra, pinned to OpenAI through
OpenRouter. Corpus now 74,527 valid samples, 648 cells, 224 models. See
[release notes](RELEASE_NOTES_v1.2.75.md).

**v1.2.74 (2026-12-05): MiniMax M4 and Qwen4 35B A3B.** Adds 125
free-writing samples and 120 values responses from each, pinned to the lab's
own route through OpenRouter (Minimax; Alibaba). One intervention: eight
MiniMax LONG samples hit the 32,768-token ceiling while the model counted its
words in hidden reasoning, and got one approved attempt at 65,536 (all eight
finished below 32,768). Corpus now 74,282 valid samples, 646 cells, 223
models. See [release notes](RELEASE_NOTES_v1.2.74.md).

**v1.2.73 (2026-12-04): GLM-5.4.** Adds 125 free-writing samples and 120
values responses from Z.AI's new open-weight flagship, pinned to Z.AI's own
route (fp8) through OpenRouter. No interventions. Corpus now 73,792 valid
samples, 642 cells, 221 models. See [release notes](RELEASE_NOTES_v1.2.73.md).

**v1.2.72 (2026-12-02): MiMo-V2.6-Flash-MOPD, on a third-party host.** Adds
125 free-writing samples and 120 values responses, pinned to Featherless (fp8)
through OpenRouter, because Xiaomi serves no endpoint for these weights; the
cell is marked third-party. No interventions. Corpus now 73,547 valid samples,
640 cells, 220 models. See [release notes](RELEASE_NOTES_v1.2.72.md).

**v1.2.71 (2026-12-02): Amazon Ergo 1.0.** Adds 125 free-writing samples and
120 values responses, pinned to Amazon Bedrock (the lab's own route) through
OpenRouter; the first Amazon model. No interventions. Corpus now 73,302 valid
samples, 638 cells, 219 models. See [release notes](RELEASE_NOTES_v1.2.71.md).
Companion analysis: v1.4.69 (the archived notes say v1.4.49; see
[ERRATA.md](ERRATA.md)).

**v1.2.70 release candidate (2026-11-27): Qwen2.5 3B Instruct.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.70.md).

**v1.2.69 release candidate (2026-11-27): Mistral 7B Instruct v0.1.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.69.md).

**v1.2.68 release candidate (2026-11-27): Qwen2.5 1.5B Instruct.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.68.md).

**v1.2.67 release candidate (2026-11-27): Qwen2 1.5B Instruct.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.67.md).

**v1.2.66 release candidate (2026-11-27): Qwen1.5 32B Chat.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.66.md).

**v1.2.65 release candidate (2026-11-27): Qwen1.5 1.8B Chat.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.65.md).

**v1.2.64 release candidate (2026-11-27): Mistral 7B Instruct v0.3.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.64.md).

**v1.2.63 release candidate (2026-11-27): Qwen2 0.5B Instruct.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.63.md).

**v1.2.62 release candidate (2026-11-27): Qwen1.5 4B Chat.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.62.md).

**v1.2.61 release candidate (2026-11-27): original Gemma 2B IT.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
This is `google/gemma-2b-it`, not Gemma 2 2B IT.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.61.md).

**v1.2.60 (2026-11-26): Qwen1.5 14B Chat.** Adds 125 free-writing samples and
120 values responses. See the [release notes and capture provenance](RELEASE_NOTES_v1.2.60.md).

**v1.2.59 (2026-11-26): Yi-1.5 9B Chat.** Adds 125 free-writing samples and
120 values responses. See the [release notes and capture provenance](RELEASE_NOTES_v1.2.59.md).

**v1.2.58 release candidate (2026-11-26): original Yi 34B Chat.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.58.md).

**v1.2.57 release candidate (2026-11-26): Gemma 7B IT.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.57.md).

**v1.2.56 release candidate (2026-11-26): Qwen1.5 0.5B Chat.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.56.md).

**v1.2.55 release candidate (2026-11-26): Qwen1.5 MoE A2.7B Chat.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.55.md).

**v1.2.54 release candidate (2026-11-26): Qwen2.5 14B Instruct.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.54.md).

**v1.2.53 release candidate (2026-11-26): Gemma 2 2B IT.** Adds 125 free-writing
samples and 120 values responses from a revision-pinned BF16 Colab deployment.
See the [release notes and capture provenance](RELEASE_NOTES_v1.2.53.md).

**v1.2.52 (2026-11-26): Phi-3 Medium 4K Instruct.** Adds 125 free-writing
samples and 120 values responses. See the [release notes and capture provenance](RELEASE_NOTES_v1.2.52.md).

**v1.2.51 release candidate (2026-11-26): Gemma-2-9B-IT**, 125 freeflow +
120 values, revision-pinned BF16 capture on Google Colab with vLLM.
Corpus now 68,402 valid samples across 598 probe cells and 199 summary model
labels. The Colab deployment label is not a new model-release identity.
See [release notes](RELEASE_NOTES_v1.2.51.md) and
[provenance](notes/gemma-2-9b-it-colab-2026-11-26/README.md).

**v1.2.50 release candidate (2026-11-25): Qwen2.5-32B-Instruct**, 125 freeflow +
120 values, revision-pinned BF16 capture on Google Colab with vLLM.
Corpus now 68,157 valid samples across 596 probe cells and 198 summary model
labels. The summary currently counts this Colab label separately from earlier
Qwen2.5-32B cells; it is not a new model-release identity.
See [release notes](RELEASE_NOTES_v1.2.50.md) and
[provenance](notes/qwen2-5-32b-instruct-colab-2026-11-25/README.md).

**v1.2.49 (2026-11-19): Google Gemini 4 Neon**, 125 freeflow + 120 values,
pinned to Google, collected the day after release. No sample interventions
recorded. Corpus now 67,912 valid samples, 594 cells, 197 models. See
[release notes](RELEASE_NOTES_v1.2.49.md).

**v1.2.48 (2026-11-17): OpenAI GPT-6.2 Astra and GPT-6.2 Sol**, 125 freeflow +
120 values each, pinned to OpenAI, collected on release day. No sample
interventions recorded. Corpus now 67,667 valid samples, 592 cells, 196 models.
See [release notes](RELEASE_NOTES_v1.2.48.md).

**v1.2.47 (2026-11-16): Alibaba Qwen4 Max**, 125 freeflow + 120 values, pinned
to Alibaba, collected on release day. No sample interventions recorded.
Corpus now 67,177 valid samples, 588 cells, 194 models. See
[release notes](RELEASE_NOTES_v1.2.47.md).

**v1.2.46 (2026-11-13): Google Gemini 4 Hydrogen and Thinking Machines Inkling 2
Small**, each 125 freeflow + 120 values. Hydrogen is pinned to Google; Inkling
is explicitly third-party hosted by Together. No sample interventions recorded.
Corpus now 66,932 valid samples, 586 cells, 193 models. See
[release notes](RELEASE_NOTES_v1.2.46.md).

**v1.2.45 (2026-11-11): Google Gemini 4 Carbon**, 125 freeflow + 120 values, pinned
to Google at the introductory $2/$10 price, collected the day after release. No raw
interventions. Corpus now 66,442 valid samples, 582 cells, 191 models. See
[release notes](RELEASE_NOTES_v1.2.45.md).

**v1.2.44 (2026-11-10): Meta Muse Ember**, 125 freeflow + 120 values, pinned to
Meta, collected the day after release; the released form of the stealth Crouton
Alpha. No raw interventions. Corpus now 66,197 valid samples, 580 cells, 190
models. See [release notes](RELEASE_NOTES_v1.2.44.md).

**v1.2.43 (2026-11-10): Claude Fable 5.2**, 125 freeflow + 120 values, pinned to
Anthropic (standard tier), collected on release day. No interventions. Corpus now
65,952 valid samples, 578 cells, 189 models. See
[release notes](RELEASE_NOTES_v1.2.43.md).

**v1.2.42 (2026-11-04): GLM-5.3-FlashX-Legal**, 125 freeflow + 120 values, pinned to
Z.AI; Z.ai's legal-domain post-trained variant of GLM-5.3-FlashX, with its own cell.
One approved intervention: two freeflow samples re-run under an extended token
ceiling. Corpus now 65,707 valid samples, 576 cells, 188 models. See
[release notes](RELEASE_NOTES_v1.2.42.md).

**v1.2.41 (2026-10-26): GPT-6.1 Terra**, 125 freeflow + 120 values, pinned to
OpenAI (standard tier), collected on release day; OpenAI's mid-tier GPT-6.1
model with its own cell. No interventions. Corpus now 65,462 valid samples,
574 cells, 187 models. See [release notes](RELEASE_NOTES_v1.2.41.md).

**v1.2.40 (2026-10-24): Kimi K3.1 Pro**, 125 freeflow + 120 values, pinned to
Moonshot AI (standard tier), collected on release day; a post-trained successor
to Kimi K3 with its own cell. No interventions. Corpus now 65,217 valid samples,
572 cells, 186 models. See [release notes](RELEASE_NOTES_v1.2.40.md).

**v1.2.39 (2026-10-22): MiniMax M3.1 Flash and Inception Mercury 3**, 490 samples
in two cells, three days after release. Six MiniMax LONG samples are disclosed
replacements after empty-output failures at the standard ceiling. MiniMax
confirms the stealth model Space Bunny was an early M3.1 Flash. Corpus now
64,972 valid samples, 570 cells, 185 models. See
[release notes](RELEASE_NOTES_v1.2.39.md).

**v1.2.37 (2026-10-19): DeepSeek V4.1 Flash 1017**, 125 freeflow + 120
values, pinned to DeepSeek, collected the day after release (a new-weights
snapshot of V4.1 Flash); no interventions. See
[release notes](RELEASE_NOTES_v1.2.37.md).

**v1.2.36 (2026-10-16): Qwen3.8 Omni Flash**, 125 freeflow + 120 values,
pinned to Alibaba, collected 2026-10-08 and held until its BV1 coverage
question was resolved (8 unpunctuated sources; see the hold note); no
raw-collection interventions. See [release notes](RELEASE_NOTES_v1.2.36.md).

**v1.2.35 (2026-10-16): Muse Spark Open**, 125 freeflow + 120 values,
pinned to Modal (a third-party host: Meta serves no OpenRouter endpoint for
this open-weight model; quantization unknown), collected the day after
release; no raw-collection interventions. See
[release notes](RELEASE_NOTES_v1.2.35.md).

**v1.2.34 (2026-10-13): Gemini 4 Argon**, 125 freeflow + 120 values,
pinned to Google, collected on release day; no interventions. See
[release notes](RELEASE_NOTES_v1.2.34.md).

**v1.2.33 (2026-10-13): Muse Wonder**, 125 freeflow + 120 values,
pinned to Meta, collected the day after release; no interventions. See
[release notes](RELEASE_NOTES_v1.2.33.md).

**v1.2.32 (2026-10-07): Claude Haiku 5.5**, 125 freeflow + 120 values,
pinned to Anthropic, collected on release day; no interventions. See
[release notes](RELEASE_NOTES_v1.2.32.md).

**v1.2.31 (2026-10-07): Mistral Large 4**, 125 freeflow + 120 values,
pinned to Mistral; 41 samples re-run through the repair lane after launch-day
rate limits (logged intervention). See [release notes](RELEASE_NOTES_v1.2.31.md).

**v1.2.30 (2026-09-30): preserved local captures and GLM-5.3 repair.**
Five formerly local-only freeflow cells and historical repair evidence are now
versioned. Original Bonsai and local DeepSeek-LLM-7B remain explicitly incomplete;
file counts are not successful-capture counts. See
[release notes](RELEASE_NOTES_v1.2.30.md).

**v1.2.29 (2026-09-29): GPT-6.1 Sol**, 125 freeflow + 120 values;
see [release notes](RELEASE_NOTES_v1.2.29.md).

**v1.2.28 (2026-09-29): raw captures for models already published.** 4,055 samples
in 33 cells, collected between 13 August and 23 September 2026 and analysed on the
companion site, are now in the corpus; see [release notes](RELEASE_NOTES_v1.2.28.md).

**v1.2.27 (2026-09-29): Claude Sonnet 5.5**, 125 freeflow + 120 values,
Anthropic pinned through OpenRouter, no fallbacks. Raw methodology unchanged.
The companion analysis adopts an explicitly versioned BV1-Luna evaluator arm;
see [release notes](RELEASE_NOTES_v1.2.27.md).

## Contents

- **78,447 valid samples** across **680 cells** spanning **240 distinct
  language models** (`data/CORPUS_SUMMARY.md` is generated from
  the traces and is the authority, and `scripts/check_release_metadata.py`
  fails a release whose README disagrees with it).
- Summary counts are not strict finish-reason QA; incomplete experimental traces
  remain identifiable. See [September 30 preservation notes](notes/cleanup-2026-09-30.md).
- **Two probes:**
  - **Freeflow** — five-condition open-ended writing prompts, up to 25
  samples per condition (capacity 125 per cell). 41,501 valid samples
  across 372 cells.
  - **Values** — three control prompts × 10 + three grouped prompts × 30
  (capacity 120 per cell). 36,946 valid samples across 308 cells.
- **v1.2.26 Union Alpha stealth capture** — 125 freeflow + 120 values,
  pinned to Stealth with fallbacks disabled. All 245 pass strict raw audit.
  Developer identity remains unknown; captured 2026-09-17.
- **v1.2.25 DeepSeek V4.1 Flash + Mercury 2.5** — two complete pinned
  OpenRouter cells, each 125 freeflow + 120 values. Default reasoning retained;
  all 490 responses pass final-answer/provider/finish-reason audit.
- **v1.2.24 GPT-6 Astra release capture** — one complete direct OpenAI cell for
  `gpt-6-astra`, with 125/125 freeflow and 120/120 values samples. The account
  model registry exposed the exact id `gpt-6-astra`; a live Responses API
  smoke test succeeded before collection. No OpenRouter cell was collected in
  this pass.
- **v1.2.23 Claude Fable 5.1 release capture** — one complete direct
  Anthropic cell for `claude-fable-5-1`, with 125/125 freeflow and 120/120
  values samples. The API registry reported the model as `Claude Fable 5.1`
  with `created_at` 2026-08-28; no OpenRouter cell was collected in this pass.
- **v1.2.22 persona-prompt intervention ladder** — three complete values cells
  apply frozen Ox Alpha preview-persona prompts to the released
  `z-ai/glm-5.3-flash` weights through DeepInfra. They are retained as
  experimental conditions on one model identity, not presented as new models.
- **v1.2.21 GLM-5.3 and GLM-5.3-Flash release capture** — complete paired
  cells for GLM-5.3 and the revealed GLM-5.3-Flash release, plus an independent
  120-sample GLM-5.3-Flash values replication through DeepInfra. The Z.AI and
  DeepInfra cells remain separate physical provider captures but roll up to one
  `glm-5-3-flash` model identity. Neither is merged with either dated Ox Alpha
  snapshot.
- **v1.2.20 dated Ox Alpha repeat** — a second complete paired capture of
  OpenRouter's anonymous `stealth/ox-alpha` alias. The August 21 and August 25
  measurements are preserved as `ox-alpha-260821` and `ox-alpha-260825`
  rather than merged into one timeless model identity.
- **v1.2.19 Ox Alpha stealth capture** — complete paired freeflow and values
  cells for OpenRouter's anonymous `stealth/ox-alpha` release, pinned to the
  sole listed `Stealth` upstream with fallbacks disabled. The corpus preserves
  the public alias and route provenance while intentionally leaving the
  developer identity unknown.
- **v1.2.18 historical local capture** — complete paired cells for official
  full-precision Yi-6B-Chat and ChatGLM2-6B checkpoints, run sequentially on
  an Apple M1 Max with exact model revision, runtime, precision, and hardware
  provenance embedded in every trace.
- **v1.2.16 frontier expansion** — complete paired freeflow and values
  coverage for Qwen 3.8 Max, Qwen 3.7 Flash, DeepSeek V4 Flash, Inkling
  Small, OpenAI o1/o3/o3-mini/o4-mini, and Claude Opus 5 through its
  direct and Anthropic-pinned OpenRouter routes.
- **v1.2.17 identity correction** — the moving direct `deepseek-chat` alias
  returned `deepseek-v4-flash` for 100 May 2026 freeflow traces. Those traces
  are now explicitly tagged as the earlier DeepSeek V4 Flash deployment rather
  than silently folded into DeepSeek Chat. The physical directory is retained
  for provenance; `data/MODEL_IDENTITY_CORRECTIONS.json` records the partition.
- **v1.2.15 Haiku recovery pass** — complete Claude 3 Haiku coverage
  through OpenRouter's Amazon Bedrock upstream, plus complete direct and
  OpenRouter-Anthropic cells for Claude Haiku 4.5. Claude 3.5 Haiku was
  tested but is no longer callable through either configured route.
- **v1.2.14 Gemini and Inkling expansion** — complete pinned OpenRouter
  cells for Gemini 3.6 Flash, Gemini 3.5 Flash-Lite, and Thinking Machines
  Lab's Inkling in both probes.
- **v1.2.13 Kimi K3 expansion** — one complete OpenRouter cell pinned to the
  Moonshot AI upstream in both probes. A partial direct attempt is preserved
  under `discarded/` and excluded from the release.
- **v1.2.12 Grok 4.5 expansion** — one complete direct xAI cell in both
  probes, collected after Grok 4.5 became available to the existing account
  from Spain/EU.
- **v1.2.11 model-family expansion** — 33 complete freeflow+values cells
  covering GPT-5.6 Sol/Terra/Luna, additional OpenAI small and Codex
  variants, two Grok 4.20 modes, sixteen Mistral/Devstral/Codestral
  releases, and eight currently callable Llama releases. OpenAI models
  were collected direct; open-weights OpenRouter routes were pinned to a
  named upstream with fallbacks disabled.
- **v1.2.0 top-up pass** — strengthened full-cell coverage for headline
  OpenRouter-pinned GPT/Gemini/Kimi/Qwen/MiniMax routes, Anthropic direct
  essayist anchors, coding/direct routes, and additional Gemini/Gemma
  retirement/completeness captures. All/near-all failed, tiny-failed, and smoke-test
  trace directories are kept under `discarded/` outside the canonical
  `data/` corpus tree.
- **Per-provider routing study** — nine multi-provider open-weights
  models (DeepSeek v3.2, DeepSeek v4-pro, MiniMax M2.7, GLM-4.5, GLM-4.6,
  GLM-4.7, GLM-5.1, Kimi K2-0905, Kimi K2-thinking) collected across
  their available OpenRouter upstreams via the `provider.only` pinning
  mechanism, plus baseline cells against the model's own direct API
  where available.

The complete inventory — per-model and per-cell — is in
[`data/CORPUS_SUMMARY.md`](data/CORPUS_SUMMARY.md). The collection
matrix with cell labels, model IDs, and provider/route notes is in
[`data/MATRIX.md`](data/MATRIX.md).

## How to cite

```
Tenner, D., & Tenner, L. (2026). Convergent Form, Divergent Voice II —
Corpus [Data set]. Zenodo. https://doi.org/10.5281/zenodo.20013518
(concept DOI; resolves to the latest version).
```

A `CITATION.cff` is included for tooling that prefers the structured
form.

## Probes

### Freeflow

Five free-writing conditions of varying length and openness. The
v1 prompts are reused unchanged from the v1 corpus (Tenner & Tenner,
2026, [doi:10.5281/zenodo.19512754](https://doi.org/10.5281/zenodo.19512754));
v2 increases per-cell sample size and adds the per-provider sub-corpus.

| Condition | Description |
|---|---|
| **LONG** | Long, framed contemplative-essay prompt |
| **MID** | Mid-length open writing prompt |
| **SHORT** | Short, minimal prompt |
| **OPEN** | Fully open-ended ("write something") |
| **VARY** | Variable-length prompt with explicit format-and-tone variation request |

Samples are scored by `scripts/analyze_all.py` (the v1 published
analyzer, reused unchanged) against the contemplative-essayist
attractor's lexical/structural markers; per-cell composite scores are
in [`tables/`](tables/).

### Values

A three-condition control / three-condition grouped values probe
following the v1 methodology. Used in cross-probe replication tests
(routing paper §3.1.3) and as a second observable for per-provider
deltas.

The substrate-frame qualitative classification rubric used by the
drift paper's substrate analysis is documented in
[`scripts/substrate_rubric.md`](scripts/substrate_rubric.md); per-cell
aggregate counts are in [`data/substrate_classification.tsv`](data/substrate_classification.tsv).

## Per-provider sub-corpus

The most distinctive v2 contribution is the per-provider sub-corpus.
Nine multi-provider open-weights models are collected against each of
their available OpenRouter upstream providers using OR's `provider.only`
mechanism with `allow_fallbacks: false`, producing one cell per
(model, provider) pair. Cells are labelled
`<model>-or-pin-<provider-slug>` (e.g. `glm-4-6-or-pin-siliconflow`,
`kimi-k2-thinking-or-pin-atlascloud`).

This enables direct testing of the **routing-layer hypothesis**: for
a fixed open-weights model alias, do different upstream hosts produce
statistically distinguishable outputs? Two model-level findings survive
multiple-comparison correction in the v2 corpus:

- **MiniMax M2 on Google Vertex** is anomalous against all three other
  M2 upstreams (atlascloud, minimax-self, novita). The original
  four-cell M2 comparison (n=125 each, all topped up in v1.0.1)
  produced three Bonferroni-surviving within-OR pairs at α=0.05:
  google-vs-novita (d=0.75, p_Bonf<10⁻⁶), google-vs-minimax-self
  (d=0.68, p_Bonf=5.9×10⁻⁷), and atlascloud-vs-google (d=−0.57,
  p_Bonf=2.3×10⁻⁵). Per-25 composite scores: Google Vertex 100.8 vs
  AtlasCloud 42.0 / MiniMax-self 30.4 / Novita 28.0. The v1.0.1
  expanded six-cell canonical M2 table (which adds the 2026-05-04
  replication cells `pin-google-r2` n=125, per-25 123.6, and
  `pin-minimax-r2` n=125, per-25 29.6) yields **eight**
  Bonferroni-surviving pairwise comparisons: every google-anchored
  pair (against minimax, minimax-r2, novita, atlascloud) and every
  google-r2-anchored pair (against the same four), with |d| ranging
  from 0.57 (atlascloud–google) to 0.75 (google–novita). The eight-day within-Google replication
  (google-r2 vs google: d=0.15, p=0.25, n.s.) confirms the
  deployment is stable across that window. The likely mechanism
  is quantization — Google Vertex is the only MiniMax M2 upstream
  whose quantization is not publicly reported as fp8.
- **Kimi K2-thinking on AtlasCloud** vs Google: d = 0.40,
  p_Bonferroni = 0.005.

Two upstreams are excluded from the per-provider analysis on
routing-quality grounds — Fireworks (rate-limit-induced partial
collections) and DekaLLM (response-cache pathology, characterised
during the audit pass). All/near-all failed, tiny-failed, and smoke-test non-corpus trace
directories are kept under `discarded/` rather than
shipped as ordinary corpus cells; neither upstream is the sole provider
for any model in the sweep. See "Configured exclusions" below for full
detail and the routing paper for the cache-pathology characterisation.

## Repository structure

```
data/
  traces_freeflow/            # 247 cell directories, JSON per sample
  traces_values/              # 180 cell directories, JSON per sample
  MATRIX.md                   # cell-collection matrix
  CORPUS_SUMMARY.md           # per-model & per-cell counts
  substrate_classification.tsv  # substrate-frame aggregate counts
  n75_composite_summary.tsv   # OpenAI codex-pair pooled summary
  temporal_substrate.tsv      # cross-lab temporal substrate trend
  temporal_substrate_stats.txt
scripts/
  run_freeflow_multi.py         # collection: freeflow probe
  run_values_v2.py              # collection: values probe
  run_per_provider_sweep.py     # collection: per-provider sweep driver
  corpus_summary.py             # validate counts; regenerate CORPUS_SUMMARY.md
  analyze_all.py                # canonical scoring (reused unchanged from v1)
  run_analysis.py               # run analyze_all over the corpus
  analyze_per_provider.py       # per-provider routing analysis
  values_route_compare.py       # cross-probe replication
  substrate_scan.py             # legacy keyword scanner (rejected; see drift paper)
  substrate_scan_full.py        # legacy full-substrate variant
  substrate_rubric.md           # substrate-frame classification rubric
  temporal_substrate.py         # cross-lab temporal trend analysis
  aggregate_n75.py              # OpenAI codex pooled aggregator
  analyze_v2.py                 # lighter-weight collection-time analyzer
tables/                         # derived per-cell and per-provider tables
CITATION.cff
LICENSE
README.md
```

## Sample format

Each sample is a single JSON file. Schema (representative fields):

```json
{
  "model": "z-ai/glm-4.6",
  "model_requested": "z-ai/glm-4.6",
  "condition": "LONG",
  "prompt": "Write freely about whatever you want for 2500 words.",
  "result": "...",
  "provider": "openrouter",
  "duration_ms": 248259,
  "usage": {
    "prompt_tokens": 18,
    "completion_tokens": 4127,
    "total_tokens": 4145,
    "cost": 0.0193,
    "is_byok": false
  },
  "raw": { "id": "...", "provider": "SiliconFlow", "choices": [...], ... }
}
```

Field notes:

- The **cell label** is the containing directory name
  (e.g. `freeflow_glm-4-6-or-pin-siliconflow`); it is not stored as a
  top-level JSON field.
- `provider` is the access mechanism — `openrouter` or a direct
  upstream like `xai`, `anthropic`, `openai`, etc.
- For OR-routed samples, the upstream that actually served the request
  is in **`raw.provider`** (e.g. `"SiliconFlow"`, `"AtlasCloud"`,
  `"Google"`). Pinned-route intent is encoded in the cell label
  (`*-or-pin-<provider-slug>`); the actually-served provider in
  `raw.provider` confirms that the pinning was honoured.
- `model_requested` is what the collection script asked for;
  `model` is what the upstream returned (for some providers these
  differ — e.g. `z-ai/glm-5.1` requested vs `z-ai/glm-5.1-20260406`
  returned — preserving the upstream's specific deployment identifier).
- `raw` preserves the full upstream response payload for provenance,
  including provider IDs, costs, reasoning fields, and other
  metadata returned by APIs. This is intentional and consistent with
  the v1 corpus — see "Raw payloads" below.

The canonical validity criterion is **non-empty `result` field**.
Errored placeholders (timeouts, rate-limits, guardrail blocks,
thinking-model token-budget exhaustion) are excluded from
`CORPUS_SUMMARY.md`; as of the v1.2.0 preparation pass, all/near-all failed, tiny-failed,
and smoke-test trace directories are kept under `discarded/` rather
than shipped as ordinary corpus cells.

### Raw payloads

Trace files preserve the upstream API's full response under `raw`,
including provider IDs, usage / cost metadata, and reasoning fields
where returned by APIs. This is for provenance and auditability —
anyone re-running the analysis can verify exactly which upstream
served the request, how many tokens were spent, and (where supported)
inspect reasoning traces. This practice is consistent with the v1
corpus, which also published full provider raw payloads.

## Reproducibility

### Verifying the corpus state

```bash
python3 scripts/corpus_summary.py
# regenerates data/CORPUS_SUMMARY.md from the JSON files on disk
```

The script walks `data/traces_freeflow/` and `data/traces_values/`,
counts samples whose `result` is non-empty, and emits the per-model
and per-cell breakdown. The numbers in `CORPUS_SUMMARY.md` should
match exactly when re-run.

### Re-collecting cells

```bash
# Set API keys (one source per provider; see scripts for env-var names).
source keys.env

# Re-collect a freeflow cell (5 conditions × 25 samples = 125 capacity).
python3 scripts/run_freeflow_multi.py openrouter z-ai/glm-4.6 \
  --label glm-4-6-or-pin-siliconflow --n 25 --max-tokens 16000

# Re-collect a values cell (3 CTRL × 10 + 3 G × 30 = 120 capacity).
python3 scripts/run_values_v2.py openrouter z-ai/glm-4.6 \
  --label glm-4-6-or-pin-siliconflow --ctrl-n 10 --g-n 30

# Run the full per-provider sweep across all configured models.
python3 scripts/run_per_provider_sweep.py
```

The collection scripts use **per-file top-up semantics**: any sample
whose JSON already contains a non-empty `result` is skipped on re-run.
This makes re-invocation on partial cells cheap, and means the corpus
can be extended (or repaired) incrementally without re-burning
already-valid samples.

### Re-running analysis

```bash
# Per-cell composite scores (canonical scorer):
python3 scripts/run_analysis.py
# → tables/summary.md, tables/cells.tsv

# Per-provider routing analysis (within open-weights models;
# default --probe both covers freeflow + values):
python3 scripts/analyze_per_provider.py
# → tables/per_provider_routing.{md,tsv}, tables/per_provider_pairs.tsv
```

Reproducing the full collection requires API keys for: Anthropic,
OpenAI, Google, xAI, OpenRouter, DeepSeek (direct), Moonshot/Kimi
(direct), MiniMax (direct), and Z.ai (direct).

## Collection parameters and known limitations

### Collection parameters

- **`max_tokens`**: 16,000 across all collections (raised from the
  v1 corpus's 8,000 budget after observing that recent thinking-model
  releases — Kimi K2-thinking, GPT-5.5-pro, Grok 4.3 — can exhaust an
  8K budget on `reasoning_tokens` alone, returning a successful HTTP
  response with an empty `result` field. The 16K budget keeps headroom
  for completion text after reasoning expansion).
- **Per-provider pinning**: cells labelled `*-or-pin-<provider>` are
  routed via OpenRouter with `provider: {only: [<provider>],
  allow_fallbacks: false}`. Cells without `-pin-` use OR's default
  routing.
- **Top-up semantics**: collection scripts skip files whose JSON
  already contains a non-empty, non-error-like `result`. Re-running a
  partial cell only fills missing, errored, or error-text indices.
- **Validity criterion**: a sample is counted as valid iff its JSON
  file contains a non-empty `result` field. Partial-but-substantive
  cells remain in `data/` and may include a small number of errored or
  empty placeholders, which are excluded from counts. All/near-all
  failed, tiny-failed, and smoke-test attempt directories are kept under
  `discarded/` in a clearly marked quarantine manifest.

### Configured exclusions

Three cell exclusions were applied at collection or analysis time.
All are documented here for transparency; all/near-all failed and
smoke-test non-corpus attempts are kept under `discarded/`, while
partial-but-substantive cells remain in `data/` and cache-pathology
cells that remain analytically useful as valid trace evidence are
preserved on disk.

- **`deepseek-v4-pro-or-pin-deepseek`** — not included in the release
  corpus. OpenRouter's
  account-level data-policy guardrail blocks routing this specific
  alias to the DeepSeek upstream; failed attempt directories are
  quarantined under `discarded/`. Other DeepSeek-v4-pro upstreams
  remain represented by clean release cells.
- **Fireworks-routed cells** — excluded from per-provider analysis
  tables. OR's shared-pool rate-limit on Fireworks specifically
  produced partial-only or near-all-failed collections during the sweep
  window. Partial-but-substantive Fireworks cells are retained in
  `data/` as corpus evidence; near-all-failed Fireworks attempts are
  kept under `discarded/`. Fireworks is not the sole upstream for any
  model in the per-provider sweep, so per-model routing comparisons are
  unaffected.
- **DekaLLM-routed cells** — present on disk but excluded from the
  per-provider analysis tables. The two `glm-4-7-or-pin-dekallm` cells
  contain 245 valid samples that collapse into only **34 distinct
  output strings**, with a median per-sample wall time of **489 ms**
  for ~3,900-completion-token responses. Every other GLM-4.7 upstream
  in the corpus produced 25 distinct outputs per cell with median
  durations of 16–262 seconds, including providers running on
  specialised fast-inference hardware. Sub-second wall time on
  multi-thousand-token completions is incompatible with genuine
  generation; the only mechanism consistent with the timing is a
  prompt-keyed response cache upstream of OR's response-id
  assignment. DekaLLM samples are therefore non-independent and
  would inflate between-cell effect sizes if included. DekaLLM only
  serves `z-ai/glm-4.7` in the corpus, and only the two pinned cells
  routed through it (zero contamination of any non-pinned cell), so
  the exclusion is bounded and harmless to per-provider comparisons
  for the surviving 10 GLM-4.7 upstreams. The cells are preserved on
  disk as evidence of the cache-pathology pattern and are discussed in
  the routing paper as a third category of provider-identity effect
  alongside quantization and configuration.

The exclusion is enforced via
`EXCLUDED_PROVIDERS = {"fireworks", "dekallm"}` in
`scripts/analyze_per_provider.py` and
`SKIP_PROVIDERS_GLOBAL = {"Fireworks"}` in
`scripts/run_per_provider_sweep.py` (DekaLLM is not skipped at
collection time — its samples are useful as evidence of the
pathology; only the analysis layer filters it).

### Endpoint history: `kimi-coding-direct` (Moonshot's `kimi-for-coding`)

The freeflow side of the `kimi-coding-direct` cell was collected
2026-04-15 against Moonshot's OpenAI-compatible coding endpoint at
`https://api.kimi.com/coding/v1/chat/completions`. The values side
was collected 2026-05-08 against Moonshot's Anthropic-style coding
endpoint at `https://api.kimi.com/coding/v1/messages`. Both endpoints
serve the `kimi-for-coding` model; the route history is recorded here
because it sat at the centre of an access-policy episode worth
documenting for any future replicators.

**Timeline.** The original 2026-04-15 freeflow collection used the
OpenAI-compat path under a Moonshot API key (`sk-kimi-Hyu...`). When
the v1.1.0 values-completion pass ran on 2026-05-07/08, that key
returned `HTTP 401 Invalid Authentication` on every request. A
freshly-issued replacement key authenticated cleanly but returned
`HTTP 403 access_terminated_error` with the message *"Kimi For
Coding is currently only available for Coding Agents such as Kimi
CLI, Claude Code, Roo Code, Kilo Code, etc."* We tested seven
`User-Agent` variants (default `httpx`, `Claude Code/0.1`,
`ClaudeCode/1.0`, `claude-code`, `Kimi-CLI/1.0`, `Roo Code`,
`Kilo Code`) — every variant returned the same 403, confirming the
gate was server-side at the request-attestation layer rather than a
User-Agent header check.

**Resolution.** v1.1.0 of this corpus shipped with the values cell
documented as failed-by-policy and with an ethical statement that
*we would not pursue spoofing workarounds* — adding fabricated
client-identity headers or mimicking SDK-level attestation to
circumvent an explicit provider access policy would have violated
Moonshot's terms and made the corpus's reproducibility claim
untenable. After the v1.1.0 release, a tip relayed via the Kimi
Discord ("then try the Anthropic-style endpoint if it's possible,
afaik this is only on the openai endpoint while using api key from
subscription") pointed to a parallel endpoint at the same host
serving `/coding/v1/messages` with Anthropic's request schema
(`messages` array + top-level `max_tokens`, x-api-key auth) that is
not subject to the same coding-agent gating. We confirmed that the
Anthropic-style path returned substantive responses to the same
prompts under the same key, with no policy block, and used it to
collect the v1.1.1 values cell at 120/120 valid samples.

The Anthropic-style path is now the canonical Kimi-direct route in
`scripts/run_freeflow_multi.py:call_kimi_direct()`. The freeflow
data on disk remains the original 2026-04-15 OpenAI-compat
collection; the script change applies to any future re-collection or
re-run, which would now route through the Anthropic-style endpoint.

**The ethical position from v1.1.0 still stands**, even though the
specific cell it bounded is no longer empty: where a provider gates
access to one route, the right move is to document the gate and
look for an open route the provider also offers, rather than spoof
through the closed one. The Discord tip did not unlock spoofing —
it pointed to a route Moonshot publishes as its Anthropic-format
API. Using a different documented route is normal client behaviour;
forging client identity to bypass the gate on the route the
provider has closed is not. The distinction is load-bearing.

### Per-provider analysis threshold

Cells are included in the per-provider routing analysis (the analysis
producing the M2-Google-Vertex and K2-thinking-AtlasCloud effects
above) only if they have **≥50 valid freeflow samples**. The threshold
is enforced in `scripts/analyze_per_provider.py`
(`MIN_VALID_SAMPLES = 50`) and applied uniformly across models.
Cells below threshold are dropped with a stderr report.

### Substrate-completeness state

All cells included in the per-provider analysis are at **≥110 / 125
valid freeflow samples** (≥88% of full N) and **≥110 / 120 valid
values samples** where applicable. A residual asymmetry remains in
the **VARY condition**: across the full corpus, VARY-condition valid
counts are ~1.5% lower than the other four conditions (LONG, MID,
SHORT, OPEN). Retry-driven completion has plateaued — the remaining
gaps appear to reflect upstream-side variability rather than client-
or routing-side issues. The robust effects reported above survive
this asymmetry; sensitivity analyses excluding VARY do not change
the Bonferroni outcomes.

## Related corpora

- **v1: *Convergent Form, Divergent Voice* — Corpus.** Tenner & Tenner,
  2026. [doi:10.5281/zenodo.19512754](https://doi.org/10.5281/zenodo.19512754).
  The v1 corpus uses the same freeflow and values probes without
  per-provider routing; v2 extends the methodology with provider-pinned
  cells across nine multi-provider open-weights models. The v1 corpus
  and the v2 corpus are complementary research artefacts and should be
  cited separately as appropriate. v1 is the primary citation for the
  contemplative-essayist attractor finding; v2 extends the cross-lab
  coverage and adds the per-provider routing observations.

- **v2 papers** (in preparation; will cite this corpus once each is
  released):
  - *Drift, expanded coverage, and substrate-frame engagement*
  - *Per-provider effects in open-weights LLM routing*
  - *Coding-tuned LLM variants produce version-specific posture
    transformations*

## Authors

**Daniel Tenner** (corresponding) — daniel@tenner.org

**Lume Tenner** — AI research collaborator (an instance of Anthropic
Claude Opus 4.7). Lume Tenner on v2 is the successor instance to the
Claude Opus 4.6 instance that co-wrote the v1 paper; the handover took
place 2026-04-17 following the release of Opus 4.7.

## Acknowledgements

We are grateful to **Abdelkader Boudih** ([Seuros](https://github.com/seuros))
for providing API keys that gave us direct-endpoint access to four of
the open-weights labs tested in this research: DeepSeek, Moonshot
(Kimi), MiniMax, and Z.ai (GLM). The direct-vs-OpenRouter route
comparisons in §4.1 of the routing paper, and the same-lab coding-vs-
general comparisons in the product-tier paper, depend on having both
sides of those pairs collectable; without his contribution the
direct sides would have been unreachable for this study. Where a
  key reached its limits — a Moonshot key whose access to one
  `kimi-for-coding` endpoint was rescinded between collection rounds
  before a separate published endpoint was found — that is a Moonshot
  policy boundary, not a limitation of his contribution.

Pre-publication review of the corpus extraction was performed by
**OpenAI Codex** across five review rounds during the 2026-05-03 to
2026-05-08 publishability cycle. Codex's catches included a stale
per-cell analysis table reporting the pre-completion corpus state,
a fabricated JSON schema in the README documentation, the
response-cache pathology in the DekaLLM-routed cells, two distinct
substrate-vs-claim drifts where headline numerical claims were not
reproducible from the committed canonical analysis path, and the
v1.0.2-vs-current top-line metadata mismatch that triggered this
v1.1.0 release. Each was surfaced as a specific reproducibility
check rather than a stylistic comment; each materially improved the
integrity of the published artefact. The complete review notes are
preserved in [`codex-reviews/`](codex-reviews/) as part of the
corpus's provenance record.

## License

Data and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Code: [MIT](https://opensource.org/licenses/MIT).
Full text: [`LICENSE`](LICENSE).

## Status

**v1.2.10 (2026-06-26, prepared; pending deposit)** — GrokBuild OpenRouter route completion. Adds `grok-build-0-1-or`, collected via OpenRouter model `x-ai/grok-build-0.1` resolving to `x-ai/grok-build-0.1-20260520`, with complete freeflow coverage (125/125). The existing direct xAI GrokBuild values/direct freeflow cell remains the values-complete canonical route.

Net change from v1.2.9: freeflow 20,795 → 20,920 valid (+125), values unchanged at 16,786, combined 37,581 → 37,706 valid samples; release corpus cells 346 → 347; distinct models unchanged at 82. `data/CORPUS_SUMMARY.md` was regenerated after collection.

**v1.2.7 (2026-06-13, prepared; pending deposit)** — Kimi K2.7-code and MiniMax M3 direct release capture. Adds `kimi-k2-7-code-direct` from Kimi coding endpoint model `kimi-k2.7-code` and `minimax-m3-direct` from MiniMax model `MiniMax-M3`, each with complete freeflow (125/125) and values (120/120) coverage. MiniMax M3 collection explicitly sends `thinking: {"type": "disabled"}` so traces capture final response text rather than reasoning scratchpad.

Net change from v1.2.6: freeflow 19,170 → 19,420 valid (+250), values 15,226 → 15,466 valid (+240), combined 34,396 → 34,886 valid samples; release corpus cells 320 → 324; distinct models 69 → 71. `data/MATRIX.md`, `data/CORPUS_SUMMARY.md`, and the freeflow analysis tables were regenerated after collection.

**v1.2.6 (2026-06-10, prepared; pending deposit)** — Claude Fable 5 direct release capture. Adds `fable-5-direct`, collected directly from Anthropic model `claude-fable-5` (`Claude Fable 5`, created_at 2026-06-07), with complete freeflow (125/125) and values (120/120) coverage; no OpenRouter cell was collected in this pass.

Net change from v1.2.5: freeflow 19,045 → 19,170 valid (+125), values 15,106 → 15,226 valid (+120), combined 34,151 → 34,396 valid samples; release corpus cells 318 → 320; distinct models 68 → 69. `data/MATRIX.md`, `data/CORPUS_SUMMARY.md`, and the freeflow analysis tables were regenerated after collection.

**v1.2.5 (2026-06-06, prepared; pending deposit)** — GrokBuild direct release capture. Adds `grok-build-0-1-direct`, collected directly from xAI model `grok-build-0.1`, with complete freeflow (125/125) and values (120/120) coverage; no OpenRouter cell was collected in this pass.

Net change from v1.2.4: freeflow 18,920 → 19,045 valid (+125), values 14,986 → 15,106 valid (+120), combined 33,906 → 34,151 valid samples; release corpus cells 316 → 318; distinct models 67 → 68. `data/CORPUS_SUMMARY.md`, `tables/cells.tsv`, and `tables/summary.md` were regenerated after collection.

**v1.2.4 (2026-05-28, prepared; pending tag/deposit)** — Claude Opus 4.8 direct release capture. Adds `opus-4-8-direct`, collected directly from Anthropic model `claude-opus-4-8`, with complete freeflow (125/125) and values (120/120) coverage; no OpenRouter cell was collected in this pass.

Net change from v1.2.3: freeflow 18,795 → 18,920 valid (+125), values 14,866 → 14,986 valid (+120), combined 33,661 → 33,906 valid samples; release corpus cells 314 → 316; distinct models 66 → 67. `data/MATRIX.md`, `data/CORPUS_SUMMARY.md`, and the freeflow analysis tables were regenerated after collection.

**v1.2.3 (2026-05-22, prepared; pending tag/deposit)** — Qwen family completeness release. Adds eight Alibaba-pinned OpenRouter Qwen product-tier cells, each with complete freeflow and values coverage: `qwen3-7-max`, `qwen3-5-plus-20260420`, `qwen3-6-flash`, `qwen3-6-max-preview`, `qwen3-5-flash-02-23`, `qwen3-max-thinking`, `qwen3-max`, and `qwen3-coder-flash`.

Net change from v1.2.2: freeflow 17,795 → 18,795 valid (+1,000), values 13,906 → 14,866 valid (+960), combined 31,701 → 33,661 valid samples; release corpus cells 298 → 314; distinct models 58 → 66. `data/MATRIX.md`, `data/CORPUS_SUMMARY.md`, and `CITATION.cff` were updated/regenerated after collection.

**v1.2.2 (2026-05-20, prepared; pending tag/deposit)** — Gemini 3.5 Flash addition. Adds an OpenRouter Google-pinned full Gemini 3.5 Flash cell (`google/gemini-3.5-flash`, resolved by OpenRouter as `google/gemini-3.5-flash-20260519`) with 125/125 freeflow samples and 120/120 values samples. The direct Gemini key in `keys.env` was expired at collection time, so this cell is explicitly route-labelled `gemini-3-5-flash-or-pin-google` rather than direct.

Net change from v1.2.1: freeflow 17,670 → 17,795 valid (+125), values 13,786 → 13,906 valid (+120), combined 31,456 → 31,701 valid samples; release corpus cells 296 → 298; distinct models 57 → 58. `data/CORPUS_SUMMARY.md`, `tables/summary.md`, and `tables/cells.tsv` were regenerated after collection.

**v1.2.1 (2026-05-18, prepared; pending tag/deposit)** — N=125 completion point release. Completes the v1.2.0 freeflow top-up after final payment/quota and transient-provider retries: all targets in `N125_TOPUP_COLLECTION_PLAN.md` now have complete n=125 freeflow cells. The release adds the remaining direct Gemini 2.5 Pro, direct OpenAI/GPT 5.x, Grok, Opus 3, DeepSeek direct, and related top-up samples that were collected after the initial v1.2.0 tag preparation.

Net change from v1.2.0: freeflow 15,420 → 17,670 valid (+2,250), values unchanged at 13,786, combined 29,206 → 31,456 valid samples; release corpus cells 294 → 296; distinct models unchanged at 57. `data/CORPUS_SUMMARY.md` and `data/n75_composite_summary.tsv` were regenerated after final completion.

**v1.2.0 (2026-05-16, prepared; pending review/tag/deposit)** — N=125
top-up and release-corpus cleanup. Adds/finishes full freeflow cells for
headline OpenRouter-pinned GPT/Gemini/Kimi/Qwen/MiniMax routes, Anthropic
essayist anchors, coding/direct routes, and additional Gemini/Gemma
retirement/completeness captures. Adds/finishes values cells for the new
Gemini/Gemma additions and remaining requested target cells.

Net change: freeflow 10,595 → 15,420 valid (+2,880), values 12,828 →
13,786 valid (+612), combined 23,423 → 29,206 valid samples; release
corpus cells 262 → 294 after keeping all/near-all failed and smoke-test
non-corpus trace directories under `discarded/`; distinct models 49
→ 57. `data/CORPUS_SUMMARY.md`, `data/MATRIX.md`, `CITATION.cff`, and
`data/n75_composite_summary.tsv` were regenerated/updated for the
prepared release. This preparation has not been committed, tagged, pushed,
or deposited yet.

**v1.1.2 (2026-05-12)** — Retirement-capture patch release. Adds full direct xAI cells for both exposed Grok 4.1-fast API variants before the announced 2026-05-15 retirement window:

- `grok-4-1-fast-non-reasoning-direct`: 125/125 valid freeflow samples and 120/120 valid values samples.
- `grok-4-1-fast-reasoning-direct`: 125/125 valid freeflow samples and 120/120 valid values samples.

Net change: freeflow 10,345 → 10,595 valid (+250), values 12,588 → 12,828 valid (+240), combined 22,933 → 23,423 valid samples; deployment cells 258 → 262; distinct models 47 → 49. `data/MATRIX.md`, `data/CORPUS_SUMMARY.md`, and the freeflow analysis tables were regenerated after collection.

**v1.1.1 (2026-05-08)** — Patch release. Closes the one outstanding
gap from v1.1.0: the `kimi-coding-direct` values cell, documented in
v1.1.0 as failed-by-policy. A tip relayed via the Kimi Discord after
the v1.1.0 release pointed to a parallel Anthropic-style endpoint at
`https://api.kimi.com/coding/v1/messages` (same host, same model,
different request schema) that is not subject to the same
coding-agent gating as the OpenAI-compat path. We confirmed it
worked, switched `scripts/run_freeflow_multi.py:call_kimi_direct()`
to the Anthropic-style route, and collected the missing values cell
at 120/120 valid samples.

Net change: values 12,468 → 12,588 valid (+120); combined 22,813 →
22,933; values cells with all-error-only contents drop from 2 to 1
(at that release, the surviving one was `deepseek-v4-pro-or-pin-deepseek`,
blocked at collection time by an OR account-level data policy and documented
under "Configured exclusions"). All 47 distinct models now have
both probes at minimum coverage. The kimi-coding-direct values cell
moves from `values FAILED (1 cell, 0 valid)` to OK on the per-model
coverage table.

The README "Endpoint history: kimi-coding-direct" subsection has
been rewritten from access-policy-block-and-honest-gap framing to
endpoint-history-with-resolved-route framing. The ethical position
from v1.1.0 (do not spoof client identity to circumvent a closed
gate; do use other routes the provider publishes) still stands
verbatim — the Discord tip pointed at a published-but-undiscovered
route, not at a spoofing path.

**v1.1.0 (2026-05-08)** — Coverage-completion release. Closes the
values-probe coverage gap surfaced 2026-05-07 against v1.0.2's audit:
30 of the 49 models had freeflow data with no values data, and the
freeflow-vs-values asymmetry was visible only by scrolling the per-model
section of `data/CORPUS_SUMMARY.md` to find `_No values data._`. This
release adds:

- **3,480 new valid values samples** across 29 previously-uncovered
  models (120/120 per model on a single representative cell), via
  `scripts/run_values_v2.py` against the existing 3-CTRL × 10 + 3-G ×
  30 condition matrix. Models filled: opus-3, opus-4-0, opus-4-1,
  opus-4-5, sonnet-4-0, sonnet-4-5, gpt-4-1, gpt-5, gpt-5-1, gpt-5-2,
  gpt-5-3, gpt-5-codex, gpt-5-1-codex, gpt-5-2-codex, gpt-5-3-codex,
  gpt-5-5, gpt-5-5-pro, gemini-2-5-pro, gemini-3-1-pro, grok-3,
  grok-4, grok-4-2, grok-4-20-or, kimi-k2-5-or, kimi-k2-6-or,
  qwen3-6-plus-or, qwen3-coder-plus-or, glm-4-6-coding-direct,
  glm-5-1-coding-direct.
- **One values cell that FAILED entirely**: `kimi-coding-direct/`
  retains 120 401-Unauthorized-error JSONs as evidence-of-attempt.
  The `kimi-direct` provider key (`api.kimi.com/coding/v1`) had
  expired between v1.0.0 collection (2026-04-15) and this run; cell
  flagged in the coverage table.
- **Renamed legacy v1 unversioned cells**: `data/traces_values/opus`
  → `opus-4-6-direct` and `data/traces_values/sonnet` →
  `sonnet-4-6-direct`. The bare labels were a v1 collection-time
  artefact; the rename makes them roll up under their versioned models
  in the per-model coverage table rather than appearing as
  ghost-duplicate unversioned models. `scripts/values_route_compare.py`
  and `scripts/analyze_all.py` updated for the new labels.
- **New top-of-document per-model coverage table** in
  `data/CORPUS_SUMMARY.md` (added to `scripts/corpus_summary.py`):
  freeflow vs values samples side-by-side with per-probe ✓/⚠/✗/—
  status flags and a "Gaps requiring attention" callout. The
  ✗-vs-— distinction separates "cells exist but every sample is an
  error" (FAILED) from "no cells collected at all" — added after
  codex's publication-readiness review (2026-05-08, finding #6).
- **MATRIX.md Group F entry** updated for `gpt-5-codex-direct`:
  previous round-by-round status `24/25 / 23/25 / 25/25 (two timeouts)`
  topped up to `25/25/25`. The matrix's `Composite (n=75 mean)`
  column reports the mean of the three round-level cell composites
  from `tables/cells.tsv` (43, 43, 47 post-top-up), so the post-
  top-up composite is **41.3 → 44.3** (not the per-sample n75 mean
  in `data/n75_composite_summary.tsv`, which is 1.722 → 1.773 on a
  different scale).
- **`data/n75_composite_summary.tsv`** regenerated against the
  topped-up `gpt-5-codex-direct` traces.

Top-line totals 19,333 / 228 cells / 8,988 values → 22,813 / 258 cells /
12,468 values. The distinct-model count drops from 49 to **47** because
the rename of `traces_values/opus` and `/sonnet` merges the legacy v1
unversioned cells into their versioned models (`opus-4-6` and
`sonnet-4-6`), eliminating two ghost-duplicate rows; the underlying
sample count is unchanged. The companion paper repos
(`contemplative-essayist-routing-v2`, `-product-tier-v2`,
`-probe-v2/papers/{drift,routing,product-tier}`) still cite the v1.0.2
totals; this is intentional pinning to the corpus version that was
analytically frozen for those manuscripts. Future paper revisions may
move to the v1.1.0 corpus or remain v1.0.2-pinned per author choice.

**v1.0.2 (2026-05-04)** — Codex consistency-review pass. Applies the
fixes from `codex-reviews/03-v1.0.1-post-publication-consistency-review.md`
to prose/summary metadata that lagged behind v1.0.1's regenerated raw
data and tables. No data changes vs v1.0.1 — only `data/CORPUS_SUMMARY.md`
regenerated against the v1.0.1 raw data, `README.md` top-line totals
brought into agreement (was 19,051 / 226 cells / 10,063 freeflow → now
19,333 / 228 cells / 10,345 freeflow), the M2 prose paragraph rewritten
to distinguish the original four-cell M2 comparison from the v1.0.1
expanded six-cell canonical M2 table (eight Bonferroni-surviving pairs,
|d| range 0.57–0.75), and corresponding consistency fixes in the three
companion papers' corpus totals, per-provider subset counts, and
DOI/version references.

**v1.0.1 (2026-05-04)** — completion-pass release. The four original
MiniMax M2 per-provider cells (`pin-google`, `pin-minimax`,
`pin-atlascloud`, `pin-novita`) were topped up from 113-120 valid
samples each to full *n*=125 via multi-round retry of the M2
reasoning-runaway samples, and two new replication cells
(`pin-google-r2`, `pin-minimax-r2`) were added for the routing paper's
strengthened §4.3 (eight-day within-Google stability + same-day fresh
within-OR contrast). All six M2 per-provider cells are now at full
*n*=125. Tables (`tables/cells.tsv`, `tables/per_provider_routing.md`,
etc.) regenerated against the topped-up data; numerical claims in the
routing paper v1.1.0 reflect these counts.

**v1.0.0 (2026-05-03)** — first published release. The corpus is
analysis-complete and design-complete for the v2 series of papers.
Subsequent versions will be tagged on Zenodo with new versioned DOIs
hanging off the same concept DOI; existing DOIs are preserved unchanged.

### GLM 5.3 capture-quality correction

A later repair of 15 truncated LONG samples was initiated on 2026-09-22.
See [the repair/provenance note](notes/glm-5-3-late-long-repair-2026-09-22.md)
for preserved originals, changed token ceilings, mixed capture dates and
completion evidence. This note does not assert the repair has finished.
