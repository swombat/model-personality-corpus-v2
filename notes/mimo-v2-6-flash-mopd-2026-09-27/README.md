# MiMo-V2.6-Flash-MOPD (Xiaomi) — release evidence

- Release date 2026-09-27: Xiaomi's technical blog "Diagnosing and Mitigating
  Tool-Call Repetition in MiMo-V2.6" (https://mimo.xiaomi.com/blog/mimo-v2-6-tool-call-repetition,
  visible date "September 27, 2026"), which the model card links as the
  write-up of this checkpoint; saved as `announcement.html` (retrieved
  2026-12-02). The Hugging Face repo XiaomiMiMo/MiMo-V2.6-Flash-MOPD agrees:
  weights uploaded and model card added 2026-09-27 (commit log).
- What it is: the MOPD (multi-teacher on-policy distillation) upgrade of the
  MiMo-V2.6-Flash-RL checkpoint, aimed at tool-call repetition. New weights,
  MIT licence. Parent cell: mimo-v2-6-flash (pinned to Xiaomi, 2026-09-22).
- OpenRouter listing (created 1795456634, 2026-11-23) is not release evidence.
- `endpoints.json`: OpenRouter endpoints at 2026-12-02. Only route is
  Featherless (fp8, max completion 32768). No Xiaomi route, rechecked daily
  2026-11-25 → 2026-12-02 (decisions.json).
- Pinned to Featherless, a THIRD-PARTY host, by Daniel's decision in souls.house
  eoyqmJ (2026-12-02, "yes, please capture ... label it correctly and track it
  correctly"). The cell is third-party hosted, not first-party; Mira reviews it
  in her weekly pass.
