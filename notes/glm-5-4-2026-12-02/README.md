# GLM-5.4: release evidence

- Release date 2026-12-02: Z.AI's own GLM-5.4 documentation page
  (https://docs.z.ai/guides/llm/glm-5.4, new that day; schema.org
  `dateModified` 2026-12-02T03:55:56Z, the only date the page carries), saved
  as `announcement.html` (retrieved 2026-12-03). Z.AI's "New Released" notes
  page had not yet listed GLM-5.4 when retrieved (latest entry GLM-5.3-Flash,
  2026-08-26). The date is the docs page's publication day, labelled as such.
- OpenRouter listing (created 2026-12-02T04:47Z) is not release evidence; it is
  consistent with the docs page.
- Open weights (`zai-org/GLM-5.4` per OpenRouter; HF page gated at retrieval).
  Z.AI describes it as its first flagship with native vision and its first
  Loop Transformer architecture.
- `endpoints.json` (2026-12-03): Z.AI fp8, 131072 max completion, $1.4/$4.4 per M;
  six third-party hosts also listed.
- 2026-12-02 06:45Z: the Z.AI route was down (two pinned smoke calls, HTTP 405);
  capture deferred rather than pinning a third-party host.
- 2026-12-03 ~06:50Z: two pinned smoke calls (order Z.AI, no fallbacks) HTTP 200.
  Pinned to Z.AI, the lab's own route; no fallbacks.
