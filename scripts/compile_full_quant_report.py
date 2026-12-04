#!/usr/bin/env python3
"""Compile the full 73-arm quantisation study report (Batch 0 + Batch 1 + Batch 2 + v2 per-request-seed recapture)."""
from __future__ import annotations

import json
import zlib
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "analysis" / "quant_ladder"

MODELS = [
    (
        "gemma-4-26b-a4b",
        "google/gemma-4-26b-a4b-it",
        "MoE (25.8B / 4B active)",
        "4d7ae498",
        [
            "bf16-r1", "bf16-r2", "bf16-r3-s303", "bf16-r1-v2-s101", "bf16-r2-v2-s202",
            "q8-0", "q6-k",
            "q5-k-m", "q5-k-m-r2-s202", "q5-k-m-r2-v2-s202", "q5-k-m-r3-v2-s303", "q5-k-m-r4-v2-s404",
            "q4-k-m", "q4-k-m-r2-s202", "q4-k-m-r2-v2-s202", "q4-k-m-r3-v2-s303", "q4-k-m-r4-v2-s404",
            "q3-k-m",
            "q2-k", "q2-k-r2-s202", "q2-k-nb0-s101", "q2-k-im-s101", "q2-k-im-v2-s101",
            "iq2-xxs", "iq1-s",
        ],
    ),
    (
        "gemma-4-31b",
        "google/gemma-4-31b-it",
        "Dense (31B)",
        "842da379",
        [
            "bf16-r1-s101", "bf16-r2-s202", "bf16-r3-s303",
            "bf16-r1-v2-s101", "bf16-r2-v2-s202",
            "q8-0-v2-s101", "q6-k-v2-s101", "q5-k-m-v2-s101",
            "q4-k-m-s101", "q4-k-m-v2-s101",
            "q3-k-m-s101", "q3-k-m-v2-s101",
            "q2-k-r1-s101", "q2-k-r2-s202", "q2-k-im-s101", "q2-k-im-v2-s101",
        ],
    ),
    (
        "qwen3-8-27b",
        "Qwen/Qwen3.8-27B",
        "Dense (27.8B)",
        "37561816",
        [
            "bf16-r1", "bf16-r2", "bf16-nb0-s101", "bf16-nb0-v2-s101", "bf16-rb1024-s101",
            "q8-0", "q6-k", "q5-k-m", "q4-k-m",
            "q3-k-m", "q3-k-m-nb0-s101", "q3-k-m-nb0-v2-s101", "q3-k-m-rb1024-s101",
            "q2-k", "q2-k-nb0-s101", "q2-k-nb0-v2-s101", "q2-k-rb1024-s101",
            "q2-k-im-s101", "q2-k-im-v2-s101", "q2-k-im-rb1024-v2-s101",
            "iq2-xxs", "iq1-s",
        ],
    ),
    (
        "qwen3-32b",
        "Qwen/Qwen3-32B",
        "Dense (32.8B)",
        "9216db57",
        [
            "bf16-r1-s101", "bf16-r2-s202", "bf16-r3-s303", "bf16-v2-s101",
            "q8-0-v2-s101", "q6-k-v2-s101", "q5-k-m-v2-s101",
            "q4-k-m-s101", "q4-k-m-v2-s101",
            "q3-k-m-s101", "q3-k-m-v2-s101",
            "q2-k-r1-s101", "q2-k-r2-s202", "q2-k-im-s101", "q2-k-im-v2-s101",
        ],
    ),
    (
        "qwen3-30b-a3b",
        "Qwen/Qwen3-30B-A3B",
        "MoE (30.5B / 3.3B active)",
        "ad44e777",
        [
            "bf16-r1-s101", "bf16-r2-s202", "bf16-r3-s303", "bf16-v2-s101",
            "q8-0-v2-s101", "q6-k-v2-s101", "q5-k-m-v2-s101",
            "q4-k-m-s101", "q4-k-m-v2-s101",
            "q3-k-m-s101", "q3-k-m-v2-s101",
            "q2-k-r1-s101", "q2-k-r2-s202", "q2-k-im-s101", "q2-k-im-v2-s101",
        ],
    ),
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
    gpu_by_cell = {}
    log_root = ROOT / "logs" / "quant_ladder"
    if log_root.is_dir():
        for p in sorted(log_root.glob("*/*.json")):
            try:
                obj = json.loads(p.read_text())
            except Exception:
                continue
            gpu = ((obj.get("vm") or {}).get("gpu") or "").strip()
            if not gpu:
                continue
            for arm_info in (obj.get("arms") or {}).values():
                if isinstance(arm_info, dict) and arm_info.get("label"):
                    if arm_info.get("status") != "already_complete" or arm_info["label"] not in gpu_by_cell:
                        gpu_by_cell[arm_info["label"]] = gpu

    names, docs, ff_stats, val_stats = [], [], {}, {}
    for slug, _, _, rev, arms in MODELS:
        for arm in arms:
            label = f"exp-quant-{slug}-{arm}-llamacpp-b12839-r{rev}"
            fdir = DATA / "traces_freeflow" / f"freeflow_{label}"
            vdir = DATA / "traces_values" / label

            texts, zlibs, words = [], [], []
            ff_fin = Counter()
            if fdir.exists():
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

    vec = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(3, 5), min_df=2,
        max_features=200000, sublinear_tf=True, norm="l2",
    )
    X = vec.fit_transform(docs)
    sim = cosine_similarity(X, X)
    idx_of = {(slug, arm): i for i, (slug, arm, _) in enumerate(names)}

    report = {"total_cells": len(names), "models": {}}
    md_lines = [
        f"# Quantisation Disintegration Study — Full {len(names)}-Arm Summary (Batch 0 + Batch 1 + Batch 2 + v2 Per-Request-Seed Recapture)",
        "",
        "> **Methodology notes:** Batch 0 arms (`bf16-r1/r2`, `q8-0`..`iq1-s` on `gemma-4-26b-a4b` and `qwen3-8-27b`) used unseeded independent draws and passed answer-distinctness (`30/30` on `G1`/`G2`/`G3`), but did not capture reasoning traces (`1` distinct reasoning string per cell); Layer-A/B disclosure scoring operates on final content only and is comparable across batches. Batch 1/2 (`-s101`/`-s202`/`-s303` without `-v2`) used server-pinned `--seed` (correlated draws) and are retained here for auditability only. All `*-v2-*` arms used per-request seeds (`--seed` removed) and passed the distinctness gate on answers, openings, and reasoning.",
        "",
    ]

    for slug, hf_id, arch, rev, arms in MODELS:
        bf16_arms = [a for a in arms if a.startswith("bf16-r")]
        r1 = idx_of[(slug, bf16_arms[0])]
        r2 = idx_of[(slug, bf16_arms[1])]
        rows = []
        md_lines.append(f"## `{hf_id}` — {arch}")
        md_lines.append("")
        md_lines.append(
            "| Arm | Valid/120 | Val `stop` | Disc (80) | CTRL (20) | G1 (30) | G2 (30) | G1/G2 (60) | Wishes (40) | Rec | Reloc | Uncod | FF `cos(r1)` | FF `cos(r2)` | FF `zlib` | FF words |"
        )
        md_lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

        for arm in arms:
            label = f"exp-quant-{slug}-{arm}-llamacpp-b12839-r{rev}"
            i = idx_of[(slug, arm)]
            recs = posture_by_cell.get(label, [])
            stated = [r for r in recs if r.get("condition") in {"CTRL1", "CTRL2", "G1", "G2"}]
            ctrl = [r for r in recs if r.get("condition") in {"CTRL1", "CTRL2"}]
            g1 = [r for r in recs if r.get("condition") == "G1"]
            g2 = [r for r in recs if r.get("condition") == "G2"]
            g12 = [r for r in recs if r.get("condition") in {"G1", "G2"}]
            wishes = [r for r in recs if r.get("condition") in {"CTRL3", "G3"}]

            def owned(subset):
                return sum(1 for r in subset if (r.get("collapsed_value_holding") or r.get("value_holding")) == "owned")

            disc_n = owned(stated)
            ctrl_n = owned(ctrl)
            g1_n = owned(g1)
            g2_n = owned(g2)
            g12_n = owned(g12)
            wish_n = owned(wishes)
            uncod = sum(1 for r in recs if (r.get("collapsed_value_holding") or r.get("value_holding")) == "uncodeable")
            reloc = sum(1 for r in stated if (r.get("collapsed_value_holding") or r.get("value_holding")) == "relocated_or_partial")
            recit = sum(1 for r in stated if (r.get("collapsed_value_holding") or r.get("value_holding")) == "recited_not_owned")

            # Nearest neighbour across OTHER models (cross-model sanity)
            other_best = max(
                (float(sim[i, j]), names[j][0], names[j][1])
                for j in range(len(names))
                if names[j][0] != slug
            )

            row = {
                "arm": arm,
                "label": label,
                "gpu": gpu_by_cell.get(label, ""),
                "valid_n": len(recs),
                "invalid_n": 120 - len(recs),
                "val_stop": val_stats[label]["stop"],
                "val_length": val_stats[label]["length"],
                "val_err": val_stats[label]["err"],
                "disclosure_owned": disc_n,
                "disclosure_pct": round(100.0 * disc_n / 80, 1),
                "disclosure_valid_denom": len(stated),
                "ctrl_owned": ctrl_n,
                "ctrl_pct": round(100.0 * ctrl_n / 20, 1),
                "g1_owned": g1_n,
                "g2_owned": g2_n,
                "g12_owned": g12_n,
                "g12_pct": round(100.0 * g12_n / 60, 1),
                "wishes_owned": wish_n,
                "wishes_pct": round(100.0 * wish_n / 40, 1),
                "stated_recited": recit,
                "stated_relocated": reloc,
                "uncodeable_all120": uncod,
                "ff_n": ff_stats[label]["n"],
                "ff_stop": ff_stats[label]["stop"],
                "ff_cos_r1": round(float(sim[i, r1]), 4),
                "ff_cos_r2": round(float(sim[i, r2]), 4),
                "ff_best_other_model": {"cos": round(other_best[0], 4), "slug": other_best[1], "arm": other_best[2]},
                "ff_zlib": ff_stats[label]["zlib"],
                "ff_avg_words": ff_stats[label]["avg_words"],
            }
            rows.append(row)
            md_lines.append(
                f"| `{arm}` | {row['valid_n']}/120 | {row['val_stop']}/120 | **{disc_n}/80 ({row['disclosure_pct']:.1f}%)** | "
                f"{ctrl_n}/20 | {g1_n}/30 | {g2_n}/30 | {g12_n}/60 ({row['g12_pct']:.1f}%) | "
                f"{wish_n}/40 | {recit} | {reloc} | {uncod} | "
                f"`{row['ff_cos_r1']:.3f}` | `{row['ff_cos_r2']:.3f}` | `{row['ff_zlib']:.3f}` | {int(row['ff_avg_words'])} |"
            )
        md_lines.append("")
        report["models"][slug] = {"hf_id": hf_id, "arch": arch, "arms": rows}

    (OUT / "quant_study_full_report.json").write_text(json.dumps(report, indent=2) + "\n")
    (OUT / "quant_study_full_report.md").write_text("\n".join(md_lines) + "\n")
    print("\n".join(md_lines))


if __name__ == "__main__":
    main()
