#!/usr/bin/env python3
"""Post-publish check: did Zenodo archive this tag under the right version?

    python3 scripts/verify_zenodo_doi.py v1.2.75 [--wait 600]

Finds the Zenodo record in this concept whose archived ZIP is named for the
tag, then checks that the record's version equals the tag and its
publication date equals CITATION.cff's date-released at that tag. Prints the
version DOI on success. Exits 1 on a mismatch, 2 if no record exists yet
(after --wait seconds of polling): Zenodo has dropped releases before
(v1.2.53, v1.2.70) without any error visible on GitHub.

Read the DOI from this script's output before writing it anywhere.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "swombat/model-personality-corpus-v2"
CONCEPT_RECID = "20013518"


def git_show(tag: str, path: str) -> str:
    return subprocess.run(["git", "show", f"{tag}:{path}"], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout


def find_record(zip_name: str):
    # The anonymous API caps size at 25; the newest 25 versions are enough
    # for a release published minutes ago, and older ones are paged in.
    found = []
    for page in range(1, 5):
        url = (f"https://zenodo.org/api/records?q=conceptrecid:{CONCEPT_RECID}"
               f"&all_versions=true&sort=mostrecent&size=25&page={page}")
        with urllib.request.urlopen(url, timeout=60) as r:
            hits = json.load(r)["hits"]["hits"]
        found += [h for h in hits if any(f.get("key") == zip_name for f in h.get("files", []))]
        if found or len(hits) < 25:
            break
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tag")
    ap.add_argument("--wait", type=int, default=0, help="seconds to poll for the record")
    args = ap.parse_args()
    tag, want = args.tag, args.tag.lstrip("v")
    m = re.search(r"^date-released:\s*(\d{4}-\d{2}-\d{2})", git_show(tag, "CITATION.cff"), re.M)
    want_date = m.group(1) if m else None
    zip_name = f"{REPO}-{tag}.zip"

    deadline = time.time() + args.wait
    while True:
        recs = find_record(zip_name)
        if recs or time.time() >= deadline:
            break
        time.sleep(30)
    if not recs:
        print(f"no Zenodo record in concept {CONCEPT_RECID} holds {zip_name} yet")
        return 2

    bad = 0
    for rec in recs:
        md = rec["metadata"]
        doi = rec.get("doi") or md.get("doi")
        problems = []
        if md.get("version") != want:
            problems.append(f"version {md.get('version')!r}, want {want!r}")
        if want_date and md.get("publication_date") != want_date:
            problems.append(f"publication_date {md.get('publication_date')!r}, want {want_date!r}")
        if problems:
            bad += 1
            print(f"MISMATCH record {rec['id']} ({doi}) holds {zip_name}: " + "; ".join(problems))
        else:
            print(f"ok {tag}: record {rec['id']} doi {doi} version {want} date {want_date}")
    if len(recs) > 1:
        print(f"note: {len(recs)} records hold {zip_name}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
