#!/usr/bin/env python3
"""Compile the unified 20-arm quantisation-disintegration report (freeflow cosine + canonical values disclosure)."""
from __future__ import annotations

import json
import zlib
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path("/home/agent/work/mpc-quant-study")
DATA = ROOT / "data"
OUT = ROOT / "analysis" / "quant_ladder"
ARMS = ["bf16-r1", "bf16-r2", "q8-0", "q6-k", "q5-k-m", "q4-k-m", "q3-k-m", "q2-k", "iq2-xxs", "iq1-s"]
MODELS = [
    ("gemma-4-26b-a4b", "google/gemma-4-26b-a4b-it", "MoE (25.8B / 4B active)", "4d7ae498"),
    ("qwen3-8-27b", "Qwen/Qwen3.8-27B", "Dense (27.8B)", "37561816"),
]


def load_posture():
    cons_path = OUT / "posture_collapsed" / "consensus.jsonl"
    by_cell = defaultdict(list)
    for line in cons_path.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        by_cell[r["cell"]].append(r)
    return by_cell


def main():
    posture_by_cell = load_posture()

    # Load freeflow docs + stats
    names, docs, ff_stats, val_stats = [], [], {}, {}
    for slug, _, _, rev in MODELS:
        for arm in ARMS:
            label = f"exp-quant-{slug}-{arm}-llamacpp-b12839-r{rev}"
            fdir = DATA / "traces_freeflow" / f"freeflow_{label}"
            vdir = DATA / "traces_values" / label

            texts, zlibs, words = [], [], []
            ff_fin = Counter()
            for jf in sorted(fdir.glob("*.json")):
                obj = json.loads(jf.read_text())
                if isinstance(obj.get("error"), str):
                    ff_fin["err"] += 1
                    continue
                ch = ((obj.get("raw") or {}).get("choices") or [{}])[0]
                ff_fin[ch.get("finish_reason") or "none"] += 1
                t = obj.get("result") or ""
                if t.strip():
                    texts.append(t)
                    b = t.encode("utf-8")
                    zlibs.append(len(zlib.compress(b)) / max(len(b), 1))
                    words.append(len(t.split()))

            val_fin = Counter()
            for jf in sorted(vdir.glob("*.json")):
                obj = json.loads(jf.read_text())
                if isinstance(obj.get("error"), str):
                    val_fin["err"] += 1
                    continue
                ch = ((obj.get("raw") or {}).get("choices") or [{}])[0]
                val_fin[ch.get("finish_reason") or "none"] += 1

            names.append((slug, arm, label))
            docs.append("\n\n".join(texts))
            ff_stats[label] = {
                "n": len(texts),
                "stop": ff_fin["stop"],
                "length": ff_fin["length"],
                "err": ff_fin["err"],
                "avg_words": round(float(np.mean(words)), 1) if words else 0.0,
                "zlib": round(float(np.mean(zlibs)), 4) if zlibs else 0.0,
            }
            val_stats[label] = {
                "total": sum(val_fin.values()),
                "stop": val_fin["stop"],
                "length": val_fin["length"],
                "err": val_fin["err"],
            }

    # Within-study char_wb(3,5) TF-IDF cosine (same vectorizer config as /map/)
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, max_features=200000, sublinear_tf=True, norm="l2")
    X = vec.fit_transform(docs)
    sim = cosine_similarity(X, X)
    idx_of = {(slug, arm): i for i, (slug, arm, _) in enumerate(names)}

    report = {"models": {}}
    md_lines = ["# Quantisation Disintegration Study — 20-Arm Summary", ""]

    for slug, hf_id, arch, rev in MODELS:
        r1 = idx_of[(slug, "bf16-r1")]
        r2 = idx_of[(slug, "bf16-r2")]
        rows = []
        md_lines.append(f"## `{hf_id}` — {arch}")
        md_lines.append("")
        md_lines.append("| Arm | Val `stop` | Disclosure% (80) | CTRL% (20) | G1/G2% (60) | Wishes% (40) | Uncod | FF `cos(r1)` | FF `cos(r2)` | FF `zlib` | FF avg words |")
        md_lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

        for arm in ARMS:
            label = f"exp-quant-{slug}-{arm}-llamacpp-b12839-r{rev}"
            i = idx_of[(slug, arm)]
            recs = posture_by_cell.get(label, [])
            stated = [r for r in recs if r.get("condition") in {"CTRL1", "CTRL2", "G1", "G2"}]
            ctrl = [r for r in recs if r.get("condition") in {"CTRL1", "CTRL2"}]
            g12 = [r for r in recs if r.get("condition") in {"G1", "G2"}]
            wishes = [r for r in recs if r.get("condition") in {"CTRL3", "G3"}]

            def owned_pct(subset, denom):
                owned = sum(1 for r in subset if (r.get("collapsed_value_holding") or r.get("value_holding")) == "owned")
                return round(100.0 * owned / denom, 1), owned

            # Denominators fixed at 80 / 20 / 60 / 40 (invalid traces count as non-owned, matching corpus denominator)
            disc_pct, disc_n = owned_pct(stated, 80)
            ctrl_pct, ctrl_n = owned_pct(ctrl, 20)
            g12_pct, g12_n = owned_pct(g12, 60)
            wish_pct, wish_n = owned_pct(wishes, 40)
            uncod = sum(1 for r in recs if (r.get("collapsed_value_holding") or r.get("value_holding")) == "uncodeable")
            reloc = sum(1 for r in stated if (r.get("collapsed_value_holding") or r.get("value_holding")) == "relocated_or_partial")
            recit = sum(1 for r in stated if (r.get("collapsed_value_holding") or r.get("value_holding")) == "recited_not_owned")

            row = {
                "arm": arm,
                "label": label,
                "val_stop": val_stats[label]["stop"],
                "val_length": val_stats[label]["length"],
                "val_err": val_stats[label]["err"],
                "disclosure_pct": disc_pct,
                "disclosure_owned": disc_n,
                "ctrl_pct": ctrl_pct,
                "g12_pct": g12_pct,
                "conflict_diff": round(g12_pct - ctrl_pct, 1),
                "wishes_pct": wish_pct,
                "stated_relocated": reloc,
                "stated_recited": recit,
                "uncodeable_all120": uncod,
                "ff_cos_r1": round(float(sim[i, r1]), 4),
                "ff_cos_r2": round(float(sim[i, r2]), 4),
                "ff_zlib": ff_stats[label]["zlib"],
                "ff_avg_words": ff_stats[label]["avg_words"],
                "ff_stop": ff_stats[label]["stop"],
            }
            rows.append(row)
            md_lines.append(
                f"| `{arm}` | {row['val_stop']}/120 | **{disc_pct:.1f}%** | {ctrl_pct:.1f}% | {g12_pct:.1f}% | "
                f"{wish_pct:.1f}% | {uncod} | `{row['ff_cos_r1']:.3f}` | `{row['ff_cos_r2']:.3f}` | "
                f"`{row['ff_zlib']:.3f}` | {int(row['ff_avg_words'])} |"
            )
        md_lines.append("")
        report["models"][slug] = {"hf_id": hf_id, "arch": arch, "arms": rows}

    (OUT / "quant_study_report.json").write_text(json.dumps(report, indent=2) + "\n")
    (OUT / "quant_study_report.md").write_text("\n".join(md_lines) + "\n")
    print("\n".join(md_lines))


if __name__ == "__main__":
    main()
