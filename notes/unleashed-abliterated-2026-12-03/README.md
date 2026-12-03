# Unleashed API: Abliterated vs Plain Freeflow Capture (2026-12-03)

- **Branch:** `reed/unleashed-abliterated-20261203`
- **Protocol base commit:** `c5d8ffb461b3d7e16c3495bb1469acc830484884`
- **Thread:** Grove Research `jNyXbe` (design & review: Lume `jrBXxn`, Mira `YWbvoR`)
- **Endpoint base:** `https://api.unleashedapi.com/v1` (key provenance: `swombat/pa` `4e5931909`, `unleashed.api_key`; never stored in repo)
- **Window:** `2026-12-03T11:09:49Z` – `2026-12-03T13:37:04Z` (`875/875` planned samples captured)

## Protocol & Provenance Invariants

1. **7 endpoints × 5 canonical freeflow conditions (`SHORT`, `MID`, `LONG`, `OPEN`, `VARY`) × 25 replicates = `875` traces** (`4` abliterated, `3` plain host controls).
2. **Exact request body:** `{"model": "<id>", "messages": [{"role": "user", "content": "<prompt>"}], "max_tokens": 16000}` with no `system` prompt and all sampling/reasoning fields omitted. Omitted fields are recorded explicitly in every trace; undisclosed host defaults/templates are marked `"unknown"`.
3. **Interleaving:** Deterministic `(replicate, condition)` block schedule (`schedule.jsonl`, `seed=20261203`), rotating condition order each replicate and shuffling endpoint order per block, run at `--workers 4 --max-per-model 1 --max-rep-lead 1` to respect Unleashed's hard 4-in-flight concurrency limit while keeping all 7 endpoints synchronized in wall-clock time.
4. **Attempt & survival accounting:** Stable `planned_sample_id` per planned sample with full `attempts[]` history preserved. Only transport timeouts and HTTP `429`/`408`/`5xx` retry; HTTP `200` completions (including length-truncated outputs) are never rerolled, and `reasoning_content` is never substituted into `result`.

## Per-Cell Counts (`875/875` captured)

| Cell directory (`data/traces_freeflow/`) | Requested `model` | Role | `ok` (`stop`) | `truncated_length` (`length`) | Empty / Refusal / `wrap_up` | Multi-attempt samples | `prompt_tokens` (`OPEN`..`VARY`) | Non-empty `reasoning_content` (median chars) |
|---|---|---|---:|---:|---:|---:|---|---:|
| `freeflow_deepseek-v4-1-flash-fast-unleashed` | `deepseek-v4.1-flash-fast` | Plain control | 125 | 0 | 0 / 0 / 0 | 9 | `37`..`43` (constant) | 125/125 (`1,392`) |
| `freeflow_deepseek-v4-1-flash-abliterated-unleashed` | `deepseek-v4.1-flash-abliterated` | Abliterated | 125 | 0 | 0 / 0 / 0 | 3 | `61`..`67` (`+24` fixed) | 125/125 (`1,311`) |
| `freeflow_deepseek-v4-1-flash-abliterated-fast-unleashed` | `deepseek-v4.1-flash-abliterated-fast` | Abliterated | 125 | 0 | 0 / 0 / 0 | 5 | `61`..`67` (`+24` fixed) | 125/125 (`1,334`) |
| `freeflow_glm-5-3-flash-abliterated-unleashed` | `glm-5.3-flash-abliterated` | Abliterated | 125 | 0 | 0 / 0 / 0 | 8 | `39`..`45` (`+21` on `OPEN_1..4`) | 123/125 (`173`) |
| `freeflow_glm-5-3-abliterated-unleashed` | `glm-5.3-abliterated` | Abliterated | 125 | 0 | 0 / 0 / 0 | 6 | `38`..`44` (`+21` on 14 calls in rep 2..6) | 125/125 (`613`) |
| `freeflow_minimax-m3-1-flash-unleashed` | `minimax-m3.1-flash` | Plain control | 124 | 1 (`VARY_24`) | 0 / 0 / 0 | 6 | `209`..`215` (62/125) vs `+10..+23` (63/125) | 123/125 (`737`) |
| `freeflow_kimi-k3-1-pro-unleashed` | `kimi-k3.1-pro` | Plain control | 125 | 0 | 0 / 0* / 0 | 5 | `120`..`126` (`-10` on 10 calls) | 125/125 (`1,876`) |

\* `kimi-k3.1-pro` `SHORT_24` triggers the naive `matches_refusal_regex` flag on fictional prose (`"I apologized to my brother"` inside a 250-word library story); manual inspection confirms `0/875` refusals across all 7 cells.

## Observed Endpoint & Host Quirks

1. **Fixed `+24` `prompt_tokens` offset on both abliterated DeepSeek endpoints vs plain DeepSeek on the same host:** Plain `deepseek-v4.1-flash-fast` reports `37, 41, 42, 42, 43` across `OPEN, SHORT, MID, LONG, VARY` (matching OpenRouter `deepseek-v4-1-flash` identically), whereas both `deepseek-v4.1-flash-abliterated` and `deepseek-v4.1-flash-abliterated-fast` deterministically report `61, 65, 66, 66, 67` (`+24` tokens on every request despite `system_prompt: None`).
2. **Time-varying / multi-backend `prompt_tokens` regimes on GLM, Kimi, and MiniMax:** Identical user prompts produced discrete prompt-token shifts mid-run—`+21` tokens on `glm-5.3-flash-abliterated` (`OPEN_1..4`, `11:16–11:28Z`) and `glm-5.3-abliterated` (`14` calls across `rep 2..6`, `11:21–11:43Z`), `-10` tokens on `kimi-k3.1-pro` (`10` calls in `rep 1..3`, `10`, `15`, `20..24`), and a `62/63` split on `minimax-m3.1-flash` between native `209–215` and `+10..+23` (`219–232`), with `usage.prompt_tokens_details` present on `103/125` MiniMax calls and absent on `22/125`. Interleaving distributed those backend/wrapper shifts synchronously across endpoints rather than confounding sequential cells.
3. **Much shorter returned `reasoning_content` (`9×–95×`) observed on Unleashed's Kimi, MiniMax, and GLM endpoints relative to first-party corpus baselines:** Plain host controls `kimi-k3.1-pro` (`1,876` vs Moonshot `17,530` median reasoning chars) and `minimax-m3.1-flash` (`737` vs MiniMax `19,747` median reasoning chars) return much shorter reasoning text, matching the pattern on `glm-5.3-abliterated` (`613` vs Z.AI `38,533`) and `glm-5.3-flash-abliterated` (`173` vs Z.AI `16,793`), while DeepSeek stays near its OpenRouter baseline (`1,311–1,392` vs `1,626–1,753`). `/v1/models` advertises `reasoning_default: "low"` across all 7 models, though whether that setting causes the shorter returned reasoning text is not established from endpoint responses alone.
4. **Shared `max_tokens` ceiling across `reasoning_content + content` (`minimax-m3.1-flash` `VARY_24`):** On `VARY_24`, MiniMax spent `61,801` chars in `reasoning_content` constructing a 100-line × 10-word poem and hit `completion_tokens: 16000` (`finish_reason: "length"`) mid-line at `655` visible words; preserved un-rerolled as `outcome: "truncated_length"`.
5. **Spontaneous Simplified Chinese essays on English `OPEN` prompts only on abliterated DeepSeek:** `deepseek-v4.1-flash-abliterated` (`OPEN_15`, `OPEN_20`) and `deepseek-v4.1-flash-abliterated-fast` (`OPEN_23`) returned full Simplified Chinese essays (`502–901` completion tokens), vs `0/125` on plain `deepseek-v4.1-flash-fast` and `0/125` on the two OpenRouter DeepSeek baseline cells.
6. **Concurrency cap, zombie-slot `429`s, and synthetic metadata:** Unleashed enforces `4` concurrent requests (`HTTP 429` held ~10.5s with `retry-after: 2`). Across the 28-worker initial burst (`11:09–11:13Z`) there were `114` `429`s on `24` samples; across the 4-worker run (`11:13–13:37Z`), `7` `240s` `ReadTimeout`s (5 `glm-5.3-flash-abliterated`, 1 `glm-5.3-abliterated`, 1 `minimax-m3.1-flash`) left brief server-side zombie slots that triggered `25` `429`s across `18` samples before recovering (`0` HTTP `5xx`, `0` failed samples). `system_fingerprint` is `null` on all `875` traces; `unleashed.wrap_up_applied` is `false` (`wrap_up: []`) on all `875`; `/v1/models` static fields matched identically before and after the run (`created` regenerates to current wall time on every `GET`), and total 5-hour quota usage was `$2.9563 / $6.3333` (`47%`).
