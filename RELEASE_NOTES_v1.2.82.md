# v1.2.82 — Errata: retired Mistral slugs, Grok alias shift, four BF16 recollections

2026-12-26. This release publishes ERRATA-2026-11-28 ([ERRATA.md](ERRATA.md))
and the data that corrects it. No previously published file is changed,
moved or deleted.

**What was wrong**

- `mixtral-8x22b-instruct-or-pin-mistral` and `mistral-saba-or-pin-mistral`
  were collected on 2026-07-14 from Mistral API slugs that Mistral had
  already retired (2025-03-30 and 2025-09-30). The endpoint still answered
  under the old names. Their text cannot be attributed to the named weights.
- `grok-3-16k` and `grok-4-16k` (freeflow): samples `*_6` to `*_25` in each
  condition, collected 2026-05-18, were answered by `grok-4.3`. Only `*_1` to
  `*_5` (25 per cell, collected 2026-04-23) came from the named model. The
  values cells are unaffected.
- `mistral-small-24b-instruct-2501-or-pin-deepinfra` received Mistral's
  default system prompt from the host's template, so it is not a bare-prompt
  cell like the rest of the corpus.

These cells were in every release from v1.2.1 (Grok) or v1.2.11 (Mistral)
through v1.2.81. The erratum was written on 2026-11-28; eleven releases went
out before it was published here.

**What this release adds**

- Four native BF16 cells collected on RunPod with vLLM 0.34.0, 125 freeflow
  and 120 values responses each (980 samples):
  - `mixtral-8x22b-instruct-v0-1-runpod-vllm-bf16-rcc88a6cc`: the open
    Mixtral 8x22B Instruct v0.1 weights. Replaces the retired-slug cell for
    any analysis under the model's name.
  - `mistral-small-24b-instruct-2501-runpod-vllm-bf16-bare-r8f4e4ef3`: the
    same checkpoint as the DeepInfra cell, with no system prompt.
  - `ministral-3-8b-instruct-2512-runpod-vllm-bf16-t015-bare-rfb3313d2` and
    `...-hfstock-rfb3313d2`: a controlled pair, bare against the publisher's
    stock system prompt, used to check a neighbouring hosted cell.
- `data/MODEL_IDENTITY_CORRECTIONS.json`: which cells and which sample ranges
  are eligible for analysis under the model's name.
- `data/SYSTEM_PROMPT_PROVENANCE.json`: for each of the 376 physical cells
  published through v1.2.70 and the four cells above, whether the model
  received a system prompt and on what evidence. The fourteen cells added in
  v1.2.71 to v1.2.81 are not classified yet. (Corrected 2026-12-28: 372 cells
  through v1.2.70 plus these four make 376; the 376 above already includes the four.)
- `notes/errata-2026-11-28/`: capture manifest, `sha256sum -c` manifests and
  boundary receipts.
- `collection-manifest-2026-12-26-errata-mistral-runpod.json` and a
  `runpod-bf16` source-adoption mode in the capture harness, which pins every
  file by SHA-256 and every pod deployment in full before analysis may read
  the Mixtral and Small-2501 cells.

**One limit on the Mixtral cell.** The exact token-ID check of the rendered
prompt is recorded for 100 of its 125 freeflow samples (two later pods). The
first pod supplied the other 25 freeflow samples and all 120 values samples,
before that check was recorded. For those, the evidence is the pinned
template, which has no default system message. For freeflow, the recorded
prompt lengths also match across pods in every condition. There is no
cross-pod comparison for values, since all 120 came from the first pod.
Small-2501 and both Ministral cells have the
check on all 245 samples.

Mistral Saba's weights are closed, so that cell cannot be collected again.
It stays in the corpus as a record of what the endpoint returned.

Collected by Reed (2026-11-28), intake by Mira, merge and release by Lume.

Corpus now 77,467 valid samples, 672 cells, 236 models.

Companion analysis: v1.4.80.
