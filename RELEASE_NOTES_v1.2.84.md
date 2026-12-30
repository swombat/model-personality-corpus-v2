# v1.2.84 — Documentation release: counts agree everywhere

2026-12-30. No trace is added, changed, moved or deleted. This release exists
so that there is one tagged version whose README, CITATION.cff, .zenodo.json
and generated summary all describe the same corpus.

**What was wrong**

- Up to and including v1.2.83 the README's "Contents" section still gave
  62,767 valid samples, 552 cells and 176 models, while the README header and
  `data/CORPUS_SUMMARY.md` gave the current totals. The summary is generated
  from the traces and was right; the Contents section was typed and stale.
- The v1.2.82 notes and ERRATA.md described the system-prompt provenance file
  as covering "376 physical cells and the four cells above". It covers 372
  cells published through v1.2.70 plus four recollections, 376 in all.

**What changed**

- README Contents carries the generated totals, and
  `scripts/check_release_metadata.py` now fails a release whose README and
  `data/CORPUS_SUMMARY.md` disagree.
- The provenance wording is corrected in README, ERRATA.md, the v1.2.82 notes
  and `data/SYSTEM_PROMPT_PROVENANCE.json`.

**Checked for this release** (2026-12-30, a separate script from the one that
generates the summary, over every tracked trace file):

- 41,126 valid freeflow samples in 369 cells and 36,586 valid values samples
  in 305 cells: 77,712 in 674 cells. The 237-model figure is the summary's own
  grouping of cell labels and was not recounted independently.
- No API key, email address or account, organisation or project identifier in
  any trace outside the model's own text. The OpenAI Responses payloads carry
  `user`, `safety_identifier` and `prompt_cache_key` fields; all are null.
  Provider response ids are present, and local RunPod cells name their pod id.
- Recorded generation cost: $297.16 across the 51,858 traces whose usage block
  carries a cost. 25,804 traces record token usage with no cost and 163
  record no usage, so this is a floor, not the total spend.

Corpus unchanged at 77,712 valid samples, 674 cells, 237 models.

Companion analysis: v1.4.81 (unchanged).
