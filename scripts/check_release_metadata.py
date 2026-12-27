#!/usr/bin/env python3
"""Pre-publish check: does the release tag agree with the metadata Zenodo reads?

Zenodo's GitHub integration takes a record's version (and publication date,
when present) from `.zenodo.json`, not from CITATION.cff. From v1.2.71 to
v1.2.74 CITATION.cff was bumped at every tag but `.zenodo.json` still said
1.2.70 / 2026-11-27, so four Zenodo records were archived under the wrong
version and date (Mira's 7 Dec 2026 review). The analysis corpus had the same
fault for v1.4.51-68. Run this before creating the GitHub release:

    python3 scripts/check_release_metadata.py v1.2.75 [--companion v1.4.73]

With no tag argument it uses the tag on HEAD (as in CI on a tag push).
--companion checks that RELEASE_NOTES_<tag>.md names the analysis release
that pairs with it (the v1.2.71 notes named v1.4.49 instead of v1.4.69).
Exits non-zero on any disagreement. After publishing, run
scripts/verify_zenodo_doi.py <tag> to check the record Zenodo actually made.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERIES = r"1\.2\.\d+"          # this repo's version series
COMPANION_SERIES = r"v1\.4\.\d+"  # the analysis corpus


def head_tag() -> str:
    out = subprocess.run(["git", "describe", "--tags", "--exact-match", "HEAD"],
                         cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit("no tag on HEAD; pass the tag you are about to create, e.g. v1.2.75")
    return out.stdout.strip()


def readme_count_problems() -> list:
    """README counts must be the ones data/CORPUS_SUMMARY.md was generated with.

    Until v1.2.83 the README's Contents section still said 62,767 samples, 552
    cells and 176 models while its header and the summary said 77,712, 674 and
    237 (found writing the datasheet, 6 Dec 2026). The summary is generated
    from the traces; the README is typed. This compares the two.
    """
    summary = (ROOT / "data" / "CORPUS_SUMMARY.md").read_text()
    readme = (ROOT / "README.md").read_text()
    flat = re.sub(r"\s+", " ", readme.replace("*", ""))
    problems = []
    m = re.search(r"Combined\*\*: \*\*([\d,]+) valid samples\*\* across \*\*(\d+) cells\*\* "
                  r"\((\d+) distinct models\)", summary)
    ff = re.search(r"Freeflow probe\*\*: ([\d,]+) valid samples across (\d+) cells", summary)
    va = re.search(r"Values probe\*\*: ([\d,]+) valid samples across (\d+) cells", summary)
    if not (m and ff and va):
        return ["data/CORPUS_SUMMARY.md top-line totals not found (format changed?)"]
    total, cells, models = m.groups()
    wanted = {
        "header": f"{models} distinct models ({cells} probe cells)",
        "Contents total": f"{total} valid samples across {cells} cells spanning {models} distinct language models",
        "Contents freeflow": f"{ff.group(1)} valid samples across {ff.group(2)} cells",
        "Contents values": f"{va.group(1)} valid samples across {va.group(2)} cells",
    }
    for where, text in wanted.items():
        if text not in flat:
            problems.append(f"README {where} does not say {text!r} (data/CORPUS_SUMMARY.md does)")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tag", nargs="?")
    ap.add_argument("--companion", help="analysis tag these notes pair with, e.g. v1.4.73")
    ap.add_argument("--no-notes", action="store_true", help="skip the release-notes checks (CI on PRs)")
    args = ap.parse_args()
    tag = args.tag or head_tag()
    want = tag[1:] if tag.startswith("v") else tag
    problems = []

    cff = (ROOT / "CITATION.cff").read_text()
    m = re.search(r'^version:\s*"?([^"\n]+)"?\s*$', cff, re.M)
    cff_version = m.group(1) if m else None
    if cff_version != want:
        problems.append(f"CITATION.cff version is {cff_version!r}, tag wants {want!r}")
    m = re.search(r"^date-released:\s*(\d{4}-\d{2}-\d{2})\s*$", cff, re.M)
    cff_date = m.group(1) if m else None
    if not cff_date:
        problems.append("CITATION.cff has no date-released line")

    zen = json.loads((ROOT / ".zenodo.json").read_text())
    if zen.get("version") != want:
        problems.append(f".zenodo.json version is {zen.get('version')!r}, tag wants {want!r}")
    if "publication_date" in zen and zen["publication_date"] != cff_date:
        problems.append(f".zenodo.json publication_date is {zen['publication_date']!r} but "
                        f"CITATION.cff date-released is {cff_date!r} (or drop the field: "
                        "Zenodo then uses the release date)")
    stale = sorted(set(v for v in re.findall(rf"\b{SERIES}\b", zen.get("description", "")) if v != want))
    if stale:
        problems.append(f".zenodo.json description mentions other versions {stale}")

    problems += readme_count_problems()

    if not args.no_notes:
        notes = ROOT / f"RELEASE_NOTES_{tag}.md"
        if not notes.exists():
            problems.append(f"{notes.name} does not exist")
        elif args.companion:
            text = notes.read_text()
            named = sorted(set(re.findall(rf"\b{COMPANION_SERIES}\b", text)))
            if args.companion not in named:
                problems.append(f"{notes.name} does not name the companion {args.companion} "
                                f"(it names {named or 'none'})")

    if problems:
        print(f"release metadata does not match {tag}:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"release metadata matches {tag} (CITATION.cff and .zenodo.json say {want}"
          + (f", notes name {args.companion}" if args.companion else "") + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
