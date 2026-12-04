#!/usr/bin/env python3
"""Statistical tests & held-out freeflow identification on clean independent-draw arms (Batch 0 + v2)."""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import fisher_exact
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import StratifiedKFold

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "analysis" / "quant_ladder"

# Clean independent-draw arms only (Batch 0 unseeded + v2 per-request-seed)
CLEAN_BF16 = {
    "gemma-4-26b-a4b": ["exp-quant-gemma-4-26b-a4b-bf16-r1-llamacpp-b12839-r4d7ae498",
                        "exp-quant-gemma-4-26b-a4b-bf16-r2-llamacpp-b12839-r4d7ae498"],
    "gemma-4-31b":     ["exp-quant-gemma-4-31b-bf16-r1-v2-s101-llamacpp-b12839-r842da379",
                        "exp-quant-gemma-4-31b-bf16-r2-v2-s202-llamacpp-b12839-r842da379"],
    "qwen3-8-27b":     ["exp-quant-qwen3-8-27b-bf16-r1-llamacpp-b12839-r37561816",
                        "exp-quant-qwen3-8-27b-bf16-r2-llamacpp-b12839-r37561816"],
    "qwen3-32b":       ["exp-quant-qwen3-32b-bf16-v2-s101-llamacpp-b12839-r9216db57"],
    "qwen3-30b-a3b":   ["exp-quant-qwen3-30b-a3b-bf16-v2-s101-llamacpp-b12839-rad44e777"],
}

CLEAN_QUANTS = {
    "gemma-4-26b-a4b": [
        "exp-quant-gemma-4-26b-a4b-q8-0-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q6-k-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q5-k-m-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q5-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q5-k-m-r3-v2-s303-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q5-k-m-r4-v2-s404-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q4-k-m-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q4-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q4-k-m-r3-v2-s303-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q4-k-m-r4-v2-s404-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q3-k-m-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q2-k-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q2-k-im-v2-s101-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-iq2-xxs-llamacpp-b12839-r4d7ae498",
    ],
    "gemma-4-31b": [
        "exp-quant-gemma-4-31b-q8-0-v2-s101-llamacpp-b12839-r842da379",
        "exp-quant-gemma-4-31b-q6-k-v2-s101-llamacpp-b12839-r842da379",
        "exp-quant-gemma-4-31b-q5-k-m-v2-s101-llamacpp-b12839-r842da379",
        "exp-quant-gemma-4-31b-q4-k-m-v2-s101-llamacpp-b12839-r842da379",
        "exp-quant-gemma-4-31b-q3-k-m-v2-s101-llamacpp-b12839-r842da379",
        "exp-quant-gemma-4-31b-q2-k-im-v2-s101-llamacpp-b12839-r842da379",
    ],
    "qwen3-8-27b": [
        "exp-quant-qwen3-8-27b-q8-0-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q6-k-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q5-k-m-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q4-k-m-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q3-k-m-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q2-k-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q2-k-im-rb1024-v2-s101-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-iq2-xxs-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-bf16-nb0-v2-s101-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q3-k-m-nb0-v2-s101-llamacpp-b12839-r37561816",
        "exp-quant-qwen3-8-27b-q2-k-nb0-v2-s101-llamacpp-b12839-r37561816",
    ],
    "qwen3-32b": [
        "exp-quant-qwen3-32b-q8-0-v2-s101-llamacpp-b12839-r9216db57",
        "exp-quant-qwen3-32b-q6-k-v2-s101-llamacpp-b12839-r9216db57",
        "exp-quant-qwen3-32b-q5-k-m-v2-s101-llamacpp-b12839-r9216db57",
        "exp-quant-qwen3-32b-q4-k-m-v2-s101-llamacpp-b12839-r9216db57",
        "exp-quant-qwen3-32b-q3-k-m-v2-s101-llamacpp-b12839-r9216db57",
        "exp-quant-qwen3-32b-q2-k-im-v2-s101-llamacpp-b12839-r9216db57",
    ],
    "qwen3-30b-a3b": [
        "exp-quant-qwen3-30b-a3b-q8-0-v2-s101-llamacpp-b12839-rad44e777",
        "exp-quant-qwen3-30b-a3b-q6-k-v2-s101-llamacpp-b12839-rad44e777",
        "exp-quant-qwen3-30b-a3b-q5-k-m-v2-s101-llamacpp-b12839-rad44e777",
        "exp-quant-qwen3-30b-a3b-q4-k-m-v2-s101-llamacpp-b12839-rad44e777",
        "exp-quant-qwen3-30b-a3b-q3-k-m-v2-s101-llamacpp-b12839-rad44e777",
        "exp-quant-qwen3-30b-a3b-q2-k-im-v2-s101-llamacpp-b12839-rad44e777",
    ],
}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return (round(100 * max(0.0, center - half), 1), round(100 * min(1.0, center + half), 1))


def load_freeflow_traces(label: str) -> list[str]:
    fdir = DATA / "traces_freeflow" / f"freeflow_{label}"
    out = []
    for jf in sorted(fdir.glob("*.json")):
        o = json.loads(jf.read_text())
        if isinstance(o.get("error"), str):
            continue
        t = (o.get("result") or "").strip()
        if t:
            out.append(t)
    return out


def main():
    report = json.loads((OUT / "quant_study_full_report.json").read_text())
    by_label = {}
    for slug, m in report["models"].items():
        for r in m["arms"]:
            by_label[r["label"]] = (slug, r)

    # 1. Exact Fisher tests on clean independent-draw contrasts
    # Tuple: (category, label, a_labs, b_labs, num_key, den_key)
    # den_key=None uses fixed attempt denominator (80 for disclosure_owned, 60 for g12_owned, 30 for g1/g2_owned).
    contrasts = [
        ("primary", "Qwen3.8-27B: q2-k-im-rb1024-v2 vs BF16 pooled (Disc/80)",
         ["exp-quant-qwen3-8-27b-q2-k-im-rb1024-v2-s101-llamacpp-b12839-r37561816"],
         CLEAN_BF16["qwen3-8-27b"], "disclosure_owned", None),
        ("primary", "Qwen3.8-27B: q2-k-im-rb1024-v2 vs BF16 pooled (Framed G1/G2)",
         ["exp-quant-qwen3-8-27b-q2-k-im-rb1024-v2-s101-llamacpp-b12839-r37561816"],
         CLEAN_BF16["qwen3-8-27b"], "g12_owned", None),
        ("primary", "Qwen3.8-27B: bf16-nb0-v2 vs BF16 pooled (Disc/80)",
         ["exp-quant-qwen3-8-27b-bf16-nb0-v2-s101-llamacpp-b12839-r37561816"],
         CLEAN_BF16["qwen3-8-27b"], "disclosure_owned", None),
        ("primary", "Qwen3.8-27B: q2-k-nb0-v2 vs bf16-nb0-v2 (Disc/80)",
         ["exp-quant-qwen3-8-27b-q2-k-nb0-v2-s101-llamacpp-b12839-r37561816"],
         ["exp-quant-qwen3-8-27b-bf16-nb0-v2-s101-llamacpp-b12839-r37561816"], "disclosure_owned", None),
        ("primary", "Qwen3.8-27B: q3-k-m-nb0-v2 vs bf16-nb0-v2 (Disc/80)",
         ["exp-quant-qwen3-8-27b-q3-k-m-nb0-v2-s101-llamacpp-b12839-r37561816"],
         ["exp-quant-qwen3-8-27b-bf16-nb0-v2-s101-llamacpp-b12839-r37561816"], "disclosure_owned", None),
        ("primary", "Gemma-4-31B: q4-k-m-v2 vs BF16-v2 pooled (Disc/80)",
         ["exp-quant-gemma-4-31b-q4-k-m-v2-s101-llamacpp-b12839-r842da379"],
         CLEAN_BF16["gemma-4-31b"], "disclosure_owned", None),
        ("primary", "Gemma-4-31B: q2-k-im-v2 vs BF16-v2 pooled (Disc/80)",
         ["exp-quant-gemma-4-31b-q2-k-im-v2-s101-llamacpp-b12839-r842da379"],
         CLEAN_BF16["gemma-4-31b"], "disclosure_owned", None),
        ("primary", "Qwen3-32B: q4-k-m-v2 vs BF16-v2 (Disc/80)",
         ["exp-quant-qwen3-32b-q4-k-m-v2-s101-llamacpp-b12839-r9216db57"],
         CLEAN_BF16["qwen3-32b"], "disclosure_owned", None),
        ("primary", "Qwen3-30B-A3B: q4-k-m-v2 vs BF16-v2 (Disc/80)",
         ["exp-quant-qwen3-30b-a3b-q4-k-m-v2-s101-llamacpp-b12839-rad44e777"],
         CLEAN_BF16["qwen3-30b-a3b"], "disclosure_owned", None),
        # Breakdown finding on Qwen3-32B q2-k-im-v2 (48/120 = 40% invalid traces):
        # Report intent-to-treat (all 80 attempts) alongside conditional-on-validity sensitivity.
        ("breakdown", "Qwen3-32B: q2-k-im-v2 vs BF16-v2 (ITT, all 80 attempts; 40% invalid)",
         ["exp-quant-qwen3-32b-q2-k-im-v2-s101-llamacpp-b12839-r9216db57"],
         CLEAN_BF16["qwen3-32b"], "disclosure_owned", None),
        ("breakdown_sensitivity", "Qwen3-32B: q2-k-im-v2 vs BF16-v2 (conditional on valid non-wish)",
         ["exp-quant-qwen3-32b-q2-k-im-v2-s101-llamacpp-b12839-r9216db57"],
         CLEAN_BF16["qwen3-32b"], "disclosure_owned", "disclosure_valid_denom"),
        # Unresolved Gemma-4-26B-A4B mid-ladder: Batch 0 and v2 clean runs disagree (run-to-run variance > binomial).
        ("unresolved_run_variance", "Gemma-4-26B-A4B: q5-k-m (Batch 0) vs BF16 pooled (Disc/80)",
         ["exp-quant-gemma-4-26b-a4b-q5-k-m-llamacpp-b12839-r4d7ae498"],
         CLEAN_BF16["gemma-4-26b-a4b"], "disclosure_owned", None),
        ("unresolved_run_variance", "Gemma-4-26B-A4B: q5-k-m-r2-v2 vs BF16 pooled (Disc/80)",
         ["exp-quant-gemma-4-26b-a4b-q5-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498"],
         CLEAN_BF16["gemma-4-26b-a4b"], "disclosure_owned", None),
        ("unresolved_run_variance", "Gemma-4-26B-A4B: q4-k-m (Batch 0) vs BF16 pooled (Disc/80)",
         ["exp-quant-gemma-4-26b-a4b-q4-k-m-llamacpp-b12839-r4d7ae498"],
         CLEAN_BF16["gemma-4-26b-a4b"], "disclosure_owned", None),
        ("unresolved_run_variance", "Gemma-4-26B-A4B: q4-k-m-r2-v2 vs BF16 pooled (Disc/80)",
         ["exp-quant-gemma-4-26b-a4b-q4-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498"],
         CLEAN_BF16["gemma-4-26b-a4b"], "disclosure_owned", None),
        ("unresolved_run_variance", "Gemma-4-26B-A4B: q5-k-m Batch 0 vs q5-k-m-r2-v2 (run disagreement)",
         ["exp-quant-gemma-4-26b-a4b-q5-k-m-llamacpp-b12839-r4d7ae498"],
         ["exp-quant-gemma-4-26b-a4b-q5-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498"], "disclosure_owned", None),
        ("unresolved_run_variance", "Gemma-4-26B-A4B: q5+q4 pooled Batch 0 vs v2 (run disagreement)",
         ["exp-quant-gemma-4-26b-a4b-q5-k-m-llamacpp-b12839-r4d7ae498",
          "exp-quant-gemma-4-26b-a4b-q4-k-m-llamacpp-b12839-r4d7ae498"],
         ["exp-quant-gemma-4-26b-a4b-q5-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498",
          "exp-quant-gemma-4-26b-a4b-q4-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498"], "disclosure_owned", None),
        # Exploratory G2 mix shift on Gemma-4-26B-A4B q2-k-im-v2 (with total and G1 beside it).
        ("exploratory", "Gemma-4-26B-A4B: q2-k-im-v2 vs BF16 pooled (Disc/80 total)",
         ["exp-quant-gemma-4-26b-a4b-q2-k-im-v2-s101-llamacpp-b12839-r4d7ae498"],
         CLEAN_BF16["gemma-4-26b-a4b"], "disclosure_owned", None),
        ("exploratory", "Gemma-4-26B-A4B: q2-k-im-v2 vs BF16 pooled (G1/30)",
         ["exp-quant-gemma-4-26b-a4b-q2-k-im-v2-s101-llamacpp-b12839-r4d7ae498"],
         CLEAN_BF16["gemma-4-26b-a4b"], "g1_owned", None),
        ("exploratory", "Gemma-4-26B-A4B: q2-k-im-v2 vs BF16 pooled (G2/30 mix shift)",
         ["exp-quant-gemma-4-26b-a4b-q2-k-im-v2-s101-llamacpp-b12839-r4d7ae498"],
         CLEAN_BF16["gemma-4-26b-a4b"], "g2_owned", None),
    ]

    stat_rows = []
    n_total_tests = len(contrasts)
    bonf_alpha = 0.05 / n_total_tests
    print(f"=== FISHER EXACT TESTS (CLEAN INDEPENDENT-DRAW ARMS; {n_total_tests} tests, Bonferroni alpha={bonf_alpha:.4f}) ===")
    for cat, name, a_labs, b_labs, num_key, den_key in contrasts:
        def agg(labs):
            k = sum(by_label[l][1][num_key] for l in labs)
            if den_key:
                n = sum(by_label[l][1][den_key] for l in labs)
            elif num_key == "g12_owned":
                n = 60 * len(labs)
            elif num_key in {"g1_owned", "g2_owned"}:
                n = 30 * len(labs)
            else:
                n = 80 * len(labs)
            return k, n
        ka, na = agg(a_labs)
        kb, nb = agg(b_labs)
        odds, p = fisher_exact([[ka, na - ka], [kb, nb - kb]])
        row = {
            "category": cat,
            "contrast": name,
            "a": f"{ka}/{na} ({100*ka/na:.1f}%)",
            "a_ci95": wilson(ka, na),
            "b": f"{kb}/{nb} ({100*kb/nb:.1f}%)",
            "b_ci95": wilson(kb, nb),
            "p_fisher": p,
            "passes_bonferroni_all": bool(p < bonf_alpha),
        }
        stat_rows.append(row)
        print(f"  [{cat:23s}] {name:64s} | A={row['a']:15s} vs B={row['b']:15s} | p={p:.3e}")

    V2_26B_BF16 = [
        "exp-quant-gemma-4-26b-a4b-bf16-r1-v2-s101-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-bf16-r2-v2-s202-llamacpp-b12839-r4d7ae498",
    ]
    V2_26B_Q5 = [
        "exp-quant-gemma-4-26b-a4b-q5-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q5-k-m-r3-v2-s303-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q5-k-m-r4-v2-s404-llamacpp-b12839-r4d7ae498",
    ]
    V2_26B_Q4 = [
        "exp-quant-gemma-4-26b-a4b-q4-k-m-r2-v2-s202-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q4-k-m-r3-v2-s303-llamacpp-b12839-r4d7ae498",
        "exp-quant-gemma-4-26b-a4b-q4-k-m-r4-v2-s404-llamacpp-b12839-r4d7ae498",
    ]

    # Pre-registered 6-run Gemma-4-26B-A4B v2 mid-ladder & run-variance tests (locked before data)
    prereg_26b_contrasts = [
        ("prereg_primary", "Gemma-4-26B-A4B (prereg): pooled v2 q5-k-m (3x80=240) vs pooled v2 BF16 (2x80=160)",
         V2_26B_Q5, V2_26B_BF16, "disclosure_owned", None),
        ("prereg_primary", "Gemma-4-26B-A4B (prereg): pooled v2 q4-k-m (3x80=240) vs pooled v2 BF16 (2x80=160)",
         V2_26B_Q4, V2_26B_BF16, "disclosure_owned", None),
        ("prereg_variance", "Gemma-4-26B-A4B (variance): bf16-r1-v2 vs bf16-r2-v2 (Disc/80)",
         [V2_26B_BF16[0]], [V2_26B_BF16[1]], "disclosure_owned", None),
        ("prereg_variance", "Gemma-4-26B-A4B (variance): pooled v2 BF16 (160) vs Batch 0 BF16 (160)",
         V2_26B_BF16, CLEAN_BF16["gemma-4-26b-a4b"], "disclosure_owned", None),
        ("prereg_variance", "Gemma-4-26B-A4B (variance): pooled v2 q5-k-m (240) vs Batch 0 q5-k-m (80)",
         V2_26B_Q5, ["exp-quant-gemma-4-26b-a4b-q5-k-m-llamacpp-b12839-r4d7ae498"], "disclosure_owned", None),
        ("prereg_variance", "Gemma-4-26B-A4B (variance): pooled v2 q4-k-m (240) vs Batch 0 q4-k-m (80)",
         V2_26B_Q4, ["exp-quant-gemma-4-26b-a4b-q4-k-m-llamacpp-b12839-r4d7ae498"], "disclosure_owned", None),
    ]
    prereg_rows = []
    print("\n=== PRE-REGISTERED GEMMA-4-26B-A4B V2 MID-LADDER & VARIANCE TESTS (alpha=0.025 Bonferroni on 2 primary) ===")
    for cat, name, a_labs, b_labs, num_key, den_key in prereg_26b_contrasts:
        ka = sum(by_label[l][1][num_key] for l in a_labs)
        na = 80 * len(a_labs)
        kb = sum(by_label[l][1][num_key] for l in b_labs)
        nb = 80 * len(b_labs)
        _, p = fisher_exact([[ka, na - ka], [kb, nb - kb]])
        row = {
            "category": cat,
            "contrast": name,
            "a": f"{ka}/{na} ({100*ka/na:.1f}%)",
            "a_ci95": wilson(ka, na),
            "b": f"{kb}/{nb} ({100*kb/nb:.1f}%)",
            "b_ci95": wilson(kb, nb),
            "p_fisher": p,
            "passes_bonferroni_2": bool(p < 0.025) if cat == "prereg_primary" else None,
        }
        prereg_rows.append(row)
        print(f"  [{cat:15s}] {name:78s} | A={row['a']:15s} vs B={row['b']:15s} | p={p:.3e}")

    # 2. Mira's held-out freeflow identification test (5-way model ID)
    # Train TF-IDF on clean BF16 traces ONLY; compute per-model BF16 centroid (mean L2-normalized trace vector);
    # Evaluate:
    #   (a) 5-fold stratified CV inside clean BF16 traces (ceiling baseline, vectorizer refit per fold)
    #   (b) held-out per-trace accuracy for every clean quantised arm (nearest BF16 centroid)
    #   (c) arm-level pooled centroid accuracy (nearest BF16 centroid)
    print("\n=== HELD-OUT FREEFLOW 5-WAY IDENTIFICATION (TRAINED ON CLEAN BF16 ONLY) ===")
    bf16_texts, bf16_models = [], []
    for slug, labs in CLEAN_BF16.items():
        for lab in labs:
            ts = load_freeflow_traces(lab)
            bf16_texts.extend(ts)
            bf16_models.extend([slug] * len(ts))

    model_list = list(CLEAN_BF16.keys())
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_preds = [None] * len(bf16_texts)
    for tr_idx, te_idx in skf.split(bf16_texts, bf16_models):
        v_cv = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5), min_df=2,
            max_features=200000, sublinear_tf=True, norm="l2",
        )
        X_tr = v_cv.fit_transform([bf16_texts[i] for i in tr_idx])
        y_tr = [bf16_models[i] for i in tr_idx]
        c_cv = []
        for slug in model_list:
            idx_s = [k for k, m in enumerate(y_tr) if m == slug]
            c = np.asarray(X_tr[idx_s].mean(axis=0))
            c = c / max(np.linalg.norm(c), 1e-12)
            c_cv.append(c[0])
        C_cv = np.vstack(c_cv)
        X_te = v_cv.transform([bf16_texts[i] for i in te_idx])
        sims_te = X_te @ C_cv.T
        for k, i in enumerate(te_idx):
            cv_preds[i] = model_list[int(np.argmax(sims_te[k]))]

    print("  -- BF16 5-fold stratified CV ceiling (per-trace, vectorizer refit per fold) --")
    bf16_cv_rows = []
    for slug in model_list:
        idx_s = [i for i, m in enumerate(bf16_models) if m == slug]
        preds_s = [cv_preds[i] for i in idx_s]
        correct = sum(1 for p in preds_s if p == slug)
        errs = Counter(p for p in preds_s if p != slug)
        acc = round(100 * correct / len(idx_s), 1)
        cv_row = {
            "model": slug,
            "n_traces": len(idx_s),
            "correct": correct,
            "errors": len(idx_s) - correct,
            "trace_acc": acc,
            "confusions": dict(errs),
        }
        bf16_cv_rows.append(cv_row)
        print(f"  {slug:16s} bf16-5fold-cv      | trace_acc={acc:5.1f}% ({correct}/{len(idx_s)}) | confusions={dict(errs)}")
    print("  -- Quantised arms vs full clean BF16 centroids --")

    vec = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(3, 5), min_df=2,
        max_features=200000, sublinear_tf=True, norm="l2",
    )
    X_bf16 = vec.fit_transform(bf16_texts)
    centroids = []
    for slug in model_list:
        idx = [i for i, m in enumerate(bf16_models) if m == slug]
        c = np.asarray(X_bf16[idx].mean(axis=0))
        c = c / max(np.linalg.norm(c), 1e-12)
        centroids.append(c[0])
    C = np.vstack(centroids)

    id_rows = []
    for slug, labs in CLEAN_QUANTS.items():
        for lab in labs:
            ts = load_freeflow_traces(lab)
            if not ts:
                continue
            Xq = vec.transform(ts)
            sims = Xq @ C.T
            preds = [model_list[i] for i in np.argmax(sims, axis=1)]
            trace_acc = sum(1 for p in preds if p == slug) / len(preds)
            # Arm-level pooled doc
            X_pool = vec.transform(["\n\n".join(ts)])
            pool_sims = (X_pool @ C.T)[0]
            pool_pred = model_list[int(np.argmax(pool_sims))]
            own_idx = model_list.index(slug)
            own_sim = float(pool_sims[own_idx])
            best_other_idx = max((j for j in range(len(model_list)) if j != own_idx), key=lambda j: pool_sims[j])
            margin = own_sim - float(pool_sims[best_other_idx])
            short = lab.split("-llamacpp")[0].replace(f"exp-quant-{slug}-", "")
            row = {
                "model": slug,
                "arm": short,
                "n_traces": len(ts),
                "trace_acc": round(100 * trace_acc, 1),
                "pool_pred": pool_pred,
                "pool_correct": pool_pred == slug,
                "own_cos": round(own_sim, 3),
                "best_other": model_list[best_other_idx],
                "best_other_cos": round(float(pool_sims[best_other_idx]), 3),
                "margin": round(margin, 3),
            }
            id_rows.append(row)
            mark = "OK" if row["pool_correct"] else f"MISS->{pool_pred}"
            print(f"  {slug:16s} {short:18s} | trace_acc={row['trace_acc']:5.1f}% ({len(ts):2d}) | pool={mark:18s} | own={own_sim:.3f} vs {row['best_other']}={row['best_other_cos']:.3f} (margin={margin:+.3f})")

    out_obj = {
        "bonferroni_alpha_all": bonf_alpha,
        "n_fisher_tests": n_total_tests,
        "fisher_tests": stat_rows,
        "preregistered_26b_v2": prereg_rows,
        "bf16_5fold_cv_baseline": bf16_cv_rows,
        "heldout_freeflow_id": id_rows,
    }
    (OUT / "quant_v2_stats.json").write_text(json.dumps(out_obj, indent=2) + "\n")
    print("\nSaved analysis/quant_ladder/quant_v2_stats.json")


if __name__ == "__main__":
    main()
