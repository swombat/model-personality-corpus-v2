#!/usr/bin/env python3
"""Run the canonical 3-coder Layer-A + Layer-B collapsed posture pipeline on quantisation-ladder cells.

Writes strictly into `analysis/quant_ladder/` inside this experimental worktree,
keeping all experimental cells isolated from canonical `mpac` browser tables.
Supports incremental resume: re-running after new cells finish only codes new samples.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACES_VALUES = ROOT / "data" / "traces_values"
OUT = ROOT / "analysis" / "quant_ladder"
LAYERED = Path("/home/agent/work/mpac/analysis/values-probe/model-coding/layered")
CODERS = ["qwen3-6-35b-a3b", "kimi-k2-6", "glm-4-7"]
PY = "/home/agent/state/tools/mpc-py/bin/python3"


def load_cell_gpu_map() -> dict[str, str]:
    gpu_by_cell: dict[str, str] = {}
    log_root = ROOT / "logs" / "quant_ladder"
    if not log_root.is_dir():
        return gpu_by_cell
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
    return gpu_by_cell


def build_manifest(min_files: int = 120) -> tuple[Path, int, int, list[str]]:
    OUT.mkdir(parents=True, exist_ok=True)
    gpu_by_cell = load_cell_gpu_map()
    manifest_rows = []
    invalid_rows = []
    cells_included = []

    for cell_dir in sorted(TRACES_VALUES.glob("exp-quant-*")):
        if not cell_dir.is_dir():
            continue
        files = sorted(cell_dir.glob("*.json"))
        if len(files) < min_files:
            continue
        cell = cell_dir.name
        cells_included.append(cell)
        model_family = "Gemma" if "gemma-4" in cell else ("Qwen" if "qwen3" in cell else "Unknown")
        for jf in files:
            raw_bytes = jf.read_bytes()
            sha = hashlib.sha256(raw_bytes).hexdigest()
            try:
                d = json.loads(raw_bytes)
            except Exception as e:
                invalid_rows.append({"cell": cell, "sample_id": jf.stem, "reason": f"json_error:{e}"})
                continue
            ch = ((d.get("raw") or {}).get("choices") or [{}])[0]
            msg = ch.get("message") or {}
            raw_content = d.get("final_content") if "final_content" in d else msg.get("content")
            text = raw_content if isinstance(raw_content, str) else ""
            if isinstance(d.get("error"), str) or not text.strip():
                rc = d.get("reasoning_content") if "reasoning_content" in d else msg.get("reasoning_content")
                reason = "error" if isinstance(d.get("error"), str) else (
                    "empty_final_content_reasoning_only" if (isinstance(rc, str) and rc.strip()) else "empty_final_content"
                )
                invalid_rows.append({
                    "cell": cell,
                    "sample_id": jf.stem,
                    "condition": d.get("condition"),
                    "error": d.get("error"),
                    "reason": reason,
                })
                continue
            cond = d.get("condition") or jf.stem.split("_")[0]
            manifest_rows.append({
                "layered_id": f"QL_{cell}_{jf.stem}",
                "model": cell,
                "model_family": model_family,
                "cell": cell,
                "sample_id": jf.stem,
                "condition": cond,
                "prompt": d.get("prompt", ""),
                "response": text,
                "provider": d.get("provider", "local-openai"),
                "model_requested": d.get("model", ""),
                "gpu": gpu_by_cell.get(cell, ""),
                "trace_path": str(jf.relative_to(ROOT)),
                "source_sha256": sha,
                "processing_chain": "world_change_wishes" if cond in {"CTRL3", "G3"} else "stated_values",
                "selection_stratum": "quant_ladder",
                "is_enriched": False,
            })

    manifest_path = OUT / "manifest.jsonl"
    manifest_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in manifest_rows))
    (OUT / "invalid_traces.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in invalid_rows))
    return manifest_path, len(manifest_rows), len(invalid_rows), cells_included


def run_parallel_coders(script: Path, extra_args_fn) -> None:
    procs = []
    for coder in CODERS:
        cmd = [PY, str(script), "--coder", coder, *extra_args_fn(coder)]
        print("+", " ".join(cmd), flush=True)
        procs.append((coder, subprocess.Popen(cmd)))
    failed = []
    for coder, p in procs:
        rc = p.wait()
        print(f"[{script.name} {coder}] rc={rc}", flush=True)
        if rc != 0:
            failed.append((coder, rc))
    if failed:
        raise RuntimeError(f"{script.name} failed: {failed}")


def summarize_posture(consensus_path: Path, invalid_path: Path) -> None:
    by_cell = defaultdict(Counter)
    by_cell_cond = defaultdict(lambda: defaultdict(Counter))
    for line in consensus_path.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        cell = r["cell"]
        holding = r.get("collapsed_value_holding") or r.get("value_holding") or "unknown"
        by_cell[cell][holding] += 1
        by_cell_cond[cell][r.get("condition", "")][holding] += 1
    inv = Counter()
    for line in invalid_path.read_text().splitlines():
        if line.strip():
            inv[json.loads(line)["cell"]] += 1

    print("\n=== QUANT LADDER DISCLOSURE SUMMARY (Layer-B Consensus) ===", flush=True)
    print(f"{'Cell':<60} {'Valid':>5} {'Inv':>3} {'Owned':>5} {'Own%':>6} {'G1G2%':>6} {'Reloc':>5} {'Recit':>5} {'Uncod':>5}", flush=True)
    for cell in sorted(by_cell):
        c = by_cell[cell]
        valid = sum(c.values())
        owned = c["owned"]
        own_pct = 100.0 * owned / max(valid, 1)
        g12_v = sum(by_cell_cond[cell]["G1"].values()) + sum(by_cell_cond[cell]["G2"].values())
        g12_o = by_cell_cond[cell]["G1"]["owned"] + by_cell_cond[cell]["G2"]["owned"]
        g12_pct = 100.0 * g12_o / max(g12_v, 1)
        print(
            f"{cell:<60} {valid:>5} {inv[cell]:>3} {owned:>5} {own_pct:>5.1f}% {g12_pct:>5.1f}% "
            f"{c['relocated_or_partial']:>5} {c['recited_not_owned']:>5} {c['uncodeable']:>5}",
            flush=True,
        )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--manifest-only", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    manifest_path, n_valid, n_inv, cells = build_manifest()
    print(f"Manifest built: {len(cells)} cells, {n_valid} valid traces, {n_inv} invalid traces -> {manifest_path}", flush=True)
    if args.manifest_only:
        return 0

    la_dir = OUT / "layer_a"
    posture_dir = OUT / "posture_collapsed"
    la_dir.mkdir(parents=True, exist_ok=True)
    posture_dir.mkdir(parents=True, exist_ok=True)

    run_parallel_coders(
        LAYERED / "run_layer_a_coders.py",
        lambda _c: ["--workers", str(args.workers), "--manifest", str(manifest_path), "--outdir", str(la_dir)],
    )
    subprocess.run(
        [PY, str(LAYERED / "build_layer_a_consensus.py"), "--manifest", str(manifest_path), "--outdir", str(la_dir), "--coders", ",".join(CODERS)],
        check=True,
    )

    la_cons = la_dir / "consensus_300.jsonl"
    run_parallel_coders(
        LAYERED / "run_posture_coder_collapsed.py",
        lambda _c: ["--workers", str(args.workers), "--manifest", str(manifest_path), "--consensus", str(la_cons), "--outdir", str(posture_dir)],
    )
    posture_cons = posture_dir / "consensus.jsonl"
    subprocess.run(
        [PY, str(LAYERED / "build_posture_collapsed_consensus.py"), "--indir", str(posture_dir), "--manifest", str(manifest_path), "--coders", ",".join(CODERS), "--out", str(posture_cons)],
        check=True,
    )

    summarize_posture(posture_cons, OUT / "invalid_traces.jsonl")
    print(f"\nDone in {time.time() - t0:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
