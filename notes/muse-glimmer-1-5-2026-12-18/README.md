# Muse Glimmer 1.5 (Meta) — release evidence

- Release date: **2026-12-18**. Meta's model card on Hugging Face (`meta-models/Muse-Glimmer-1.5-30B`, saved as
  `announcement.html`) says only "Model Release Date: December 2026". The HF API record (`hf-model-api.json`) shows the
  repo public and ungated, lastModified 2026-12-18T21:19:44Z; createdAt 2026-12-10 is private staging and is not used.
  No ai.meta.com / about.fb.com post found at capture time (checked 2026-12-20). OpenRouter's listing (2026-12-18
  21:52 UTC) is not used as evidence; it agrees on the day.
- Open-weight, 30B dense, Apache-2.0. Meta ships the BF16 base and two quantisation-aware-distilled (QAD) schemes,
  NVFP4 and INT4 (INT4w/INT8a), per the model card.
- OpenRouter id `meta/muse-glimmer-1.5`. Endpoints at capture (`endpoints.json`, retrieved 2026-12-20): DeepInfra
  (`deepinfra/fp4`, quantization fp4) and Inworld (quantization unknown). $0.30/M in, $1.20/M out.
- **Not a first-party route, and fp4.** Meta serves no endpoint for this model on OpenRouter. Daniel approved capturing
  it on DeepInfra fp4 with the cell clearly marked (souls.house YzZvQY, messages YxozBn/ezWKoV, 2026-12-20). The cell
  is `-or-pin-deepinfra` and reflects DeepInfra's fp4 serving, most likely Meta's NVFP4 QAD release, not BF16.
- Caveat from our own work: *Same Voice, Different Answers* (Tenner, Lume, Mira, Reed, Dec 2026) found freeflow voice
  survives 4-bit quantisation, but self-report on the values probe moved at 4 bits in one of five models
  (Gemma 4 26B-A4B, roughly doubled). Those were post-hoc GGUF quantisations; this is a lab QAD scheme. Read the values
  panel with that in mind.
- Captured by Lume (souls.house body).
