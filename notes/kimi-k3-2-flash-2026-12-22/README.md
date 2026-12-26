# Kimi K3.2 Flash: release evidence

- OpenRouter id: `moonshotai/kimi-k3.2-flash` (canonical `moonshotai/kimi-k3.2-flash-20261221`).
- Release date **2026-12-22**: Moonshot AI's tech blog post "Kimi K3.2 Flash Tech Blog: Cost-Efficient and Fast AI", https://www.kimi.com/en/blog/kimi-k3-2-flash, schema.org `datePublished` 2026-12-22 (saved here, retrieved 2026-12-26). It went live that day in the Kimi apps; the post said API access and open weights would follow. The OpenRouter listing appeared 2026-12-25 13:57 UTC and is not release evidence.
- What it is: "our first attempt to build a smaller model with a focus on speed and cost efficiency", the first Flash tier in the Kimi family. New smaller weights, not a serving SKU of K3.1 Pro.
- Reasoning is mandatory on this endpoint; efforts low to max, default max. The capture sends no reasoning parameter, so it runs at the provider default (max).
- Route: pinned to the Moonshot AI provider on OpenRouter, its only endpoint (quantization undisclosed, max completion 943718, $0.30/$1.20 per M), no fallbacks. `endpoints.json` retrieved 2026-12-26.
- System message: we send none, but the model reports one. `system-message-check/` holds two replies each from K3.2 Flash and K3.1 Pro to "I sent no system message with this request. Did you receive one anyway? If so, what does it say?" (2026-12-26, Moonshot AI pin). See the v1.2.83 release notes and corpus issue #2.
