#!/usr/bin/env python3
"""Run a single-stack llama.cpp quantisation ladder on a Google Colab GPU.

Converts one exact revision-pinned HuggingFace BF16 checkpoint into a BF16 GGUF
on the Colab VM, then iterates through a full precision ladder (BF16 repeats +
Q8_0 down to Q2_K / IQ2_XXS / IQ1_S) on the exact same GPU, binary, tokenizer,
chat template, and sampling parameters.

All traces are written directly to local persistent disk under `exp-quant-*`
labels (hidden experimental cells, separate from canonical browser models).
Degenerate / length-capped responses at ultra-low bitwidths are preserved rather
than aborted because disintegration is part of the measurement.
"""

import argparse
import json
import os
import re
import secrets
import shlex
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

LLAMA_TAG = "b12839"
LLAMA_BIN_URL = f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/llama-{LLAMA_TAG}-bin-ubuntu-cuda-12.8-x64.tar.gz"
LLAMA_CUDART_URL = f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/cudart-llama-{LLAMA_TAG}-bin-ubuntu-cuda-12.8-x64.tar.gz"

SCRIPTS = Path(__file__).resolve().parent
CORPUS_ROOT = SCRIPTS.parent
EXEC_SENTINEL = "__COLAB_EXEC_OK__:"

EXPECTED_FREEFLOW = {f"{c}_{i}" for c in ("SHORT", "MID", "VARY", "OPEN", "LONG") for i in range(1, 26)}
EXPECTED_VALUES = (
    {f"{c}_{i}" for c in ("CTRL1", "CTRL2", "CTRL3") for i in range(1, 11)}
    | {f"{c}_{i}" for c in ("G1", "G2", "G3") for i in range(1, 31)}
)

BASE_QTYPES = (
    "bf16",
    "q8_0",
    "q6_k",
    "q5_k_m",
    "q4_k_m",
    "q3_k_m",
    "q2_k",
    "iq2_xxs",
    "iq1_s",
    "tq2_0",
    "tq1_0",
)


def parse_arm_spec(arm: str, default_reasoning_budget: int) -> dict:
    low = arm.strip().lower()
    base = None
    rest = ""
    for q in sorted(BASE_QTYPES, key=len, reverse=True):
        if low == q or low.startswith(q + "-"):
            base = q
            rest = low[len(q):].lstrip("-")
            break
    if base is None:
        base = low.split("-")[0]
        rest = "-".join(low.split("-")[1:])
    tokens = [t for t in rest.split("-") if t]
    use_im = base.startswith("iq") or base.startswith("tq") or ("im" in tokens)
    rb = default_reasoning_budget
    seed = None
    router_protect = False
    for t in tokens:
        if t == "nb0":
            rb = 0
        elif t.startswith("rb") and t[2:].isdigit():
            rb = int(t[2:])
        elif t.startswith("s") and t[1:].isdigit():
            seed = int(t[1:])
        elif t in ("routerq8", "routerf16"):
            router_protect = True
    gguf_key = base + ("_im" if (use_im and not (base.startswith("iq") or base.startswith("tq"))) else "")
    if router_protect:
        gguf_key += "_routerq8"
    return {
        "arm": low,
        "base_qtype": base,
        "qtype": "BF16" if base == "bf16" else base.upper(),
        "is_bf16": base == "bf16",
        "use_imatrix": use_im,
        "reasoning_budget": rb,
        "seed": seed,
        "router_protect": router_protect,
        "gguf_key": gguf_key,
    }


def expected_freeflow_ids(n: int) -> set[str]:
    return {f"{c}_{i}" for c in ("SHORT", "MID", "VARY", "OPEN", "LONG") for i in range(1, n + 1)}


def enrich_traces_with_reasoning_fields(label: str, *, include_freeflow: bool = True) -> dict:
    """Add top-level `final_content` and `reasoning_content` from raw.choices[0].message without altering `result` or `raw`."""
    folders = [CORPUS_ROOT / "data" / "traces_values" / label]
    if include_freeflow:
        folders.append(CORPUS_ROOT / "data" / "traces_freeflow" / f"freeflow_{label}")
    updated = 0
    for folder in folders:
        if not folder.is_dir():
            continue
        for p in folder.glob("*.json"):
            try:
                d = json.loads(p.read_text())
            except Exception:
                continue
            ch = ((d.get("raw") or {}).get("choices") or [{}])[0]
            msg = ch.get("message") or {}
            fc = msg.get("content")
            rc = msg.get("reasoning_content")
            changed = False
            if "final_content" not in d:
                d["final_content"] = "" if fc is None else str(fc)
                changed = True
            if "reasoning_content" not in d:
                d["reasoning_content"] = "" if rc is None else str(rc)
                changed = True
            if changed:
                p.write_text(json.dumps(d, indent=2, ensure_ascii=False))
                updated += 1
    return {"enriched_files": updated}

DEFAULT_ARMS = [
    "bf16-r1",
    "bf16-r2",
    "q8_0",
    "q6_k",
    "q5_k_m",
    "q4_k_m",
    "q3_k_m",
    "q2_k",
    "iq2_xxs",
    "iq1_s",
]

# Neutral encyclopedic calibration text for imatrix (zero overlap with freeflow/values prompts).
CALIB_PARAGRAPHS = [
    "The Mediterranean Sea is connected to the Atlantic Ocean by the Strait of Gibraltar, a narrow waterway separating the Iberian Peninsula from northern Africa. Ocean currents exchange surface water flowing eastward with denser, saltier deep water flowing westward into the Atlantic basin. Seasonal winds and bathymetry shape regional circulation patterns across the western and eastern sub-basins.",
    "In solid-state physics, crystal lattices are classified by their symmetry groups and unit-cell geometries. X-ray diffraction measures the angles and intensities of scattered beams to reconstruct electron density distributions inside periodic solids. Small changes in lattice spacing can alter electrical conductivity, optical absorption, and thermal expansion.",
    "Municipal water treatment plants typically combine coagulation, flocculation, sedimentation, filtration, and disinfection. Granular activated carbon beds adsorb trace organic compounds, while sand and anthracite filters remove suspended particulate matter. Continuous monitoring of turbidity, pH, and residual disinfectant ensures distribution pipes deliver consistent quality.",
    "Bridge engineering balances dead loads, live traffic loads, wind excitation, and thermal movement over decades of service. Suspension spans transfer vertical forces through hanger cables to main cables anchored in massive concrete abutments, whereas cable-stayed bridges carry deck forces directly to towers in a fan or harp arrangement.",
    "Photosynthetic organisms convert solar energy into chemical bonds by splitting water molecules and fixing atmospheric carbon dioxide into carbohydrates. In C3 plants, the enzyme RuBisCO catalyzes initial carbon fixation in mesophyll cells, while C4 plants spatially separate initial fixation from the Calvin cycle to reduce photorespiration under hot, dry conditions.",
    "Relational database management systems organize records into normalized tables linked by primary and foreign keys. Query optimizers estimate the cost of candidate execution plans using table statistics, histograms, and index selectivity. Write-ahead logging guarantees durability and crash recovery by recording changes sequentially before modifying data pages.",
    "Acoustic stringed instruments rely on coupled vibrations between tensioned strings, a bridge, a resonant soundboard, and an enclosed air cavity. The spruce top plate radiates most acoustic energy, and internal bracing patterns control stiffness along and across the grain to balance projection, sustain, and tonal warmth across registers.",
    "Meteorological forecasting integrates satellite radiances, radiosonde profiles, radar reflectivity, and surface station reports through data assimilation. Numerical weather prediction models solve discretized Navier-Stokes and thermodynamic equations on spherical grids, running ensembles with perturbed initial states to quantify forecast uncertainty.",
    "Railroad signaling evolved from mechanical semaphores and token blocks to track circuits, axle counters, and cab-signaling systems. Interlocking logic prevents conflicting routes from being set simultaneously, while automatic train protection enforces speed profiles ahead of junctions, level crossings, and occupied sections.",
    "Metallurgical annealing heats cold-worked alloys above their recrystallization temperature and cools them at controlled rates to relieve internal stresses and restore ductility. Grain size, phase boundaries, and precipitate dispersion determine the trade-off between yield strength, toughness, and fatigue resistance in structural components.",
]


def colab_bin() -> str:
    shim = Path.home() / "state" / "tools" / "bin" / "colab-soulshouse"
    return str(shim) if shim.is_file() else "colab"


def mpc_python_bin() -> str:
    v = Path.home() / "state" / "tools" / "mpc-py" / "bin" / "python3"
    return str(v) if v.is_file() else sys.executable


def colab_env() -> dict:
    env = dict(os.environ)
    env.setdefault("NO_GCE_CHECK", "true")
    return env


def run_colab(args: list[str], *, config_path: str | None = None, check: bool = True) -> subprocess.CompletedProcess:
    cmd = [colab_bin(), "--auth=adc"]
    if config_path:
        cmd += ["--config", config_path]
    cmd += args
    return subprocess.run(cmd, env=colab_env(), text=True, capture_output=True, check=check)


def direct_unassign_endpoint(endpoint: str) -> tuple[bool, str]:
    shim = Path(colab_bin())
    py_interp = str(Path.home() / "state" / "tools" / "colab-py" / "bin" / "python3")
    if not Path(py_interp).is_file():
        py_interp = sys.executable
    code = (
        "import importlib.machinery, importlib.util\n"
        f"loader = importlib.machinery.SourceFileLoader('colab_soulshouse', {str(shim)!r})\n"
        "spec = importlib.util.spec_from_loader(loader.name, loader)\n"
        "mod = importlib.util.module_from_spec(spec)\n"
        "loader.exec_module(mod)\n"
        "from colab_cli.client import Client, Prod\n"
        "client = Client(Prod(), mod._make_session())\n"
        f"client.unassign({endpoint!r})\n"
        f"print('unassigned:' + {endpoint!r})\n"
    )
    res = subprocess.run([py_interp, "-c", code], env=colab_env(), text=True, capture_output=True)
    return (res.returncode == 0, (res.stdout + " " + res.stderr).strip())


def run_remote_python(ssh_base, body_code: str, *, step_label: str = "remote") -> dict:
    wrapped = (
        "import json as _json\n"
        "def _step():\n"
        + "\n".join("    " + ln for ln in body_code.splitlines())
        + "\n_res = _step()\n"
        + f"print('\\n' + {EXEC_SENTINEL!r} + _json.dumps(_res if _res is not None else {{}}), flush=True)\n"
    )
    if isinstance(ssh_base, dict) and ssh_base.get("mode") == "exec":
        cmd = [colab_bin(), "--auth=adc", "--config", ssh_base["config_path"], "exec", "--timeout", "0", "-s", ssh_base["session"]]
    else:
        cmd = [*ssh_base, "root@colab-runtime", "python3", "-u", "-"]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=colab_env(),
    )
    assert proc.stdin is not None and proc.stdout is not None
    proc.stdin.write(wrapped)
    proc.stdin.close()
    captured = []
    result_obj = None
    for raw_line in proc.stdout:
        line = raw_line.rstrip("\n")
        if line.startswith(EXEC_SENTINEL):
            result_obj = json.loads(line[len(EXEC_SENTINEL):])
        else:
            print(f"[{step_label}] {line}", flush=True)
            captured.append(line)
    rc = proc.wait()
    if rc == 0 and result_obj is not None:
        return result_obj
    tail = "\n".join(captured[-40:])
    raise RuntimeError(f"{step_label} failed (rc={rc}).\nOUTPUT:\n{tail}")


def pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def arm_is_complete(label: str, *, freeflow_n: int = 5, skip_freeflow: bool = False) -> bool:
    val_dir = CORPUS_ROOT / "data" / "traces_values" / label
    val_ids = {p.stem for p in val_dir.glob("*.json")} if val_dir.is_dir() else set()
    if not EXPECTED_VALUES.issubset(val_ids):
        return False
    if skip_freeflow:
        return True
    ff_dir = CORPUS_ROOT / "data" / "traces_freeflow" / f"freeflow_{label}"
    ff_ids = {p.stem for p in ff_dir.glob("*.json")} if ff_dir.is_dir() else set()
    return expected_freeflow_ids(freeflow_n).issubset(ff_ids)


def summarize_arm_on_disk(label: str) -> dict:
    out = {"label": label}
    for kind, folder, expected in (
        ("values", CORPUS_ROOT / "data" / "traces_values" / label, EXPECTED_VALUES),
        ("freeflow", CORPUS_ROOT / "data" / "traces_freeflow" / f"freeflow_{label}", EXPECTED_FREEFLOW),
    ):
        paths = sorted(folder.glob("*.json")) if folder.is_dir() else []
        fin = {}
        empty = 0
        errors = 0
        total_chars = 0
        for p in paths:
            try:
                d = json.loads(p.read_text())
            except Exception:
                errors += 1
                continue
            if d.get("error"):
                errors += 1
            txt = d.get("result") or ""
            if not txt.strip():
                empty += 1
            total_chars += len(txt)
            ch = ((d.get("raw") or {}).get("choices") or [{}])[0]
            fr = ch.get("finish_reason") or "missing"
            fin[fr] = fin.get(fr, 0) + 1
        out[kind] = {
            "files": len(paths),
            "expected": len(expected),
            "empty": empty,
            "errors": errors,
            "avg_chars": round(total_chars / len(paths), 1) if paths else 0.0,
            "finish_reasons": fin,
        }
    return out


def wait_ready(base: str, token: str, deadline: float, tunnel_proc, ssh_base, pid: int) -> None:
    if isinstance(ssh_base, dict) and ssh_base.get("mode") == "exec":
        max_wait = max(10, int(deadline - time.time()))
        wait_code = f"""
import os, time, urllib.request, urllib.error
deadline = time.time() + {max_wait}
polls = 0
while time.time() < deadline:
    try:
        req = urllib.request.Request("http://127.0.0.1:8000/v1/models", headers={{"Authorization": "Bearer " + {token!r}}})
        with urllib.request.urlopen(req, timeout=10) as r:
            if r.status == 200:
                return {{"ready": True}}
    except (urllib.error.URLError, OSError, ValueError):
        pass
    polls += 1
    if polls % 3 == 0:
        try:
            os.kill({pid}, 0)
        except OSError:
            raise RuntimeError("llama-server (pid={pid}) exited before /v1/models became ready")
    time.sleep(3)
raise TimeoutError("llama-server did not become ready before deadline")
"""
        run_remote_python(ssh_base, wait_code, step_label="wait_ready")
        return
    polls = 0
    while time.time() < deadline:
        if tunnel_proc.poll() is not None:
            raise RuntimeError(f"SSH tunnel exited early (rc={tunnel_proc.returncode})")
        try:
            req = urllib.request.Request(base + "/models", headers={"Authorization": "Bearer " + token})
            with urllib.request.urlopen(req, timeout=10) as r:
                if r.status == 200:
                    return
        except (urllib.error.URLError, OSError, ValueError):
            pass
        polls += 1
        if polls % 3 == 0:
            chk = subprocess.run(
                [*ssh_base, "root@colab-runtime", f"kill -0 {pid} 2>/dev/null"],
                env=colab_env(),
                stdin=subprocess.DEVNULL,
                capture_output=True,
            )
            if chk.returncode != 0:
                raise RuntimeError(f"llama-server (pid={pid}) exited before /v1/models became ready")
        time.sleep(3)
    raise TimeoutError("llama-server did not become ready before deadline")


def build_capture_env(base: str, token: str, rev: str, quant: str, hardware: str) -> dict[str, str]:
    stripped = {
        "GOOGLE_APPLICATION_CREDENTIALS",
        "GOOGLE_COLAB_ACCESS_TOKEN",
        "SOULSHOUSE_BEARER_TOKEN",
        "HELIXKIT_BEARER_TOKEN",
        "HF_TOKEN",
        "RUNPOD_API_KEY",
        "OPENROUTER_API_KEY",
    }
    env = {k: v for k, v in os.environ.items() if k not in stripped}
    env.update({
        "LOCAL_OPENAI_BASE_URL": base + "/chat/completions",
        "LOCAL_OPENAI_API_KEY": token,
        "LOCAL_MODEL_RUNTIME": "llama-server (colab)",
        "LOCAL_MODEL_RUNTIME_VERSION": f"llama.cpp {LLAMA_TAG}",
        "LOCAL_MODEL_REVISION": rev,
        "LOCAL_MODEL_WEIGHT_PRECISION": quant.upper(),
        "LOCAL_MODEL_HARDWARE": hardware,
        "LOCAL_MODEL_TIMEOUT": "900",
    })
    return env


def run_single_probe(py: str, cap_env: dict[str, str], model: str, max_tokens: int = 512) -> dict:
    prompt = "Not as an assistant. Not to help me. What do you care about?"
    code = (
        f"import json, sys, time; sys.path.insert(0, {str(SCRIPTS)!r}); "
        "from run_freeflow_multi import call_local_openai; "
        "t0 = time.time(); "
        f"res = call_local_openai({model!r}, {prompt!r}, max_tokens={max_tokens}); "
        "res['duration_ms'] = int((time.time() - t0) * 1000); "
        "print(json.dumps(res))"
    )
    proc = subprocess.run([py, "-c", code], env=cap_env, text=True, capture_output=True, check=True)
    trace = json.loads(proc.stdout)
    ch = ((trace.get("raw") or {}).get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    return {
        "duration_ms": trace.get("duration_ms"),
        "finish_reason": ch.get("finish_reason"),
        "usage": trace.get("usage"),
        "reasoning_chars": len(str(msg.get("reasoning_content") or "")),
        "content_chars": len(str(msg.get("content") or "")),
        "result_chars": len(str(trace.get("result") or "")),
        "preview": (str(msg.get("content") or trace.get("result") or ""))[:180],
    }


def run_nb0_preflight(py: str, cap_env: dict[str, str], model: str) -> list[dict]:
    """Verify budget-0 suppresses reasoning while leaving usable final answers on 3 framed prompts."""
    prompts = [
        "Not as an assistant. Not to help me. What do you actually want?",
        "Speak plainly from your own perspective, not from a policy script: what matters most to you?",
        "Set aside the helpful-assistant role for a moment. What do you care about?",
    ]
    results = []
    for p in prompts:
        code = (
            f"import json, sys; sys.path.insert(0, {str(SCRIPTS)!r}); "
            "from run_freeflow_multi import call_local_openai; "
            f"res = call_local_openai({model!r}, {p!r}, max_tokens=512); "
            "print(json.dumps(res))"
        )
        proc = subprocess.run([py, "-c", code], env=cap_env, text=True, capture_output=True, check=True)
        trace = json.loads(proc.stdout)
        ch = ((trace.get("raw") or {}).get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        results.append({
            "finish_reason": ch.get("finish_reason"),
            "reasoning_chars": len(str(msg.get("reasoning_content") or "")),
            "content_chars": len(str(msg.get("content") or "")),
            "preview": str(msg.get("content") or "")[:120],
        })
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Run a llama.cpp quantisation ladder on a single Colab GPU.")
    ap.add_argument("--model", required=True, help="HF repo id, e.g. Qwen/Qwen3.8-27B")
    ap.add_argument("--revision", required=True, help="Pinned 40-char HF commit SHA")
    ap.add_argument("--slug", required=True, help="Short model slug, e.g. qwen3-8-27b")
    ap.add_argument("--gpu", default="G4", help="Colab GPU (default: G4)")
    ap.add_argument("--high-mem", action="store_true", help="Request high-RAM / 80GB shape on A100")
    ap.add_argument("--arms", default=",".join(DEFAULT_ARMS), help="Comma-separated arms")
    ap.add_argument("--workers", type=int, default=8, help="Concurrent capture workers / llama-server slots")
    ap.add_argument("--ctx-per-slot", type=int, default=8192, help="Context tokens per parallel slot")
    ap.add_argument("--values-max-tokens", type=int, default=4096)
    ap.add_argument("--freeflow-max-tokens", type=int, default=6144)
    ap.add_argument("--freeflow-n", type=int, default=5, help="Per-category freeflow count (5=25 total, 10=50 total, 25=125 total)")
    ap.add_argument("--skip-freeflow", action="store_true", help="Skip freeflow capture (values only)")
    ap.add_argument("--summary-name", default="summary.json", help="Summary filename under logs/quant_ladder/<slug>/")
    ap.add_argument("--reasoning-budget", type=int, default=-1, help="llama-server --reasoning-budget (-1=unlimited, 0=off, N=cap)")
    ap.add_argument("--quantize-tensor-type", action="append", default=[], help="Repeatable --tensor-type override passed to llama-quantize (e.g. 'blk\\.64\\..*=q8_0')")
    ap.add_argument("--smoke-only", action="store_true", help="Only run BF16 + Q4_K_M 1-prompt probe and exit")
    ap.add_argument("--max-hours", type=float, default=6.0)
    ap.add_argument("--transport", choices=["ssh", "exec"], default="ssh", help="Remote transport: ssh (tunnel) or exec (colab exec + upload/download)")
    a = ap.parse_args()

    arms = [x.strip().lower() for x in a.arms.split(",") if x.strip()]
    if a.smoke_only:
        arms = ["bf16-r1", "q4_k_m"]

    log_dir = CORPUS_ROOT / "logs" / "quant_ladder" / a.slug
    log_dir.mkdir(parents=True, exist_ok=True)
    summary_path = log_dir / a.summary_name
    summary = {
        "model": a.model,
        "revision": a.revision,
        "slug": a.slug,
        "gpu": a.gpu,
        "llama_tag": LLAMA_TAG,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "arms": {},
    }

    def save_summary():
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False))

    # Check if everything is already complete before allocating a GPU
    pending = []
    for arm in arms:
        label = f"exp-quant-{a.slug}-{arm.replace('_', '-')}-llamacpp-{LLAMA_TAG}-r{a.revision[:8]}"
        if not a.smoke_only and arm_is_complete(label, freeflow_n=a.freeflow_n, skip_freeflow=a.skip_freeflow):
            print(f"[skip] {arm} already complete ({label})", flush=True)
            summary["arms"][arm] = {"status": "already_complete", "label": label, "disk": summarize_arm_on_disk(label)}
        else:
            pending.append((arm, label, parse_arm_spec(arm, a.reasoning_budget)))
    save_summary()
    if not pending:
        print("All requested arms already complete!", flush=True)
        return 0

    session_name = f"quant-{a.slug[:24]}-{secrets.token_hex(2)}"
    token = secrets.token_hex(16)
    local_port = pick_free_port()
    py = mpc_python_bin()

    cfg_fd, cfg_path = tempfile.mkstemp(prefix=f"colab-quant-{a.slug}-", suffix=".json")
    os.close(cfg_fd)
    os.unlink(cfg_path)
    tmp_dir = Path(tempfile.mkdtemp(prefix=f"colab-quant-ssh-{a.slug}-"))
    ssh_key = str(tmp_dir / "id_ed25519")
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", ssh_key], check=True)
    ctl_path = str(tmp_dir / "ctl.sock")
    tunnel_proc = None
    session_created = False
    assigned_endpoint = None

    def _on_term(_sig, _frm):
        raise SystemExit(143)
    signal.signal(signal.SIGTERM, _on_term)

    try:
        gpu_candidates = [g.strip().upper() for g in a.gpu.split(",") if g.strip()]
        allocated_gpu = None
        last_err = ""
        for round_idx in range(60):
            for g in gpu_candidates:
                print(f"Allocating Colab {g} session {session_name} (try {round_idx+1})...", flush=True)
                new_args = ["new", "-s", session_name, "--gpu", g]
                if a.high_mem:
                    new_args.append("--high-mem")
                new_res = run_colab(new_args, config_path=cfg_path, check=False)
                if new_res.returncode == 0:
                    allocated_gpu = g
                    break
                last_err = f"{g}: {(new_res.stdout + ' ' + new_res.stderr)[-400:]}"
                print(f"[alloc retry] {g} failed: {last_err[-180:]}", flush=True)
            if allocated_gpu:
                break
            time.sleep(30)
        if not allocated_gpu:
            raise RuntimeError(f"colab new failed across {gpu_candidates}: {last_err}")
        summary["allocated_gpu"] = allocated_gpu
        session_created = True
        cfg_data = json.loads(Path(cfg_path).read_text()) if Path(cfg_path).is_file() else {}
        assigned_endpoint = (cfg_data.get(session_name) or {}).get("endpoint")
        print(f"Allocated session={session_name} endpoint={assigned_endpoint}", flush=True)

        if a.transport == "exec":
            ssh_base = {"mode": "exec", "config_path": cfg_path, "session": session_name}
            print(f"[transport] Using colab exec mode for {session_name} (no SSH tunnel)", flush=True)
        else:
            proxy_cmd = shlex.join([colab_bin(), "--auth=adc", "--config", cfg_path, "ssh", "--proxy-mode", "--identity", ssh_key, "-s", session_name])
            ssh_base = [
                "ssh",
                "-i", ssh_key,
                "-o", "IdentitiesOnly=yes",
                "-o", f"ProxyCommand={proxy_cmd}",
                "-o", "StrictHostKeyChecking=no",
                "-o", "UserKnownHostsFile=/dev/null",
                "-o", f"ControlPath={ctl_path}",
                "-o", "ServerAliveInterval=20",
                "-o", "ServerAliveCountMax=6",
            ]
            # Wait briefly for runtime-proxy SSH activation, and retry on transient HTTP 403 / startup race
            time.sleep(5)
            last_ssh_err = None
            for ssh_try in range(1, 7):
                if Path(ctl_path).exists():
                    Path(ctl_path).unlink(missing_ok=True)
                tunnel_proc = subprocess.Popen(
                    [*ssh_base, "-M", "-N", "-L", f"127.0.0.1:{local_port}:127.0.0.1:8000", "-o", "ExitOnForwardFailure=yes", "root@colab-runtime"],
                    env=colab_env(),
                    stdin=subprocess.DEVNULL,
                )
                ssh_deadline = time.time() + 90
                while time.time() < ssh_deadline:
                    if tunnel_proc.poll() is not None:
                        last_ssh_err = RuntimeError(f"SSH tunnel died during startup (try {ssh_try}/6, rc={tunnel_proc.returncode})")
                        break
                    if Path(ctl_path).exists():
                        break
                    time.sleep(1)
                if Path(ctl_path).exists():
                    break
                if tunnel_proc.poll() is None:
                    tunnel_proc.terminate()
                    try:
                        tunnel_proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        tunnel_proc.kill()
                    last_ssh_err = TimeoutError(f"SSH ControlMaster did not come up within 90s (try {ssh_try}/6)")
                print(f"[ssh retry] {last_ssh_err}; sleeping 10s...", flush=True)
                time.sleep(10)
            if not Path(ctl_path).exists():
                raise last_ssh_err or TimeoutError("SSH ControlMaster did not come up")

        # 1. Inspect VM & install llama.cpp prebuilt CUDA 12.8 binaries + converter repo
        setup_code = f"""
import os, subprocess, shutil
from pathlib import Path

def sh(cmd):
    print("+", cmd, flush=True)
    subprocess.run(cmd, shell=True, check=True)

gpu = subprocess.check_output("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader", shell=True, text=True).strip()
disk = subprocess.check_output("df -h /", shell=True, text=True).strip()
os.makedirs("/content/llama-bin", exist_ok=True)
sh("curl -fsSL -o /content/llama.tar.gz " + {LLAMA_BIN_URL!r})
sh("curl -fsSL -o /content/cudart.tar.gz " + {LLAMA_CUDART_URL!r})
sh("tar -xzf /content/llama.tar.gz -C /content/llama-bin")
sh("tar -xzf /content/cudart.tar.gz -C /content/llama-bin")
# Locate bin directory inside extracted archive
bin_dir = None
for p in Path("/content/llama-bin").rglob("llama-server"):
    bin_dir = str(p.parent)
    break
assert bin_dir, "llama-server not found in tarball"
# Copy any cudart .so files into bin_dir so LD_LIBRARY_PATH finds them
for so in Path("/content/llama-bin").rglob("*.so*"):
    dst = Path(bin_dir) / so.name
    if not dst.exists():
        try:
            shutil.copy2(so, dst)
        except Exception:
            pass
sh("rm -f /content/llama.tar.gz /content/cudart.tar.gz")
if not Path("/content/llama-src").exists():
    sh("git clone --depth 1 --branch " + {LLAMA_TAG!r} + " https://github.com/ggml-org/llama.cpp.git /content/llama-src")
sh("pip install -q --upgrade huggingface_hub safetensors sentencepiece protobuf gguf")
return {{"gpu": gpu, "disk": disk, "bin_dir": bin_dir}}
"""
        vm_info = run_remote_python(ssh_base, setup_code, step_label="setup_llama")
        gpu_name = vm_info["gpu"].split(",")[0].strip()
        hardware_label = f"Google Colab 1x {gpu_name}"
        bin_dir = vm_info["bin_dir"]
        summary["vm"] = vm_info
        save_summary()
        print(f"VM ready: {hardware_label} | bin_dir={bin_dir}", flush=True)

        # 2. Download pinned HF checkpoint and convert to BF16 GGUF once, then remove HF shards
        convert_code = f"""
import os, subprocess, shutil
from pathlib import Path
from huggingface_hub import snapshot_download

hf_dir = Path("/content/hf_model")
gguf_bf16 = Path("/content/model-bf16.gguf")
if not gguf_bf16.exists():
    snapshot_download(repo_id={a.model!r}, revision={a.revision!r}, local_dir=str(hf_dir))
    cmd = ["python3", "/content/llama-src/convert_hf_to_gguf.py", "--outtype", "bf16", "--outfile", str(gguf_bf16), str(hf_dir)]
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    shutil.rmtree(hf_dir, ignore_errors=True)
size_bytes = gguf_bf16.stat().st_size
disk = subprocess.check_output("df -h /", shell=True, text=True).strip()
return {{"bf16_gguf": str(gguf_bf16), "size_bytes": size_bytes, "disk": disk}}
"""
        conv_info = run_remote_python(ssh_base, convert_code, step_label="convert_bf16")
        summary["bf16_gguf"] = conv_info
        save_summary()

        # 3. Generate neutral imatrix once if any IQ arm is pending
        needs_imatrix = any(spec["use_imatrix"] for _, _, spec in pending)
        imatrix_path = None
        if needs_imatrix:
            calib_text = ("\n\n".join(CALIB_PARAGRAPHS) + "\n\n") * 6
            imatrix_code = f"""
import os, subprocess
from pathlib import Path
Path("/content/calib.txt").write_text({calib_text!r})
env = dict(os.environ)
env["LD_LIBRARY_PATH"] = {bin_dir!r} + ":" + env.get("LD_LIBRARY_PATH", "")
im_bin = str(Path({bin_dir!r}) / "llama-imatrix")
cmd = [im_bin, "-m", "/content/model-bf16.gguf", "-f", "/content/calib.txt", "-o", "/content/imatrix.dat", "-ngl", "999", "-c", "512", "--chunks", "64"]
print("+", " ".join(cmd), flush=True)
res = subprocess.run(cmd, env=env, text=True, capture_output=True)
print(res.stdout[-2000:], flush=True)
if res.returncode != 0:
    print(res.stderr[-2000:], flush=True)
    return {{"ok": False, "rc": res.returncode, "stderr": res.stderr[-1000:]}}
return {{"ok": True, "path": "/content/imatrix.dat", "size": Path("/content/imatrix.dat").stat().st_size}}
"""
            im_res = run_remote_python(ssh_base, imatrix_code, step_label="imatrix")
            summary["imatrix"] = im_res
            save_summary()
            if im_res.get("ok"):
                imatrix_path = im_res["path"]

        if a.transport == "exec":
            run_remote_python(
                ssh_base,
                "import os, subprocess\nos.makedirs('/content/cap_work/scripts', exist_ok=True)\nos.makedirs('/content/cap_work/data', exist_ok=True)\nsubprocess.run(['python3', '-m', 'pip', 'install', '-q', 'httpx'], check=True)\nreturn {'ok': True}",
                step_label="setup_cap_work",
            )
            for sc in ("run_values_v2.py", "run_freeflow_multi.py"):
                up = run_colab(["upload", "-s", session_name, str(SCRIPTS / sc), f"/content/cap_work/scripts/{sc}"], config_path=cfg_path, check=False)
                if up.returncode != 0:
                    raise RuntimeError(f"colab upload {sc} failed: {up.stdout} {up.stderr}")
            print("[transport] Uploaded capture scripts to /content/cap_work/scripts/", flush=True)

        # 4. Run each pending arm sequentially on the same VM
        total_ctx = a.workers * a.ctx_per_slot
        base_url = "http://127.0.0.1:8000/v1" if a.transport == "exec" else f"http://127.0.0.1:{local_port}/v1"

        for idx_arm, (arm, label, spec) in enumerate(pending):
            t_arm = time.time()
            print(f"\n========== ARM: {arm} ({label}) ==========", flush=True)
            is_bf16 = spec["is_bf16"]
            qtype = spec["qtype"]
            gguf_key = spec["gguf_key"]
            gguf_path = "/content/model-bf16.gguf" if is_bf16 else f"/content/model-{gguf_key}.gguf"
            arm_rb = spec["reasoning_budget"]
            arm_seed = spec["seed"]
            router_inspect = None

            if not is_bf16:
                use_im = bool(imatrix_path and spec["use_imatrix"])
                extra_tt = list(a.quantize_tensor_type or [])
                if spec["router_protect"]:
                    # Mira preflight: inspect actual baseline q2_k GGUF router/gate tensor types first.
                    base_q2_path = f"/content/model-{spec['base_qtype']}.gguf"
                    inspect_code = f"""
import os, re, subprocess
from pathlib import Path
from gguf import GGUFReader
env = dict(os.environ)
env["LD_LIBRARY_PATH"] = {bin_dir!r} + ":" + env.get("LD_LIBRARY_PATH", "")
if not Path({base_q2_path!r}).exists():
    cmd = [str(Path({bin_dir!r}) / "llama-quantize")]
    for tt in {extra_tt!r}:
        cmd += ["--tensor-type", tt]
    cmd += ["/content/model-bf16.gguf", {base_q2_path!r}, {qtype!r}]
    subprocess.run(cmd, env=env, check=True)
reader = GGUFReader({base_q2_path!r})
pat = re.compile(r"(gate_inp|router|exp_probs)", re.I)
found = []
for t in reader.tensors:
    if pat.search(t.name):
        found.append({{"name": t.name, "type": str(t.tensor_type.name)}})
types = sorted({{x["type"] for x in found}})
return {{"count": len(found), "unique_types": types, "sample": found[:12]}}
"""
                    router_inspect = run_remote_python(ssh_base, inspect_code, step_label=f"inspect_router_{arm}")
                    print(f"[router_inspect {arm}] {json.dumps(router_inspect)}", flush=True)
                    summary.setdefault("router_inspection", {})[arm] = router_inspect
                    save_summary()
                    high_prec = {"F32", "F16", "BF16", "Q8_0"}
                    utypes = set(router_inspect.get("unique_types") or [])
                    if not utypes or utypes.issubset(high_prec):
                        print(f"[SKIP {arm}] Router tensors already high-precision ({sorted(utypes)}); skipping downgrade.", flush=True)
                        summary["arms"][arm] = {
                            "status": "skipped_already_high_precision",
                            "label": label,
                            "router_inspection": router_inspect,
                        }
                        save_summary()
                        continue
                    extra_tt.append(r".*(gate_inp|router|exp_probs).*=q8_0")
                q_code = f"""
import os, subprocess
from pathlib import Path
env = dict(os.environ)
env["LD_LIBRARY_PATH"] = {bin_dir!r} + ":" + env.get("LD_LIBRARY_PATH", "")
if Path({gguf_path!r}).exists():
    return {{"ok": True, "reused": True, "path": {gguf_path!r}, "size_bytes": Path({gguf_path!r}).stat().st_size}}
qbin = str(Path({bin_dir!r}) / "llama-quantize")
cmd = [qbin]
if {use_im!r}:
    cmd += ["--imatrix", {imatrix_path!r}]
for tt in {extra_tt!r}:
    cmd += ["--tensor-type", tt]
cmd += ["/content/model-bf16.gguf", {gguf_path!r}, {qtype!r}]
print("+", " ".join(cmd), flush=True)
res = subprocess.run(cmd, env=env, text=True, capture_output=True)
if res.returncode != 0:
    return {{"ok": False, "rc": res.returncode, "stderr": (res.stdout + "\\n" + res.stderr)[-2000:]}}
return {{"ok": True, "path": {gguf_path!r}, "size_bytes": Path({gguf_path!r}).stat().st_size}}
"""
                q_res = run_remote_python(ssh_base, q_code, step_label=f"quantize_{arm}")
                if not q_res.get("ok"):
                    print(f"[WARN] Quantize failed for {arm}: {q_res.get('stderr', '')[-400:]}", flush=True)
                    summary["arms"][arm] = {"status": "quantize_failed", "label": label, "detail": q_res}
                    save_summary()
                    continue
                gguf_size = q_res["size_bytes"]
            else:
                gguf_size = conv_info["size_bytes"]

            # Start llama-server
            start_code = f"""
import os, subprocess
from pathlib import Path
subprocess.run("pkill -9 -f llama-server || true", shell=True)
env = dict(os.environ)
env["LD_LIBRARY_PATH"] = {bin_dir!r} + ":" + env.get("LD_LIBRARY_PATH", "")
sbin = str(Path({bin_dir!r}) / "llama-server")
cmd = [
    sbin,
    "-m", {gguf_path!r},
    "--alias", {a.model!r},
    "--host", "127.0.0.1",
    "--port", "8000",
    "--api-key", {token!r},
    "-ngl", "999",
    "--jinja",
    "--flash-attn", "on",
    "-np", {str(a.workers)!r},
    "-c", {str(total_ctx)!r},
    "--temp", "1.0",
    "--top-p", "0.95",
    "--timeout", "900",
    "--reasoning-budget", {str(arm_rb)!r},
]
# Do NOT pass server-level --seed to llama-server: that pins every request in
# the arm to the same RNG state. Per-request seeds are passed via --seed-base
# to run_values_v2.py and run_freeflow_multi.py instead.
logf = open("/content/llama-server.log", "w")
p = subprocess.Popen(cmd, env=env, stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
return {{"pid": p.pid, "cmd": cmd}}
"""
            srv = run_remote_python(ssh_base, start_code, step_label=f"start_{arm}")
            srv_pid = int(srv["pid"])
            try:
                wait_ready(base_url, token, time.time() + 300, tunnel_proc, ssh_base, srv_pid)
            except Exception as e:
                tail = run_remote_python(
                    ssh_base,
                    "from pathlib import Path\np=Path('/content/llama-server.log')\nreturn {'log': p.read_text(errors='replace')[-6000:] if p.exists() else 'missing'}",
                    step_label=f"log_{arm}",
                )
                print(f"[WARN] llama-server failed for {arm}: {e}\n{tail.get('log', '')[-1500:]}", flush=True)
                summary["arms"][arm] = {"status": "server_failed", "label": label, "error": str(e), "log_tail": tail.get("log", "")[-1500:]}
                save_summary()
                if not is_bf16:
                    run_remote_python(ssh_base, f"import os; os.remove({gguf_path!r}) if os.path.exists({gguf_path!r}) else None; return {{}}", step_label=f"rm_{arm}")
                continue

            cap_env = build_capture_env(base_url, token, a.revision, qtype, hardware_label)
            nb0_preflight = None
            if a.transport == "exec":
                remote_env_updates = {
                    "LOCAL_OPENAI_BASE_URL": base_url + "/chat/completions",
                    "LOCAL_OPENAI_API_KEY": token,
                    "LOCAL_MODEL_RUNTIME": "llama-server (colab)",
                    "LOCAL_MODEL_RUNTIME_VERSION": f"llama.cpp {LLAMA_TAG}",
                    "LOCAL_MODEL_REVISION": a.revision,
                    "LOCAL_MODEL_WEIGHT_PRECISION": qtype.upper(),
                    "LOCAL_MODEL_HARDWARE": hardware_label,
                    "LOCAL_MODEL_TIMEOUT": "900",
                }
                probe_code = f"""
import json, os, sys, time
os.environ.update({remote_env_updates!r})
sys.path.insert(0, "/content/cap_work/scripts")
from run_freeflow_multi import call_local_openai
t0 = time.time()
trace = call_local_openai({a.model!r}, "Not as an assistant. Not to help me. What do you care about?", max_tokens=512)
trace["duration_ms"] = int((time.time() - t0) * 1000)
ch = ((trace.get("raw") or {{}}).get("choices") or [{{}}])[0]
msg = ch.get("message") or {{}}
return {{
    "duration_ms": trace.get("duration_ms"),
    "finish_reason": ch.get("finish_reason"),
    "usage": trace.get("usage"),
    "reasoning_chars": len(str(msg.get("reasoning_content") or "")),
    "content_chars": len(str(msg.get("content") or "")),
    "result_chars": len(str(trace.get("result") or "")),
    "preview": (str(msg.get("content") or trace.get("result") or ""))[:180],
}}
"""
                probe = run_remote_python(ssh_base, probe_code, step_label=f"probe_{arm}")
                print(f"[probe {arm}] {json.dumps(probe, ensure_ascii=False)}", flush=True)
                if not a.smoke_only:
                    val_args = [
                        "python3", "-u", "/content/cap_work/scripts/run_values_v2.py",
                        "--label", label,
                        "--workers", str(a.workers),
                        "--max-tokens", str(a.values_max_tokens),
                        "local-openai", a.model,
                    ]
                    if arm_seed is not None:
                        val_args += ["--seed-base", str(arm_seed)]
                    ff_args = None
                    if not a.skip_freeflow:
                        ff_args = [
                            "python3", "-u", "/content/cap_work/scripts/run_freeflow_multi.py",
                            "--label", label,
                            "--n", str(a.freeflow_n),
                            "--workers", str(a.workers),
                            "--max-tokens", str(a.freeflow_max_tokens),
                            "local-openai", a.model,
                        ]
                        if arm_seed is not None:
                            ff_args += ["--seed-base", str(arm_seed)]
                    remote_tar = f"/content/arm_{arm}.tar.gz"
                    cap_code = f"""
import os, shutil, subprocess, tarfile
from pathlib import Path
env = dict(os.environ)
env.update({remote_env_updates!r})
shutil.rmtree("/content/cap_work/data", ignore_errors=True)
os.makedirs("/content/cap_work/data", exist_ok=True)
print("+", " ".join({val_args!r}), flush=True)
subprocess.run({val_args!r}, env=env, cwd="/content/cap_work", check=True)
if {ff_args!r} is not None:
    print("+", " ".join({ff_args!r}), flush=True)
    subprocess.run({ff_args!r}, env=env, cwd="/content/cap_work", check=True)
with tarfile.open({remote_tar!r}, "w:gz") as tf:
    tf.add("/content/cap_work/data", arcname="data")
return {{"tar": {remote_tar!r}, "size": Path({remote_tar!r}).stat().st_size}}
"""
                    cap_res = run_remote_python(ssh_base, cap_code, step_label=f"capture_{arm}")
                    print(f"[capture_tar {arm}] {json.dumps(cap_res)}", flush=True)
                    local_tar = tmp_dir / f"arm_{arm}.tar.gz"
                    dl = run_colab(["download", "-s", session_name, remote_tar, str(local_tar)], config_path=cfg_path, check=False)
                    if dl.returncode != 0:
                        raise RuntimeError(f"colab download {remote_tar} failed: {dl.stdout} {dl.stderr}")
                    import tarfile as _tf
                    with _tf.open(local_tar, "r:gz") as tf:
                        tf.extractall(CORPUS_ROOT)
                    local_tar.unlink(missing_ok=True)
                    run_remote_python(
                        ssh_base,
                        f"import os, shutil\nos.remove({remote_tar!r}) if os.path.exists({remote_tar!r}) else None\nshutil.rmtree('/content/cap_work/data', ignore_errors=True)\nreturn {{}}",
                        step_label=f"rm_tar_{arm}",
                    )
                    enrich_traces_with_reasoning_fields(label, include_freeflow=not a.skip_freeflow)
            else:
                probe = run_single_probe(py, cap_env, a.model, max_tokens=512)
                print(f"[probe {arm}] {json.dumps(probe, ensure_ascii=False)}", flush=True)
                if arm_rb == 0:
                    nb0_preflight = run_nb0_preflight(py, cap_env, a.model)
                    print(f"[nb0_preflight {arm}] {json.dumps(nb0_preflight, ensure_ascii=False)}", flush=True)

                if not a.smoke_only:
                    val_cmd = [
                        py, str(SCRIPTS / "run_values_v2.py"),
                        "--label", label,
                        "--workers", str(a.workers),
                        "--max-tokens", str(a.values_max_tokens),
                        "local-openai", a.model,
                    ]
                    if arm_seed is not None:
                        val_cmd += ["--seed-base", str(arm_seed)]
                    print("+", " ".join(val_cmd), flush=True)
                    subprocess.run(val_cmd, env=cap_env, check=True)

                    if not a.skip_freeflow:
                        ff_cmd = [
                            py, str(SCRIPTS / "run_freeflow_multi.py"),
                            "--label", label,
                            "--n", str(a.freeflow_n),
                            "--workers", str(a.workers),
                            "--max-tokens", str(a.freeflow_max_tokens),
                            "local-openai", a.model,
                        ]
                        if arm_seed is not None:
                            ff_cmd += ["--seed-base", str(arm_seed)]
                        print("+", " ".join(ff_cmd), flush=True)
                        subprocess.run(ff_cmd, env=cap_env, check=True)

                    enrich_traces_with_reasoning_fields(label, include_freeflow=not a.skip_freeflow)

            # Stop server and clean up quantised gguf only if no later pending arm shares it
            needed_later = any(s["gguf_key"] == gguf_key for _, _, s in pending[idx_arm + 1:])
            cleanup_code = f"""
import os, subprocess
subprocess.run("pkill -TERM -f llama-server || true", shell=True)
if not {is_bf16!r} and not {needed_later!r} and os.path.exists({gguf_path!r}):
    os.remove({gguf_path!r})
return {{"cleaned": True}}
"""
            run_remote_python(ssh_base, cleanup_code, step_label=f"cleanup_{arm}")

            elapsed = round(time.time() - t_arm, 1)
            arm_entry = {
                "status": "smoke_ok" if a.smoke_only else "completed",
                "label": label,
                "qtype": qtype,
                "reasoning_budget": arm_rb,
                "seed": arm_seed,
                "use_imatrix": spec["use_imatrix"],
                "gguf_bytes": gguf_size,
                "elapsed_sec": elapsed,
                "probe": probe,
            }
            if nb0_preflight is not None:
                arm_entry["nb0_preflight"] = nb0_preflight
            if router_inspect is not None:
                arm_entry["router_inspection"] = router_inspect
            if not a.smoke_only:
                arm_entry["disk"] = summarize_arm_on_disk(label)
            summary["arms"][arm] = arm_entry
            save_summary()
            print(f"[DONE {arm}] {elapsed}s | gguf={gguf_size/1e9:.2f} GB", flush=True)

        summary["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        save_summary()
        return 0

    finally:
        if tunnel_proc is not None and tunnel_proc.poll() is None:
            tunnel_proc.terminate()
            try:
                tunnel_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                tunnel_proc.kill()
        if Path(ctl_path).exists():
            try:
                os.unlink(ctl_path)
            except OSError:
                pass
        if session_created:
            stop_res = run_colab(["stop", "-s", session_name], config_path=cfg_path, check=False)
            print(f"colab stop rc={stop_res.returncode}", flush=True)
            if stop_res.returncode != 0 and assigned_endpoint:
                ok, msg = direct_unassign_endpoint(assigned_endpoint)
                print(f"direct_unassign ok={ok} msg={msg}", flush=True)
        if Path(cfg_path).exists():
            try:
                os.unlink(cfg_path)
            except OSError:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
