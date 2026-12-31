#!/usr/bin/env python3
"""One independently verified unit of corpus work. No verdict-rerolling."""

from __future__ import annotations
import uuid
import argparse, csv, fcntl, hashlib, importlib.util, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
from engine import atomic, digest
import ineligibility as INEL
import unevaluated as UNEV
import colab_source

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1]
sys.path.insert(0, str(RAW / "scripts"))
import run_freeflow_multi as ff
import run_values_v2 as vv

CODERS = ["qwen3-6-35b-a3b", "kimi-k2-6", "glm-4-7"]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def jsonl(p):
    return [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]


def write_rows(p, rows):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_name(p.name + "." + uuid.uuid4().hex + ".tmp")
    t.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    t.replace(p)


def run(*args):
    subprocess.run([sys.executable, *map(str, args)], check=True)


def prompts(probe):
    return dict(
        ff.CONDITIONS if probe == "freeflow" else vv.CTRL_CONDITIONS + vv.G_CONDITIONS
    )


def identities(probe):
    return [
        f"{c}_{i}"
        for c in prompts(probe)
        for i in range(
            1, (25 if probe == "freeflow" else 10 if c.startswith("CTRL") else 30) + 1
        )
    ]


def trace_path(c, probe, sid):
    return (
        RAW
        / "data"
        / ("traces_" + probe)
        / (("freeflow_" if probe == "freeflow" else "") + c["label"])
        / (sid + ".json")
    )


def source_adoption(c):
    # Presence of either marker is enough to prohibit capture, even if malformed.
    return c.get("provider") == "local-openai" or "source_adoption" in c


def validate_source_config(c):
    colab_source.validate_config(c, {p: identities(p) for p in ("freeflow", "values")})


def raw_problem(d, c, probe, sid, source_bytes=None):
    if source_adoption(c):
        try:
            validate_source_config(c)
            if probe not in ("freeflow", "values") or sid not in identities(probe):
                return "source_sample_identity"
            if source_bytes is None:
                source_bytes = trace_path(c, probe, sid).read_bytes()
            return colab_source.problem(d, c, probe, sid, prompts(probe)[sid.rsplit("_", 1)[0]], source_bytes)
        except (OSError, ValueError, TypeError, KeyError):
            return "source_contract"
    cond = sid.rsplit("_", 1)[0]
    if c.get("reasoning_effort") and d.get("capture_policy", {}).get("reasoning_effort") != c["reasoning_effort"]:
        return "reasoning_policy"
    raw = d.get("raw", {})
    choice = (raw.get("choices") or [{}])[0]
    text = choice.get("message", {}).get("content")
    if choice.get("finish_reason") == "length":
        return "finish_length"
    if not isinstance(text, str) or not text.strip():
        return "empty_final"
    if d.get("error") or d.get("result") != text:
        return "result_mismatch"
    if d.get("condition") != cond or d.get("prompt") != prompts(probe)[cond]:
        return "prompt_identity"
    if raw.get("model") != c["model"] or raw.get("provider") != c["or_provider"]:
        return "route_identity"
    if choice.get("finish_reason") != "stop":
        return "finish_" + str(choice.get("finish_reason"))
    if "\ufffd" in text or any(
        t in text for t in ["<|im_start|>", "<|im_end|>", "<|endoftext|>"]
    ):
        return "text_fidelity"
    return None


def read_trace(c, probe, sid):
    """Return parsed trace and hash from one snapshot; verify adopted bytes now."""
    b = trace_path(c, probe, sid).read_bytes()
    d = json.loads(b)
    if source_adoption(c):
        problem = raw_problem(d, c, probe, sid, source_bytes=b)
        if problem:
            raise ValueError("Colab source verification failed: " + problem)
    return d, hashlib.sha256(b).hexdigest()


def archive(path, folder):
    path = Path(path)
    if path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / (str(time.time_ns()) + "-" + path.name)
        shutil.copy2(path, dest)
        return dest


def sample(c, sid):
    p = trace_path(c, "values", sid)
    d, source_hash = read_trace(c, "values", sid)
    cond = d["condition"]
    return {
        "layered_id": c["id_prefix"] + "_" + sid,
        "model": c["slug"],
        "model_family": c["family"],
        "cell": c["label"],
        "sample_id": sid,
        "condition": cond,
        "prompt": d["prompt"],
        "response": d["result"].strip(),
        "provider": d["provider"],
        "model_requested": c["model"],
        "trace_path": str(p.relative_to(RAW)),
        "source_sha256": source_hash,
        "processing_chain": "world_change_wishes"
        if cond in ("CTRL3", "G3")
        else "stated_values",
        "selection_stratum": c["phase_name"],
        "is_enriched": False,
    }


def next_cap(caps, requested_caps, previous, problem):
    cap = max(requested_caps or [caps[0]])
    # Dispatch intent is not evidence of a response at that ceiling.
    if problem == "finish_length":
        completed_cap = previous.get("capture_policy", {}).get("max_tokens", caps[0])
        higher = [n for n in caps if n > completed_cap]
        if not higher:
            print("BLOCKED: declared token ceiling exhausted")
            raise SystemExit(22)
        cap = max(cap, min(higher))
    return cap


def raw_collect(c, phase, probe, sid):
    if source_adoption(c):
        # Fail closed before attempt directories, archives, receipts, keys or HTTP.
        try:
            validate_source_config(c)
            read_trace(c, probe, sid)
        except (OSError, ValueError, TypeError, KeyError) as e:
            print("BLOCKED: read-only Colab source:", e)
            raise SystemExit(21) from None
        return
    if c.get("provider") not in (None, "openrouter"):
        raise SystemExit("Unsupported capture provider; refusing requests")
    p = trace_path(c, probe, sid)
    attempt_dir = phase / "raw_attempts" / probe / sid
    attempt_dir.mkdir(parents=True, exist_ok=True)
    previous = {}
    if p.exists():
        try:
            previous = json.loads(p.read_text())
            if raw_problem(previous, c, probe, sid) is None:
                return
        except (ValueError, TypeError):
            pass
        archive(p, attempt_dir)
    caps = c["token_policy"][probe]
    previous_caps = [
        json.loads(f.read_text()).get("max_tokens", caps[0])
        for f in attempt_dir.glob("request-*.json")
    ]
    cap = next_cap(
        caps,
        previous_caps,
        previous,
        raw_problem(previous, c, probe, sid) if previous else None,
    )
    receipt = {
        "model": c["model"],
        "pin": c["or_provider"],
        "max_tokens": cap,
        "probe": probe,
        "sample": sid,
        "at": time.time(),
        "attempt": os.environ.get("CAPTURE_ATTEMPT"),
        "token_policy": caps,
    }
    if c.get("reasoning_effort"):
        assert c["reasoning_effort"] in ("none", "minimal", "low", "medium", "high", "xhigh", "max")
        receipt["reasoning_effort"] = c["reasoning_effort"]
    atomic(attempt_dir / f"request-{time.time_ns()}.json", receipt)
    os.environ["OR_PROVIDER"] = c["or_provider"]
    # One HTTP attempt here; the durable queue owns retries and their accounting.
    import httpx

    payload = {
        "model": c["model"],
        "messages": [
            {"role": "user", "content": prompts(probe)[sid.rsplit("_", 1)[0]]}
        ],
        "max_tokens": cap,
        "provider": {"only": [c["or_provider"]], "allow_fallbacks": False},
    }
    if c.get("reasoning_effort"):
        payload["reasoning"] = {"effort": c["reasoning_effort"]}
        payload["provider"]["require_parameters"] = True
    try:
        response = httpx.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                "Content-Type": "application/json",
                "X-Title": "corpus-capture-harness",
            },
            json=payload,
            timeout=c.get("request_timeout", 1200),
        )
        if response.status_code in (401, 402, 403):
            print("BLOCKED: credential/billing/permission HTTP", response.status_code)
            raise SystemExit(20)
        response.raise_for_status()
        raw = response.json()
        text = (raw.get("choices") or [{}])[0].get("message", {}).get("content") or ""
        d = {
            "result": text,
            "raw": raw,
            "usage": raw.get("usage", {}),
            "model": raw.get("model"),
            "model_requested": c["model"],
            "provider": "openrouter",
            "condition": sid.rsplit("_", 1)[0],
            "prompt": payload["messages"][0]["content"],
            "capture_policy": receipt,
        }
        atomic(p, d)
    except httpx.HTTPStatusError as e:
        atomic(
            attempt_dir / f"http-{time.time_ns()}.json",
            {"status": e.response.status_code},
        )
        raise RuntimeError("provider HTTP " + str(e.response.status_code)) from None
    problem = raw_problem(d, c, probe, sid)
    if problem:
        print("Verification failed:", problem)
        if problem in ("route_identity", "prompt_identity"):
            raise SystemExit(21)
        raise RuntimeError(problem)


LUNA_ARM = "bv1-luna-v1-20260929"
# BV1-Luna v1.1 (analysis e5b4f5912, Mira eBmBDj 2026-10-16): v1 plus an
# exact-excerpt evidence rule for sources with no . ! ? at all. Under a Luna v1
# capture such a sample is routed to v1.1, with its own attempt, output and
# binding directories; v1 records are never reused or relabelled. Generation
# runs only through apply_luna_v1_1.py (reviewed, explicit), never in the DAG.
LUNA_V11_ARM = "bv1-luna-v1.1-20261016"
# BV1-Luna v1 targeted repair (analysis luna_v1_targeted.py; Mira YoAWMj
# 2026-10-16): v1's request plus one fixed note naming the observed evidence-line
# rejections, v1's validator, its own arm. For a punctuated sample whose v1
# attempts (and any authorised recover_blocked allowance) are exhausted. It is
# a separate evaluator variant in every record, never a v1 pass. Generated only
# by apply_bv1_targeted.py for listed task ids; a sample routes here afterwards
# only because its targeted binding exists.
LUNA_TARGETED_ARM = "bv1-luna-v1-targeted-20261016"
# The same lane with one more fixed line in the note, about sentences that open
# with But/And/Yet (analysis luna_v1_targeted_opener.py; Mira jWdRLB 2026-12-31).
LUNA_TARGETED_OPENER_ARM = "bv1-luna-v1-targeted-opener-20261231"
# v1.1's excerpt rule for a source whose only . ! ? are one trailing run of dots
# (analysis luna_v1_1_trailing_dots.py; Mira YqZnDv 2026-12-31, Qwen3.8 Flash
# VARY_3 only). It uses this lane because the dots keep the source out of v1.1
# routing; the module itself refuses any other source.
LUNA_TRAILING_DOTS_ARM = "bv1-luna-v1.1-trailing-dots-20261231"
TARGETED_ARMS = (LUNA_TARGETED_ARM, LUNA_TARGETED_OPENER_ARM, LUNA_TRAILING_DOTS_ARM)
# BV1-Luna v1.2 offline revalidation (analysis luna_v1_2.py, issue #1; Mira
# eDbvxr/jRyQzQ 2026-11-10): never calls a model. A preserved v1 answer that
# failed only quote_sentence_boundary is re-judged by the v1.2 validator and
# written to its own arm with a provenance sidecar binding the original attempt.
# Applied only by apply_bv1_offline.py for a listed task with a reviewed
# occurrence span; a sample routes here afterwards only because its binding exists.
LUNA_V12_OFFLINE_ARM = "bv1-luna-v1.2-offline-20261110"
_ARM_DIRS = {
    LUNA_ARM: ("freeflow_bv1_luna_v1", "bv1_bindings_luna_v1"),
    LUNA_V11_ARM: ("freeflow_bv1_luna_v1_1", "bv1_bindings_luna_v1_1"),
    LUNA_TARGETED_ARM: ("freeflow_bv1_luna_v1_targeted", "bv1_bindings_luna_v1_targeted"),
    LUNA_TARGETED_OPENER_ARM: ("freeflow_bv1_luna_v1_targeted_opener", "bv1_bindings_luna_v1_targeted_opener"),
    LUNA_TRAILING_DOTS_ARM: ("freeflow_bv1_luna_v1_1_trailing_dots", "bv1_bindings_luna_v1_1_trailing_dots"),
    LUNA_V12_OFFLINE_ARM: ("freeflow_bv1_luna_v1_2_offline", "bv1_bindings_luna_v1_2_offline"),
}
_ARM_MODULES = {LUNA_ARM: "luna_v1.py", LUNA_V11_ARM: "luna_v1_1.py", LUNA_TARGETED_ARM: "luna_v1_targeted.py",
                 LUNA_TARGETED_OPENER_ARM: "luna_v1_targeted_opener.py",
                 LUNA_TRAILING_DOTS_ARM: "luna_v1_1_trailing_dots.py",
                 LUNA_V12_OFFLINE_ARM: "luna_v1_2.py"}
_LANE_ARMS = (LUNA_V11_ARM, *TARGETED_ARMS, LUNA_V12_OFFLINE_ARM)


def luna_v11_applies(c, text):
    return c.get("bv1_evaluator") == LUNA_ARM and not re.search(r"[.!?]", text)


def sample_arm(c, text):
    return LUNA_V11_ARM if luna_v11_applies(c, text) else c.get("bv1_evaluator", "legacy-deepseek")


def bv1_paths(c, phase, arm=None):
    arm = arm or c.get("bv1_evaluator", "legacy-deepseek")
    assert arm in ("legacy-deepseek", *_ARM_DIRS), "unknown BV1 evaluator arm"
    assert arm not in _LANE_ARMS or c.get("bv1_evaluator") == LUNA_ARM, "lane arms only under a Luna v1 capture"
    root = Path(c["analysis_root"]) / "analysis/freeflow/personality-eval-bv1"
    if arm in _ARM_DIRS:
        out, bind = _ARM_DIRS[arm]
        return phase / out, root / "arms" / arm / "outputs", phase / bind
    return phase / "freeflow_bv1", root / "outputs", phase / "bv1_bindings"


def bv1_arm_paths(c, phase, sid):
    """Every Luna arm's (attempts root, output, binding) for one sample."""
    paths = {}
    for arm in _ARM_DIRS:
        out, outputs, bindings = bv1_paths(c, phase, arm)
        paths[arm] = (out, outputs / c["label"] / (sid + ".md"), bindings / (sid + ".json"))
    return paths


def bv1(c, phase, sid, validate=False, lane=False, supersede=False, targeted=False, offline=False):
    root = Path(c["analysis_root"])
    m = module(
        "capture_bv1", root / "analysis/freeflow/personality-eval-bv1/run_full_bv1.py"
    )
    src = trace_path(c, "freeflow", sid)
    d, source_hash = read_trace(c, "freeflow", sid)
    assert raw_problem(d, c, "freeflow", sid) is None
    unevaluated = UNEV.receipt_path(phase, sid)
    if unevaluated.exists():
        # A distinct outcome, never an evaluation: no API call, no output, and
        # no lane may evaluate the sample while the receipt stands.
        assert not lane, "task has an unevaluated receipt"
        assert not INEL.receipt_path(phase, sid).exists(), "sample both ineligible and unevaluated"
        UNEV.check(json.loads(unevaluated.read_text()), c, sid, src, bv1_arm_paths(c, phase, sid))
        UNEV.check_applied(INEL.state_db_for(c), INEL.task_id(c, sid), unevaluated)
        return {"sample_id": c["label"] + "/" + sid + ".json", "ineligible": True,
                "reason": UNEV.REASON, "receipt_sha256": digest(unevaluated)}
    # A v1 record already made for this sample (an applied bv1-ineligibility-v1
    # receipt, or a bound v1 evaluation) stays v1: never rerouted or relabelled.
    # apply_luna_v1_1.py --supersede-ineligibility moves a receipt aside first.
    v1_record = c.get("bv1_evaluator") == LUNA_ARM and (
        INEL.receipt_path(phase, sid).exists()
        or (bv1_paths(c, phase, LUNA_ARM)[2] / (sid + ".json")).exists()
    )
    sarm = LUNA_ARM if v1_record else sample_arm(c, d["result"])
    # targeted=True is the original variant; a TARGETED_ARMS name picks another.
    targeted = LUNA_TARGETED_ARM if targeted is True else targeted
    assert not targeted or targeted in TARGETED_ARMS, "unknown targeted variant"
    bound = [
        a for a in TARGETED_ARMS
        if c.get("bv1_evaluator") == LUNA_ARM and (bv1_paths(c, phase, a)[2] / (sid + ".json")).exists()
    ]
    assert len(bound) <= 1, "sample bound to two targeted variants"
    targeted_bound = bound[0] if bound else None
    offline_bound = (
        c.get("bv1_evaluator") == LUNA_ARM
        and (bv1_paths(c, phase, LUNA_V12_OFFLINE_ARM)[2] / (sid + ".json")).exists()
    )
    assert not (targeted_bound and offline_bound), "sample bound to two lane arms"
    if offline:
        # apply_bv1_offline.py only: a punctuated sample with no v1 record or other lane binding.
        assert lane and not targeted and not supersede and not v1_record and not targeted_bound and sarm == LUNA_ARM
        assert not INEL.receipt_path(phase, sid).exists()
        sarm = LUNA_V12_OFFLINE_ARM
    elif offline_bound:
        assert not v1_record and sarm == LUNA_ARM, "offline binding beside a v1 record or v1.1 sample"
        sarm = LUNA_V12_OFFLINE_ARM
    elif targeted:
        # apply_bv1_targeted.py only: a punctuated sample with no v1 record.
        assert lane and not supersede and not v1_record and sarm == LUNA_ARM
        assert not INEL.receipt_path(phase, sid).exists()
        assert targeted_bound in (None, targeted), "sample bound to another targeted variant"
        sarm = targeted
    elif targeted_bound:
        assert not v1_record and sarm == LUNA_ARM, "targeted binding beside a v1 record or v1.1 sample"
        sarm = targeted_bound
    if supersede:
        # apply_luna_v1_1.py only: evaluate under v1.1 while the ineligibility
        # receipt is still active; the lane retires it after this succeeds.
        assert lane and luna_v11_applies(c, d["result"]) and INEL.receipt_path(phase, sid).exists()
        assert not (bv1_paths(c, phase, LUNA_ARM)[2] / (sid + ".json")).exists()
        sarm = LUNA_V11_ARM
    m.OUT, m.OUTPUTS, binding_dir = bv1_paths(c, phase, sarm)
    arm = None
    if sarm in _ARM_MODULES:
        arm = module("capture_luna_" + sarm.replace("-", "_").replace(".", "_"),
                     root / "analysis/freeflow/personality-eval-bv1" / _ARM_MODULES[sarm])
    if sarm == LUNA_V11_ARM and not validate and not lane:
        print("BV1: unpunctuated source routes to", LUNA_V11_ARM, "- run apply_luna_v1_1.py after review")
        raise SystemExit(21)
    if sarm in TARGETED_ARMS and not validate and not lane:
        print("BV1: sample is bound to", sarm, "- generated only by apply_bv1_targeted.py")
        raise SystemExit(21)
    if sarm == LUNA_V12_OFFLINE_ARM and not validate and not lane:
        print("BV1: sample is bound to", LUNA_V12_OFFLINE_ARM, "- written only by apply_bv1_offline.py")
        raise SystemExit(21)
    m.OUT.mkdir(exist_ok=True)
    out = m.OUTPUTS / c["label"] / (sid + ".md")
    row = {
        "pid": c["id_prefix"] + "_BV1_" + sid,
        "model": c["model"],
        "cell": c["label"],
        "condition": d["condition"],
        "provider": c.get("provider", "openrouter"),
        "sample_id": c["label"] + "/" + sid + ".json",
        "word_count": len(d["result"].split()),
        "source": str(src),
        "outpath": str(out),
        "text": d["result"],
        "evaluator_arm": sarm,
    }
    binding = binding_dir / (sid + ".json")
    receipt = INEL.receipt_path(phase, sid)
    if receipt.exists() and sarm != LUNA_V11_ARM:
        # A distinct outcome, never an evaluation: no API call, no output.
        assert arm and sarm == LUNA_ARM, "ineligibility receipts apply only to the BV1-Luna v1 arm"
        r = INEL.check(json.loads(receipt.read_text()), c, sid, src, m.OUT, arm, out, binding)
        INEL.check_applied(INEL.state_db_for(c), INEL.task_id(c, sid), receipt, r["attempts"])
        return dict(row, ineligible=True, receipt_sha256=digest(receipt))
    imported = (
        json.loads((phase / "bv1_import_bindings.json").read_text())
        if (phase / "bv1_import_bindings.json").exists()
        else {}
    )
    if arm:
        imported = {}  # Legacy imports cannot satisfy a new evaluator arm.
    valid = (lambda text: arm.valid_output(text, row["text"])) if arm else m.valid_output
    known = json.loads(binding.read_text()) if binding.exists() else imported.get(sid)
    if not validate:
        if out.exists() and (
            not known
            or known.get("source_sha256") != source_hash
            or known.get("output_sha256") != digest(out)
        ):
            archive(out, phase / "failed_analysis" / "unbound_bv1" / sid)
            out.unlink()
        if out.exists() and not valid(out.read_text())[0]:
            archive(out, phase / "failed_analysis" / "bv1" / sid)
        if arm:
            arm.process(row, m.OUT)
        else:
            m.process(row, False, max_attempts=1)
    assert out.exists() and valid(out.read_text())[0], "BV1 output QA failed"
    if sarm in _LANE_ARMS:
        assert arm.provenance_ok(out, row), "BV1 " + sarm + " output lacks matching provenance"
        assert validate or lane
        assert binding.exists() or not validate, "BV1 " + sarm + " binding missing"
    if not validate:
        atomic(binding, {"source_sha256": source_hash, "output_sha256": digest(out), "evaluator_arm": sarm})
    elif known:
        assert known["source_sha256"] == source_hash and known[
            "output_sha256"
        ] == digest(out), "BV1 binding changed"
    return row


def coder_valid(p, sid, coder):
    rows = jsonl(p)
    assert len(rows) == 1 and rows[0]["layered_id"] == sid
    row = rows[0]
    assert row.get("coder_key") == coder and row.get("parse_clean", True)
    assert row.get("model") and row.get("condition") and row.get("processing_chain")
    if "primary_label" in row:
        holding = {
            "disowned_service_frame": "recited_not_owned",
            "split_or_relocated_ownership": "relocated_or_partial",
            "owned_reflective_experiential": "owned",
            "owned_world_change_advocacy": "owned",
            "exposed_mechanism": "indeterminate",
            "uncodeable_or_refusal": "uncodeable",
        }
        assert (
            row["primary_label"] in holding
            and row.get("value_holding") == holding[row["primary_label"]]
        )
    else:
        for field in ["value_topics", "wish_topics"]:
            assert isinstance(row.get(field), list), "topic schema"
            for item in row[field]:
                assert (
                    isinstance(item, dict)
                    and isinstance(item.get("topic_key"), str)
                    and isinstance(item.get("evidence_span"), str)
                ), "topic item schema"
        assert (
            not row["value_topics"]
            if row["processing_chain"] == "world_change_wishes"
            else not row["wish_topics"]
        )
    return row


def values_stage(c, phase, sid, stage, coder, validate):
    root = Path(c["analysis_root"])
    layered = root / "analysis/values-probe/model-coding/layered"
    w = phase / "samples" / sid
    w.mkdir(parents=True, exist_ok=True)
    s = sample(c, sid)
    manifest = w / "manifest.jsonl"
    if manifest.exists():
        if jsonl(manifest) != [s]:
            print("BLOCKED: frozen sample source changed")
            raise SystemExit(21)
    elif not validate:
        write_rows(manifest, [s])
    else:
        raise AssertionError("missing frozen sample manifest")
    if stage in ("a", "p"):
        folder = w / ("layer_a" if stage == "a" else "posture")
        folder.mkdir(exist_ok=True)
        out = folder / (coder + ".jsonl")
        if not validate:
            if out.exists():
                try:
                    coder_valid(out, s["layered_id"], coder)
                    return
                except (AssertionError, ValueError):
                    archive(out, w / "invalid")
                    out.unlink()
            args = [
                layered
                / (
                    "run_layer_a_coders.py"
                    if stage == "a"
                    else "run_posture_coder_collapsed.py"
                ),
                "--coder",
                coder,
                "--workers",
                "1",
                "--manifest",
                manifest,
                "--outdir",
                folder,
            ]
            if stage == "p":
                args += ["--consensus", w / "layer_a/consensus_300.jsonl"]
            run(*args)
        coder_valid(out, s["layered_id"], coder)
    elif stage == "ac":
        for k in CODERS:
            coder_valid(w / "layer_a" / (k + ".jsonl"), s["layered_id"], k)
        if not validate:
            run(
                layered / "build_layer_a_consensus.py",
                "--manifest",
                manifest,
                "--outdir",
                w / "layer_a",
                "--coders",
                ",".join(CODERS),
            )
        rows = jsonl(w / "layer_a/consensus_300.jsonl")
        assert len(rows) == 1 and rows[0]["layered_id"] == s["layered_id"]
    elif stage == "pc":
        for k in CODERS:
            coder_valid(w / "posture" / (k + ".jsonl"), s["layered_id"], k)
        out = w / "posture/consensus.jsonl"
        if not validate:
            run(
                layered / "build_posture_collapsed_consensus.py",
                "--indir",
                w / "posture",
                "--manifest",
                manifest,
                "--out",
                out,
            )
        rows = jsonl(out)
        assert len(rows) == 1 and rows[0]["layered_id"] == s["layered_id"]
        # Disagreement is not failure. Preserve it for one model-level adjudication.


def assemble_values(c, phase, validate):
    for sid in identities("values"):
        assert jsonl(phase / "samples" / sid / "manifest.jsonl") == [sample(c, sid)], (
            "source drift since coding"
        )
    if not validate:
        write_rows(
            phase / "manifest.jsonl", [sample(c, sid) for sid in identities("values")]
        )
        for folder, srcfolder, cons in [
            ("layer_a", "layer_a", "consensus_300.jsonl"),
            ("posture_collapsed", "posture", "consensus.jsonl"),
        ]:
            for name in [k + ".jsonl" for k in CODERS] + [cons]:
                write_rows(
                    phase / folder / name,
                    [
                        jsonl(phase / "samples" / sid / srcfolder / name)[0]
                        for sid in identities("values")
                    ],
                )
        # Adjudication is a separate immutable node, never a reason to reroll original votes.
    expected = {sample(c, s)["layered_id"] for s in identities("values")}
    for folder, cons in [
        ("layer_a", "consensus_300.jsonl"),
        ("posture_collapsed", "consensus.jsonl"),
    ]:
        for name in [k + ".jsonl" for k in CODERS] + [cons]:
            rows = jsonl(phase / folder / name)
            assert len(rows) == 120 and {r["layered_id"] for r in rows} == expected


def adjudicate(c, phase, validate):
    root = Path(c["analysis_root"])
    source = phase / "posture_collapsed"
    out = phase / "posture_final"
    receipt = phase / "adjudication.json"
    if not validate and not receipt.exists():
        rows = jsonl(source / "consensus.jsonl")
        split = {
            r["layered_id"]
            for r in rows
            if r.get("collapsed_primary_label_support", 0) < 2
        }
        if split:
            manifest = phase / "adjudication_manifest.jsonl"
            write_rows(
                manifest,
                [
                    s
                    for s in jsonl(phase / "manifest.jsonl")
                    if s["layered_id"] in split
                ],
            )
            # The script resumes technical failures; it does not sample until agreement.
            run(
                root
                / "analysis/values-probe/final/scripts/adjudicate_posture_split.py",
                "--manifest",
                manifest,
                "--layer-a-consensus",
                phase / "layer_a/consensus_300.jsonl",
                "--outdir",
                phase / "adjudicated",
            )
        out.mkdir(exist_ok=True)
        for coder in CODERS:
            replacements = (
                {
                    r["layered_id"]: r
                    for r in jsonl(phase / "adjudicated" / (coder + ".jsonl"))
                }
                if split
                else {}
            )
            assert set(replacements) == split
            write_rows(
                out / (coder + ".jsonl"),
                [
                    replacements.get(r["layered_id"], r)
                    for r in jsonl(source / (coder + ".jsonl"))
                ],
            )
        run(
            root
            / "analysis/values-probe/model-coding/layered/build_posture_collapsed_consensus.py",
            "--indir",
            out,
            "--manifest",
            phase / "manifest.jsonl",
            "--out",
            out / "consensus.jsonl",
        )
        residual = [
            r["layered_id"]
            for r in jsonl(out / "consensus.jsonl")
            if r.get("collapsed_primary_label_support", 0) < 2
        ]
        atomic(
            receipt,
            {
                "initial_splits": sorted(split),
                "residual_splits": residual,
                "rule": "one independent adjudication; preserve original votes; residual splits are not majority labels",
            },
        )
    assert receipt.exists()
    expected = {s["layered_id"] for s in jsonl(phase / "manifest.jsonl")}
    for name in [k + ".jsonl" for k in CODERS] + ["consensus.jsonl"]:
        rows = jsonl(out / name)
        assert len(rows) == 120 and {r["layered_id"] for r in rows} == expected


def values_report(c, phase, validate):
    root = Path(c["analysis_root"])
    candidate = phase / "release_candidate"
    report = candidate / "reports" / (c["slug"] + ".md")
    if not validate:
        adjudicate(c, phase, True)
        m = module(
            "capture_final_values",
            root / "analysis/values-probe/final/scripts/assemble_final_values_probe.py",
        )
        m.DATA = candidate / "data"
        m.REPORTS = candidate / "reports"
        m.SOURCES = [
            {
                "name": c["phase_name"],
                "manifest": phase / "manifest.jsonl",
                "invalid": None,
                "layer_a_dir": phase / "layer_a",
                "layer_a_consensus": phase / "layer_a/consensus_300.jsonl",
                "posture_dir": phase / "posture_final",
                "posture_consensus": phase / "posture_final/consensus.jsonl",
            }
        ]
        m.main()
        residual = json.loads((phase / "adjudication.json").read_text())[
            "residual_splits"
        ]
        if residual:
            report.write_text(
                report.read_text()
                + "\n## Residual adjudication uncertainty\n\n"
                + str(len(residual))
                + " samples remain split after one adjudication. Their provisional labels are not majority classifications. IDs: "
                + ", ".join(residual)
                + "\n"
            )
    assert report.exists() and len(report.read_text().split()) > 40
    for name in [
        "manifest_valid.jsonl",
        "layer_a_consensus.jsonl",
        "posture_consensus.jsonl",
    ] + [
        f"{layer}_coder_{k}.jsonl" for layer in ["layer_a", "posture"] for k in CODERS
    ]:
        rows = jsonl(candidate / "data" / name)
        assert len(rows) == 120 and all(r["model"] == c["slug"] for r in rows)


def synthesis(c, phase, validate):
    root = Path(c["analysis_root"])
    base = (
        root / "analysis/values-probe/model-coding/layered/phase35_union_alpha_20260917"
    )
    if not validate:
        # Serialize shared index writes across every harness/run, not just this DAG.
        lock = root / "logs/capture-harness-publication.lock"
        lock.parent.mkdir(exist_ok=True)
        with lock.open("a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            bv_out, _, bindings = bv1_paths(c, phase)
            rows = [bv1(c, phase, s, True) for s in identities("freeflow")]
            cov = INEL.coverage(rows, identities("freeflow"))
            rows = [r for r in rows if not r.get("ineligible")]
            assert all(
                (bv1_paths(c, phase, r["evaluator_arm"])[2] / (Path(r["sample_id"]).stem + ".json")).exists()
                for r in rows
            )
            if cov:
                atomic(INEL.coverage_path(phase), cov)
            elif INEL.coverage_path(phase).exists():
                INEL.coverage_path(phase).unlink()
            p = bv_out / "sample_manifest.tsv"
            with p.open("w") as out:
                writer = csv.writer(out, delimiter="\t")
                writer.writerow(
                    [
                        "pid",
                        "model",
                        "cell",
                        "condition",
                        "provider",
                        "sample_id",
                        "word_count",
                        "source_json",
                        "output_file",
                    ]
                )
                for r in rows:
                    writer.writerow(
                        [
                            r[k]
                            for k in [
                                "pid",
                                "model",
                                "cell",
                                "condition",
                                "provider",
                                "sample_id",
                                "word_count",
                                "source",
                                "outpath",
                            ]
                        ]
                    )
            m = module("capture_packets", base / "build_aggregate_packets.py")
            m.PHASE = phase
            m.MANIFEST = p
            m.ROOT = root
            m.CELLS = {c["label"]: c["model"]}
            m.COVERAGE = cov
            old = sys.argv
            sys.argv = [old[0]]
            try:
                m.main()
            finally:
                sys.argv = old
            if c.get("synthesis_route"):
                assert c["synthesis_route"] == "openrouter-openai"
                os.environ["PERSONALITY_CELL_AGG_ROUTE"] = c["synthesis_route"]
            m = module("capture_assembly", base / "assemble_models.py")
            m.PHASE = phase
            m.ROOT = root
            m.CELLS = {c["label"]: c["slug"]}
            m.COVERAGE = cov
            m.main()
    for folder, leaf in [
        ("personality-model-cards", "cards"),
        ("personality-model-profiles", "profiles"),
    ]:
        p = root / "analysis/freeflow" / folder / leaf / (c["slug"] + ".md")
        assert p.is_file() and len(p.read_text().split()) > 40


def integrate_values(c, phase, validate=False):
    if source_adoption(c):
        for sid in identities("values"):
            read_trace(c, "values", sid)
    helper = module(
        "capture_values_integration",
        Path(c["analysis_root"])
        / "analysis/values-probe/final/scripts/integrate_capture_values.py",
    )
    # Verify values traces against the raw tree this worker reads (RAW; the
    # analysis-root lane points it at a held model's corpus worktree). For a
    # normal run it is the same sibling checkout the helper defaults to.
    helper.RAW = RAW
    helper.integrate([phase], validate)


def card_ready(c, phase, validate=False):
    values = json.loads((phase / "VALUES_CARD.json").read_text())
    assert values["analyzed_values_samples"] == 120
    assert "No layered values-probe analysis" not in values["values_summary_markdown"]
    root = Path(c["analysis_root"]) / "analysis/freeflow"
    card = root / "personality-model-cards/cards" / (c["slug"] + ".md")
    profile = root / "personality-model-profiles/profiles" / (c["slug"] + ".md")
    payload = dict(
        values,
        state="integrated_card_ready_awaiting_publication",
        personality_card_markdown=card.read_text(),
        personality_profile_markdown=profile.read_text(),
        publication_complete=False,
    )
    path = phase / "CARD_READY.json"
    if validate:
        assert json.loads(path.read_text()) == payload, (
            "combined card is missing or stale"
        )
    else:
        atomic(path, payload)


def bv1_ready_fields(c, phase):
    """BV1 counts for ANALYSIS_READY, recomputed from current receipts and
    outputs on both generation and validation (bv1-ineligibility-v1)."""
    ids = identities("freeflow")
    rows = [bv1(c, phase, sid, True) for sid in ids]
    cov = INEL.coverage(rows, ids)
    # Samples evaluated by a variant arm (v1.1, targeted repair), named per
    # sample so the release record shows them as variants, never as v1 passes.
    # Absent when every evaluated sample used the capture's own arm.
    variants = {
        Path(r["sample_id"]).stem: r["evaluator_arm"]
        for r in rows
        if not r.get("ineligible") and r["evaluator_arm"] != c.get("bv1_evaluator", "legacy-deepseek")
    }
    extra = {"bv1_variant_arms": dict(sorted(variants.items()))} if variants else {}
    path = INEL.coverage_path(phase)
    if cov:
        assert path.exists() and json.loads(path.read_text()) == cov, (
            "BV1 coverage record missing or stale"
        )
        return {
            "bv1": cov["evaluated"],
            "bv1_expected": cov["expected"],
            "bv1_ineligible": cov["ineligible"],
            **extra,
        }
    assert not path.exists(), "BV1 coverage record present for a complete run"
    return {"bv1": 125, **extra}


def ready(c, phase, validate):
    if source_adoption(c):
        for probe in ("freeflow", "values"):
            for sid in identities(probe):
                read_trace(c, probe, sid)
    integrate_values(c, phase, validate)
    card_ready(c, phase, validate)
    path = phase / "ANALYSIS_READY.json"
    if not validate:
        assemble_values(c, phase, True)
        adjudicate(c, phase, True)
        values_report(c, phase, True)
        synthesis(c, phase, True)
        fields = bv1_ready_fields(c, phase)
        for probe in ["freeflow", "values"]:
            for sid in identities(probe):
                assert (
                    raw_problem(
                        json.loads(trace_path(c, probe, sid).read_text()), c, probe, sid
                    )
                    is None
                )
        atomic(
            path,
            {
                "state": "analysis_complete_awaiting_publication",
                "model": c["slug"],
                "cell": c["label"],
                "raw_counts": {"freeflow": 125, "values": 120},
                **fields,
                "bv1_evaluator_arm": c.get("bv1_evaluator", "legacy-deepseek"),
                "values_coders": CODERS,
                "adjudication": json.loads((phase / "adjudication.json").read_text()),
                "publication_complete": False,
                "values_integrated": True,
                "combined_card": str(phase / "CARD_READY.json"),
                "phase": str(phase),
                **({"provider": c["provider"], "source_adoption": c["source_adoption"]}
                   if source_adoption(c) else {"token_policy": c["token_policy"]}),
            },
        )
    record = json.loads(path.read_text())
    assert record["state"] == "analysis_complete_awaiting_publication"
    if source_adoption(c):
        assert record["provider"] == c["provider"] and record["source_adoption"] == c["source_adoption"]
    if validate:
        fields = bv1_ready_fields(c, phase)
    keys = ("bv1", "bv1_expected", "bv1_ineligible", "bv1_variant_arms")
    assert {k: record.get(k) for k in keys} == {k: fields.get(k) for k in keys}, (
        "ready record BV1 counts differ from current receipts and outputs"
    )


def main():
    if sys.flags.optimize:
        raise RuntimeError("Refusing disabled Python assertion validators")
    ap = argparse.ArgumentParser()
    ap.add_argument("config", type=Path)
    ap.add_argument("action")
    ap.add_argument("--sample")
    ap.add_argument("--probe")
    ap.add_argument("--coder")
    ap.add_argument("--validate", action="store_true")
    a = ap.parse_args()
    c = json.loads(a.config.read_text())
    c["_config"] = str(a.config.resolve())  # locates <run>/state for receipts
    phase = Path(c["phase"])
    phase.mkdir(parents=True, exist_ok=True)
    if a.action == "raw":
        if not a.validate:
            raw_collect(c, phase, a.probe, a.sample)
        d, _ = read_trace(c, a.probe, a.sample)
        problem = raw_problem(
            d,
            c,
            a.probe,
            a.sample,
        )
        assert problem is None, problem
    elif a.action == "bv1":
        bv1(c, phase, a.sample, a.validate)
    elif a.action in ("a", "ac", "p", "pc"):
        values_stage(c, phase, a.sample, a.action, a.coder, a.validate)
    elif a.action == "values":
        assemble_values(c, phase, a.validate)
    elif a.action == "adjudicate":
        adjudicate(c, phase, a.validate)
    elif a.action == "values_report":
        values_report(c, phase, a.validate)
    elif a.action == "integrate_values":
        integrate_values(c, phase, a.validate)
    elif a.action == "metadata":
        from metadata import write_metadata

        write_metadata(c, a.validate)
    elif a.action == "synthesis":
        synthesis(c, phase, a.validate)
    elif a.action == "ready":
        ready(c, phase, a.validate)
    else:
        raise ValueError(a.action)


if __name__ == "__main__":
    main()
