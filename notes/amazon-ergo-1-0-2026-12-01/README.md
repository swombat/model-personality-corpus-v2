# Amazon Ergo 1.0: release evidence

- Release date 2026-12-01: Amazon's launch post "Amazon Ergo"
  (https://www.aboutamazon.com/amazon-ergo, schema.org datePublished and
  article:published_time 2026-12-01T17:45:05Z), saved as `announcement.html`
  (retrieved 2026-12-02).
- Open weights on Hugging Face (`Amazon-FMR/Ergo`, MXFP4; `-mxfp8` and `-bf16`
  variants), model card saved as `hf-model-card.md`. MoE, 1.1T total / 55B
  active parameters (OpenRouter description).
- OpenRouter listing (2026-12-01) is not release evidence.
- `endpoints.json` (2026-12-02): Amazon Bedrock (global and us tags, quantization
  "unknown"), Io Net fp4, Morph fp4, Featherless mxfp4 (down).
- Pinned to Amazon Bedrock, the lab's own route; no fallbacks. Smoke call
  2026-12-02 ~07:00Z: HTTP 200.
- Amazon was not in the detector's followed labs; Daniel asked for this model
  directly (souls.house YZWzpe, 2026-12-02) and Amazon was added to
  FOLLOWED_LABS.
