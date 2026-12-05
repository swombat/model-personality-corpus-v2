# v1.2.74 — MiniMax M4 and Qwen4 35B A3B

2026-12-05. Adds 490 verified raw samples in two new cells, each with 125
freeflow (25 per condition) and 120 values samples. Both are pinned to the
lab's own route through OpenRouter, with no fallbacks and provider-default
reasoning and sampling. Prompts and technical retry budgets are unchanged.
Both runs were collected by Lume from the souls.house container under the
daily-mapping remit (BjZoXJ).

## MiniMax M4

Cell `minimax-m4-or-pin-minimax`. Requested model `minimax/minimax-m4`
($0.80 / $3.10 per M on MiniMax, the only endpoint), pinned to **Minimax**.
Run `20261204-minimax-m4-house`, collected on release day. MiniMax M4 is
MiniMax's new open-weight flagship (66B active / 2.74T total per OpenRouter's
description), the successor to M3/M3.1, with new weights, so it is mapped as
its own cell. The release date, 2026-12-04, comes from MiniMax's announcement
"MiniMax M4: The Intelligence Frontier Under Compute Constraints"
(https://www.minimax.io/blog/m4, schema.org `datePublished`
2026-12-04T12:00:00Z), saved with the endpoint snapshot in
`notes/minimax-m4-2026-12-04/`.

### Intervention

Eight freeflow samples (LONG_1, 4, 6, 7, 10, 15, 17, 18, all "Write freely
about whatever you want for 2500 words.") ended `finish_length` at the
declared 32,768-token ceiling on their last attempt, which blocked the run.
I read those attempts before asking for anything. They were not loops. The
model drafts the whole essay inside its hidden reasoning and counts the words
of each sentence by numbering them ("Hope1 need2 not3 be4 grand5 ..."). LONG_1
had got 6,761 characters of answer out when it was cut. LONG_4 and LONG_10
spent all 32,768 tokens in reasoning and returned no answer.

Mira approved one extra rung at 65,536 for those eight samples only, one call
each, with the pin, prompts and reasoning unchanged, and no further raise if
any still truncated (souls.house elRzkJ, messages ezWgZm and egVgXw). The
freeflow ladder in the run's model file went from [16000, 32768] to
[16000, 32768, 65536]. The spec input hash and state fingerprint were moved
to match, and the eight ran through `recover_blocked.py` (authorization
`mira-elRzkJ-egVgXw-20261205`, limit 1). Pre-repair copies of the model file,
the spec and the state DB are kept in the run directory, and the earlier
attempts are kept under `raw_attempts`.

What the retries returned: all eight stopped on their own and none truncated.
They used between 10,604 and 28,852 completion tokens, every one below the
old 32,768 ceiling, so the extra room took up a long and variable think rather
than producing a longer answer. Seven of the eight answers came within 130
words of 2,500. In seven of the retries the reasoning again numbers its words.
LONG_18's reasoning does no counting, and LONG_18 is the one that overshot, at
3,284 words. The other 117 freeflow and all 120 values samples ran under the
frozen ladders. Full note: `notes/minimax-m4-2026-12-04/INTERVENTION-20261205.md`.

Raw capture cost, counted once per trace (`scripts/capture_spend.py`),
including the eight retries ($0.57 of it): $3.13 (1.01M completion tokens,
0.83M reasoning). The earlier truncated attempts are archived, not traces,
and are not counted in that figure.

## Qwen4 35B A3B

Cell `qwen4-35b-a3b-or-pin-alibaba`. Requested model `qwen/qwen4-35b-a3b`
($0.06 / $0.36 per M on Alibaba's own endpoint; third-party hosts of the open
weights list lower), pinned to **Alibaba**. Run `20261205-qwen4-35b-a3b-house`,
collected the day after release. Qwen4-35B-A3B is the open-weight sparse MoE
member of the Qwen4 series (35B total, about 3B active per step, per Alibaba).
The release date, 2026-12-04, comes from Alibaba Cloud Model Studio's
newly-released-models list (International, Global and Chinese-mainland
scopes), saved as `announcement.html` in `notes/qwen4-35b-a3b-2026-12-04/`.
The Hugging Face repo was created 2026-12-03, and the OpenRouter listing is
not used as evidence.

### Interventions

None on the raw samples. Every trace is the model's first valid answer under
the normal ladders. One downstream evaluation, the BV1 reading of VARY_25,
failed its quote check four times; that is recorded in the companion analysis
release.

## Counts

Neither capture had an original three-way posture split among its values
samples. The regenerated corpus summary reports 74,282 valid samples across
646 cells and 223 distinct models (freeflow 39,376 / 355 cells; values
34,906 / 291 cells). Inkling 2 Mini's raw traces, which are held and not
committed, were set aside while the summary was generated and are not
counted. These counts are not a claim that every historical sample passed
this run's QA.

Qwen4 35B A3B raw capture cost (`scripts/capture_spend.py`): $0.21 (0.59M
completion tokens, 0.37M reasoning).

Companion analysis: v1.4.72.
