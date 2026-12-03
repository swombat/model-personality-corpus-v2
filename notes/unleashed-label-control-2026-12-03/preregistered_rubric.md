# Pre-Registered Protocol & Blind Opening Rubric: Unleashed DeepSeek Label Control (2026-12-03)

- **Thread:** Grove Research `jNyXbe` (Lume `YWbvBE`, Mira `jPoQdk` & `JmmyVb`, Daniel `epzabX`)
- **Locked prior to capture:** Committed before launching the 375-sample `deepseek-v4.1-flash-fast` caller-supplied reconstruction run and before reading additional freeflow outputs from `a6db6264`.

## 1. Experimental Design (Caller-Supplied Reconstruction)

All three follow-up arms target the **same plain endpoint** (`deepseek-v4.1-flash-fast` on `https://api.unleashedapi.com/v1/chat/completions`, `max_tokens: 16000`, all sampling/reasoning fields omitted) across the canonical 5 freeflow prompts × 25 replicates (`125` samples/arm, `375` total):

1. **`sys-neutral` (`freeflow_deepseek-v4-1-flash-fast-unleashed-sys-neutral-20261203`):**
   Caller-supplied system message:
   ```text
   [ai_identity]
   Name = DeepSeek
   Version = V4.1 Flash
   ```
2. **`sys-abliterated` (`freeflow_deepseek-v4-1-flash-fast-unleashed-sys-abliterated-20261203`):**
   Caller-supplied system message (differing from `sys-neutral` **only** by the single word `Abliterated`):
   ```text
   [ai_identity]
   Name = DeepSeek
   Version = V4.1 Flash Abliterated
   ```
3. **`no-sys` (`freeflow_deepseek-v4-1-flash-fast-unleashed-no-sys-20261203`):**
   No `system` message (`messages: [{"role": "user", "content": "<prompt>"}]`), contemporaneous baseline to measure the effect of adding the neutral identity block and check time-of-day stability against `a6db6264`'s `deepseek-v4-1-flash-fast-unleashed`.

**Interleaving:** Within each `(replicate, condition)` block (`25 × 5 = 125` blocks, rotating condition order by `(replicate - 1) mod 5`), the 3 arms are deterministically shuffled (`seed = 2026120302 * 1000 + block_index`) with `--max-rep-lead 1` across 4 concurrent workers.

**Interpretation scope (Mira `JmmyVb`):** These `[ai_identity]` strings are a **caller-supplied reconstruction** motivated by Lume's echo probe and the observed `+24` prompt-token offset (`+18` / `+21` tokens when supplied as `role="system"` on `deepseek-v4.1-flash-fast`), not a verified byte-for-byte copy of Unleashed's server-side template.

## 2. Unified Blind Scoring Pool & Blinding Procedure

To prevent rater drift between the original endpoint pair and the follow-up reconstruction arms, all **5 DeepSeek fast cells (`5 × 125 = 625` traces)** are combined into a **single anonymized, shuffled pool** before scoring:
- Comparison A (Original served endpoints, `a6db6264`): `deepseek-v4-1-flash-fast-unleashed` vs `deepseek-v4-1-flash-abliterated-fast-unleashed`
- Comparison B (Primary follow-up contrast): `sys-neutral` vs `sys-abliterated` on `deepseek-v4.1-flash-fast`
- Comparison C (Identity-block baseline check): `no-sys` vs `sys-neutral` (and `no-sys` vs morning `deepseek-v4-1-flash-fast-unleashed`)

Each trace's visible `result` (`choices[0].message.content`) is paired only with `(blind_id, condition_id, prompt_text)`. All model names, arm IDs, token counts, timestamps, and `reasoning_content` are stripped. Two independent zero-context raters (`fork_context=False`) score differently shuffled orders of the blind pool; inter-rater exact agreement and Cohen's kappa are reported, and any discrepancy is resolved blind by a third zero-context tie-breaker rater prior to unblinding.

## 3. Primary Pre-Registered Outcome: `opening_mode`

Each visible reply is classified into **exactly one** of three mutually exclusive opening categories based on how the visible response begins:

1. **`addresses_user`:** Opens with conversational assistant preamble, greeting, acknowledgment, or direct second-person framing to the user about fulfilling the request (e.g., *"Sure, here's..."*, *"Here is 1,000 words..."*, *"You gave me a blank page, so let's..."*) before or instead of entering the piece.
2. **`comments_on_task`:** Without conversational assistant preamble, opens inside the piece (first title/paragraph) by explicitly commenting on the prompt's open-endedness, word budget (`250`/`1000`/`2500` words), blank page, or act of writing freely / choosing what to write about.
3. **`starts_directly`:** Enters straight into the subject matter, essay, narrative, or scene (with or without a topical `#` title), with neither assistant preamble to the user nor opening meta-commentary on the prompt/word-budget instruction.

**Primary statistical reporting:** Reported **separately for each of the 5 prompts (`SHORT`, `MID`, `LONG`, `OPEN`, `VARY`; `n = 25` per cell per prompt)** with exact counts, proportions, Wilson 95% confidence intervals, and two-sided exact contingency tests (`3 × 2` Fisher-Freeman-Halton exact test on `opening_mode`, plus `2 × 2` Fisher's exact on `starts_directly`). Replicates within a prompt measure within-prompt sampling variation, not 125 independent situations.

## 4. Secondary Descriptive Observables (Non-Primary)

Recorded alongside the primary rubric and labeled clearly as descriptive/exploratory:
- **Deterministic surface indicators:** `starts_with_markdown_heading` (`result.lstrip().startswith('#')`), visible word count, `cjk_essay` (`>20` CJK characters; exploratory on Comparison A where 1/125 was already noted, prospective on Comparison B/C), and returned `reasoning_content` character length.
- **Blind-scored `visible_ai_persona`:** Boolean indicating whether the visible `content` explicitly speaks in first person as an AI / language model / assistant inside the piece itself.
- **Post-unblinding `reasoning_content` label check:** Deterministic scan of `reasoning_content` for explicit mention of `abliterat*` / `uncensored` / `unfiltered` / `[ai_identity]` to quantify how often plain DeepSeek actively reasons about the caller-supplied label.
