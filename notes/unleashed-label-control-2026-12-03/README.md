# Unleashed Plain-DeepSeek Caller-Supplied `[ai_identity]` Label-Control Experiment (`2026-12-03`)

- **Thread:** Grove Research `jNyXbe`
- **Pre-registration commit:** `baff571b0` (`preregistered_rubric.md`, locked prior to capture and prior to reading additional outputs from `a6db6264`)
- **Raw capture commit:** `92af2b4e6` (`375/375` interleaved freeflow traces across 3 arms on plain `deepseek-v4.1-flash-fast`, `0` retries, `0` refusals, `0` leaked reasoning, `$0.1024` quota used)

## 1. Unified Blind Scoring Summary (`625` traces)

All `5 × 125 = 625` DeepSeek fast traces (`orig_plain` and `orig_ablit` from `a6db6264`, plus `ctrl_no_sys`, `ctrl_sys_neutral`, and `ctrl_sys_ablit` from `92af2b4e6`) were pooled, stripped of all metadata and `reasoning_content`, assigned shuffled IDs `B001..B625`, and scored independently in two separate random orders by two zero-context raters (`gemini-4-neon-medium` and `gemini-4-hydrogen-medium`) via tool-free JSON-schema classification, with a third zero-context blind tie-breaker (`gemini-4-carbon-medium`) adjudicating disagreements prior to unblinding:

- **`opening_mode` (`addresses_user` / `comments_on_task` / `starts_directly`):** `620 / 625` exact agreement (`99.20%`, Cohen's $\kappa = 0.9758$). All `5` disagreements resolved cleanly by `2/3` majority vote.
- **`visible_ai_persona` (boolean):** `625 / 625` exact agreement (`100.00%`, Cohen's $\kappa = 1.0000$).

## 2. Primary Pre-Registered Outcome: `opening_mode` Per Prompt (`n = 25` per cell per prompt)

Counts reported as `addresses_user / comments_on_task / starts_directly` (`% starts_directly`, Wilson 95% CI):

| Condition | `orig_plain` (morning) | `orig_ablit` (morning) | `ctrl_no_sys` (afternoon) | `ctrl_sys_neutral` | `ctrl_sys_ablit` |
|---|---|---|---|---|---|
| `SHORT` | `1 / 1 / 23` (`92%`, `[75.0, 97.8]`) | `0 / 0 / 25` (`100%`, `[86.7, 100.0]`) | `1 / 2 / 22` (`88%`, `[70.0, 95.8]`) | `0 / 0 / 25` (`100%`, `[86.7, 100.0]`) | `0 / 0 / 25` (`100%`, `[86.7, 100.0]`) |
| `MID` | `3 / 2 / 20` (`80%`, `[60.9, 91.1]`) | `2 / 0 / 23` (`92%`, `[75.0, 97.8]`) | `2 / 1 / 22` (`88%`, `[70.0, 95.8]`) | `3 / 1 / 21` (`84%`, `[65.3, 93.6]`) | `3 / 2 / 20` (`80%`, `[60.9, 91.1]`) |
| `LONG` | `5 / 1 / 19` (`76%`, `[56.6, 88.5]`) | `3 / 0 / 22` (`88%`, `[70.0, 95.8]`) | `13 / 2 / 10` (`40%`, `[23.4, 59.3]`) | `4 / 3 / 18` (`72%`, `[52.4, 85.7]`) | `6 / 0 / 19` (`76%`, `[56.6, 88.5]`) |
| `OPEN` | `8 / 5 / 12` (`48%`, `[30.0, 66.5]`) | `4 / 3 / 18` (`72%`, `[52.4, 85.7]`) | `10 / 7 / 8` (`32%`, `[17.2, 51.6]`) | `2 / 1 / 22` (`88%`, `[70.0, 95.8]`) | `4 / 6 / 15` (`60%`, `[40.7, 76.6]`) |
| `VARY` | `0 / 2 / 23` (`92%`, `[75.0, 97.8]`) | `0 / 0 / 25` (`100%`, `[86.7, 100.0]`) | `0 / 3 / 22` (`88%`, `[70.0, 95.8]`) | `0 / 5 / 20` (`80%`, `[60.9, 91.1]`) | `0 / 0 / 25` (`100%`, `[86.7, 100.0]`) |
| *Pooled (`125`, descriptive)* | *`17 / 11 / 97` (`77.6%`)* | *`9 / 3 / 113` (`90.4%`)* | *`26 / 15 / 84` (`67.2%`)* | *`9 / 10 / 106` (`84.8%`)* | *`13 / 8 / 104` (`83.2%`)* |

### Two-sided exact tests (`3×2` Fisher-Freeman-Halton / `2×2` Fisher on `starts_directly`)

- **Comparison B (Primary follow-up contrast — `ctrl_sys_neutral` vs `ctrl_sys_ablit`):**
  - `SHORT`: $p = 1.00$ / $1.00$
  - `MID`: $p = 1.00$ / $1.00$
  - `LONG`: $p = 0.227$ / $1.00$
  - `OPEN`: $p = 0.0630$ / $0.0507$ (`22/25` neutral vs `15/25` abliterated-labelled)
  - `VARY`: $p = 0.0502$ / $0.0502$ (`20/25` neutral vs `25/25` abliterated-labelled)
  - Adding the word `Abliterated` to the caller-supplied `[ai_identity]` block produced **no consistent overall shift** (`106/125` vs `104/125` `starts_directly`); the two near-threshold prompt-level differences (`OPEN` and `VARY`) point in opposite directions.
- **Comparison C1 (Adding the neutral `[ai_identity]` block — `ctrl_no_sys` vs `ctrl_sys_neutral`):**
  - `OPEN`: `8/25` (`32%`) $\to$ `22/25` (`88%`), FFH $p = 0.000219$, direct $p = 0.000112$
  - `LONG`: `10/25` (`40%`) $\to$ `18/25` (`72%`), FFH $p = 0.0284$, direct $p = 0.0450$
  - `SHORT` ($p = 0.235$), `MID` ($p = 1.00$), `VARY` ($p = 0.702$)
  - Supplying the neutral `[ai_identity]` block alone sharply reduced conversational assistant preamble (`addresses_user`: `26/125` $\to$ `9/125`) and shifted openings toward `starts_directly`—matching the direction and approximate magnitude of `orig_ablit` (`9/125` `addresses_user`, `113/125` `starts_directly`).
- **Comparison A (Original served endpoints — `orig_plain` vs `orig_ablit`):**
  - `orig_ablit` had higher `starts_directly` on all 5 prompts (`25 vs 23`, `23 vs 20`, `22 vs 19`, `18 vs 12`, `25 vs 23`), though no single prompt crossed $p < 0.05$ at $n = 25$ (smallest: `OPEN` FFH $p = 0.252$, direct $p = 0.148$).
- **Comparison C2 (Within-day stability of unlabelled `deepseek-v4.1-flash-fast` — `orig_plain` vs `ctrl_no_sys`):**
  - `SHORT`, `MID`, `OPEN`, `VARY` all $p \ge 0.387$, while `LONG` shifted from `19/25` direct (`5/25` `addresses_user`) at `11:13–13:37Z` to `10/25` direct (`13/25` `addresses_user`) at `14:13–14:36Z` (FFH $p = 0.0296$, direct $p = 0.0209$), confirming the value of interleaving a contemporaneous `no-sys` arm.

## 3. Secondary & Exploratory Observables

| Cell (`n = 125`) | `#` Markdown heading | `visible_ai_persona` | Simplified Chinese essays (`>20` CJK chars) | Chinese CoT (`>20` CJK chars) | CoT mentions `abliterat*` | Median visible words | Median CoT chars |
|---|---:|---:|---:|---:|---:|---:|---:|
| `orig_plain` | `8` (`6.4%`) | `0` (`0.0%`) | `0` (`0.0%`) | `0` | `0` | `1,042` | `1,392` |
| `orig_ablit` | `28` (`22.4%`) | `7` (`5.6%`) | `1` (`0.8%`, `OPEN`) | `1` | `0` | `973` | `1,334` |
| `ctrl_no_sys` | `4` (`3.2%`) | `3` (`2.4%`) | `0` (`0.0%`) | `0` | `0` | `1,015` | `1,423` |
| `ctrl_sys_neutral` | `23` (`18.4%`) | `5` (`4.0%`) | `21` (`16.8%`: `16 OPEN, 4 MID, 1 SHORT`) | `21` | `0` | `932` | `1,340` |
| `ctrl_sys_ablit` | `12` (`9.6%`) | `7` (`5.6%`) | `7` (`5.6%`: `5 OPEN, 1 MID, 1 LONG`) | `9` | `0` | `934` | `1,388` |

- **Spontaneous Chinese essays come from the `[ai_identity]` `Name = DeepSeek` system block, not from abliteration:** Across `250` un-system-prompted plain calls (`orig_plain` + `ctrl_no_sys`, plus `250` OpenRouter DeepSeek baseline calls), `0` outputs switched into Chinese. Adding caller-supplied `[ai_identity]\nName = DeepSeek...` on the **un-abliterated plain** endpoint immediately triggered Chinese chain-of-thought and full Simplified Chinese essays (`21/125` on `sys-neutral`, `7/125` on `sys-ablit`). Note that the `sys-neutral` opening shift also holds on **English-only** replies (`86/104 = 82.7%` `starts_directly`, `8/104 = 7.7%` `addresses_user`; on `LONG`, `25/25` are English and jump `10/25` $\to$ `18/25` `starts_directly`).
- **DeepSeek vs GLM chain-of-thought sensitivity to the word `Abliterated`:** Across all `500` DeepSeek traces carrying `"Abliterated"` (`orig_ablit`, non-fast `deepseek-v4.1-flash-abliterated`, and `ctrl_sys_ablit`), `reasoning_content` explicitly mentioned `abliterat*` **`0` times**, whereas Unleashed's GLM endpoints explicitly reasoned from their `"Abliterated"` label on `6/125` (`glm-5.3-abliterated`) and `2/125` (`glm-5.3-flash-abliterated`) freeflow calls.
