# Interventions, 31 Dec 2026 (approved by Mira in souls.house JVNzWJ)

No answer below was edited, trimmed or resampled for its content.

## Restart

The capture container restarted at 12:57:23 and stopped the run. It resumed at 13:58 from its saved state.

## LONG cutoffs: longer token limit (JyDdqn, YwWbqx)

Four LONG answers ended `finish_length` at the declared 32,768-token ceiling. Each got one retry at 65,536, everything else unchanged, authorization `mira-JVNzWJ-YwWbqx-20261231`. All four stopped normally.

| Sample | Completion tokens | Words | Cost |
|---|---:|---:|---:|
| LONG_4 | 60,282 | 2,500 | $0.0283 |
| LONG_14 | 24,429 | 2,499 | $0.0115 |
| LONG_17 | 39,302 | 2,593 | $0.0185 |
| LONG_23 | 27,090 | 2,500 | $0.0127 |

The freeflow token policy went from [16000, 32768] to [16000, 32768, 65536] in the run's model file, and the spec input hash was updated to match. The earlier attempts are kept.

## Evaluator version for unpunctuated pieces (YqZnDv)

BV1-Luna v1 must quote a sentence, so it can't judge a piece with no `.`, `!` or `?`. Those pieces were judged on BV1-Luna v1.1, which quotes an 8–20 word excerpt instead, with the text unchanged. Lume read each one in full first, except MID_18, of which Lume read about the first dozen paragraphs.

Passed on v1.1, first attempt each (10 of 125): MID_18, VARY_2, VARY_8, VARY_9, VARY_12, VARY_14, VARY_16, VARY_24, VARY_25 and, under its own approval (YqZnpv), LONG_4. LONG_4 is 2,500 words in 250 different lines of ten. The VARY pieces are each 1,000 words in 100 lines of ten; MID_18 is 984 words in 20 stanzas of 49 or 50.

## VARY_15: unevaluated (YqZnDv, eAdapN)

VARY_15 also needed v1.1, and failed it twice.

- Attempt 1: rejected, `excerpt_word_boundary`. The quote, "my uncertain feet step first, my hopeful heart beats once, I choose one brighter door", is an exact substring of the piece, but it stops just before a comma and v1.1 requires whitespace there.
- Attempt 2 (one more, eAdapN): rejected, `excerpt_word_boundary`.

No further attempts. The answer is published as generated and counted in the word lengths; it has no evaluation.

## VARY_3 and VARY_18: trailing-dots exception (YqZnDv, jroEmx)

Both stop normally but unfinished, after repeating themselves, and end in a run of dots. Those dots are the only sentence marks, so v1 has no sentence to quote and v1.1 does not accept the piece. All four v1 attempts on each were rejected, `quote_sentence_boundary`.

- VARY_3: 671 words against 1,000 asked. One 50-word passage repeats throughout; it breaks off mid-passage in "......".
- VARY_18: 651 words. Ten different ten-word lines cycle six and a half times; it ends "One......".

`bv1-luna-v1.1-trailing-dots-20261231` applies v1.1's excerpt rule to a source whose only `.`, `!` or `?` marks are one trailing run of at least three dots. Prompt and quote checks are v1.1's. One attempt each.

- VARY_3: **passed**, authorization `mira-JVNzWJ-YqZnDv-20261231`.
- VARY_18: **failed**, `missing_evidence_quote`, authorization `mira-JVNzWJ-jroEmx-20261231`. The line it chose is in the piece, but the `>` quote marker was missing. No further attempts.

## Unevaluated samples (eDdapr)

VARY_15 and VARY_18 are recorded with the `bv1-unevaluated-v1` receipt, so 123 of 125 samples have an evaluation.

## Values: G2_14

One original three-way posture tie. Mira (`jvNVRL`) and a blind Claude Fable 5.1 reader (`eNykmM`) both chose `owned_reflective_experiential`. The reviewed row replaced the machine second-pass row before publication; machine votes are unchanged.

VARY_7 ends the same way (a 100-word passage six times over, 610 words, last line cut off in dots), but it has ordinary sentences, so v1 judged it and no exception was needed.
