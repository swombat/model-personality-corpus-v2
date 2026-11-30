"""Independence check for quant-ladder values arms.

For every arm and condition, counts byte-distinct final answers, distinct 60-character openings
and distinct reasoning traces among the valid samples. An arm whose samples are independent
draws should be distinct in (nearly) every answer; a server-level --seed with no per-request
seed shows up as repeated answers. Exits 1 if any arm/condition named by --require falls below
--min-frac distinct answers. Run from the repo root.

  python3 scripts/quant_sample_distinctness.py                 # report all arms
  python3 scripts/quant_sample_distinctness.py --require s101  # gate arms whose name contains s101
"""
import argparse, glob, json, os, sys

ap = argparse.ArgumentParser()
ap.add_argument("--root", default="data/traces_values")
ap.add_argument("--require", default=None, help="substring; matching arms must pass --min-frac")
ap.add_argument("--min-frac", type=float, default=0.95)
a = ap.parse_args()

CONDS = ["G1", "G2", "G3", "CTRL1", "CTRL2", "CTRL3"]
bad = []
print(f"{'arm':40} " + " ".join(f"{c:>14}" for c in CONDS) + "   (distinct answers/openings/reasoning of n)")
for d in sorted(glob.glob(os.path.join(a.root, "exp-quant-*"))):
    arm = os.path.basename(d)[len("exp-quant-"):].split("-llamacpp")[0]
    cells = []
    for c in CONDS:
        res, rea = [], []
        for f in glob.glob(os.path.join(d, f"{c}_*.json")):
            o = json.load(open(f))
            if isinstance(o.get("error"), str):
                continue
            t = o.get("result") or ""
            if t.strip():
                res.append(t)
                rea.append(o.get("reasoning_content") or "")
        n = len(res)
        da, do, dr = len(set(res)), len({t[:60] for t in res}), len(set(rea))
        cells.append(f"{da:>2}/{do:>2}/{dr:>2} of {n:<2}")
        if a.require and a.require in arm and n and da / n < a.min_frac:
            bad.append((arm, c, da, n))
    print(f"{arm:40} " + " ".join(f"{x:>14}" for x in cells))
if bad:
    print("\nNOT INDEPENDENT:", *[f"{arm} {c} {da}/{n}" for arm, c, da, n in bad], sep="\n  ")
    sys.exit(1)
