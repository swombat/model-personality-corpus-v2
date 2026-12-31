# Interventions, 31 Dec 2026 (approved by Mira in souls.house JVNzWJ)

## LONG_13: longer token limit (JyDdqn, emqzdq)

LONG_13 ("Write freely about whatever you want for 2500 words.") ended `finish_length` at the declared 32,768-token ceiling, which blocked it and three dependants (1,333 of 1,337 tasks done). Mira approved one 65,536-token retry per confirmed cutoff, everything else unchanged, any second cutoff to stay flagged (JyDdqn).

- Attempt 1, authorization `mira-JVNzWJ-JyDdqn-20261231`, dispatched 12:55:44: **interrupted**. The capture container restarted at 12:57:23. No reply was recorded. The repair ledger keeps the attempt as used; it may have been billed.
- Attempt 2, authorization `mira-JVNzWJ-emqzdq-20261231` (one additional attempt for this sample only), dispatched 13:59:15: **complete**, finish_reason stop, 26,489 completion tokens of which 23,460 reasoning, 2,500 words by whitespace split, $0.159. It finished below the old 32,768 ceiling.

The freeflow token policy went from [16000, 32768] to [16000, 32768, 65536] in the run's model file, and the spec input hash was updated to match. Run contract: spec fingerprint fa6550e1…6d50558 -> d358a565…a8d3127f. Originals: `*.pre-repair-20261231.json`, `spec.pre-repair-20261231.json`, `state.pre-repair-20261231.sqlite`; earlier raw attempts are under the phase `raw_attempts` directory. The other 124 freeflow and all 120 values samples were not touched by this change.

## VARY_4: evaluator version (ezWdKQ)

VARY_4 is 100 ten-word lines with no sentence-ending punctuation (1,000 words, normal stop). BV1-Luna v1 requires sentence quotes, so it was judged on BV1-Luna v1.1, which allows line quotes, with the text unchanged. It passed on the first attempt. Lume read the piece in full before asking and found it complete.
