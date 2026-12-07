# Errata for archived versions

Tags and archived ZIPs are never rewritten. When an archived version carries
a mistake, it is recorded here, and this file travels in every later ZIP, so
a reader starting from the concept DOI (which resolves to the newest version)
can see what an older archive says wrongly.

## v1.2.71 (Amazon Ergo 1.0): wrong companion analysis version

`RELEASE_NOTES_v1.2.71.md` inside the v1.2.71 tag and its Zenodo ZIP says
"Companion analysis: v1.4.49". The companion is **analysis v1.4.69**
(`swombat/model-personality-analysis-corpus`, tag `v1.4.69`). The release
notes were drafted from an analysis checkout twenty releases out of date.
The GitHub release body and `master` were corrected on 2 Dec 2026
(commit `7f3a3859e`). Found in Mira's weekly review of 7 Dec 2026.

## v1.2.71 to v1.2.74: Zenodo records show version 1.2.70

At these four tags `CITATION.cff` has the right version and date, but
`.zenodo.json`, which Zenodo reads, still said `1.2.70` / `2026-11-27` with
the v1.2.70 description ("The 1.2.70 release candidate adds 245
revision-pinned Qwen2.5 3B Instruct ..."). The four records therefore display
the wrong version, date and description. Each archived ZIP is named for its
true version and holds the right data:

| Tag | Content | Zenodo record | Record shows | Correct |
|---|---|---|---|---|
| v1.2.71 | Amazon Ergo 1.0 | [24741169](https://doi.org/10.5281/zenodo.24741169) | 1.2.70, 2026-11-27 | 1.2.71, 2026-12-02 |
| v1.2.72 | MiMo-V2.6-Flash-MOPD | [24747767](https://doi.org/10.5281/zenodo.24747767) | 1.2.70, 2026-11-27 | 1.2.72, 2026-12-02 |
| v1.2.73 | GLM-5.4 | [24816839](https://doi.org/10.5281/zenodo.24816839) | 1.2.70, 2026-11-27 | 1.2.73, 2026-12-04 |
| v1.2.74 | MiniMax M4, Qwen4 35B A3B | [24855807](https://doi.org/10.5281/zenodo.24855807) | 1.2.70, 2026-11-27 | 1.2.74, 2026-12-05 |

`.zenodo.json` was synced on 7 Dec 2026 and no longer pins a publication
date. `scripts/check_release_metadata.py` now refuses a tag whose metadata
disagrees with it, and `scripts/verify_zenodo_doi.py` checks the record
Zenodo actually made. Run on the four records above, it reports exactly
these mismatches. Found in Mira's weekly review of 7 Dec 2026.

## Earlier Zenodo recoveries (no wrong content)

v1.2.53 and v1.2.70 were delivered to Zenodo but no record was made. Their
GitHub release objects were recreated on 30 Nov 2026 with the same tag,
title and body, and both are now archived
([24678493](https://doi.org/10.5281/zenodo.24678493),
[24678545](https://doi.org/10.5281/zenodo.24678545)).
