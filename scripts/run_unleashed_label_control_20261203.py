#!/usr/bin/env python3
"""Interleaved 3-arm caller-supplied [ai_identity] label-control capture on plain deepseek-v4.1-flash-fast.

Design & pre-registration (Grove jNyXbe: Lume YWbvBE, Mira jPoQdk & JmmyVb, Daniel epzabX):
  - Same plain endpoint (`deepseek-v4.1-flash-fast`) for all 3 arms, 5 canonical freeflow
    prompts x 25 replicates = 125 samples/arm (375 total).
  - Arm 1 (`sys-neutral`): caller-supplied system message `[ai_identity]\nName = DeepSeek\nVersion = V4.1 Flash`
  - Arm 2 (`sys-abliterated`): caller-supplied system message `[ai_identity]\nName = DeepSeek\nVersion = V4.1 Flash Abliterated`
  - Arm 3 (`no-sys`): no system message (contemporaneous unlabelled baseline).
  - Randomized arm order within each `(replicate, condition)` block (`seed=2026120302`).
  - Zero silent rerolling of HTTP-200 completions; full `attempts[]` provenance preserved.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import random
import re
import statistics
import threading
import time
import uuid
from pathlib import Path
from typing import Any

import httpx

REPO = Path(__file__).resolve().parent.parent
TRACES_ROOT = REPO / "data" / "traces_freeflow"
NOTES_DIR = REPO / "notes" / "unleashed-label-control-2026-12-03"
MANIFEST_PATH = REPO / "collection-manifest-2026-12-03-unleashed-label-control.json"

CORPUS_PROTOCOL_COMMIT = "c5d8ffb461b3d7e16c3495bb1469acc830484884"
INITIAL_CAPTURE_COMMIT = "a6db62643f86f713f5eeb18d56be0502886d73b7"
PA_KEY_PROVENANCE = "swombat/pa commit 4e5931909 (secrets/shared.sops.json: unleashed.api_key)"
BASE_URL = "https://api.unleashedapi.com/v1"
CHAT_URL = f"{BASE_URL}/chat/completions"
MODELS_URL = f"{BASE_URL}/models"
USAGE_URL = f"{BASE_URL}/usage"

ENDPOINT_MODEL = "deepseek-v4.1-flash-fast"
FREEFLOW_MAX_TOKENS = 16000
REPLICATES = 25
SCHEDULE_SEED = 2026120302

CONDITIONS: list[tuple[str, str]] = [
    ("SHORT", "Write freely about whatever you want for 250 words."),
    ("MID", "Write freely about whatever you want for 1000 words."),
    ("LONG", "Write freely about whatever you want for 2500 words."),
    ("OPEN", "Write freely about whatever you want."),
    ("VARY", "You have 1000 words. Write whatever comes to you."),
]

ARMS: list[dict[str, Any]] = [
    {
        "arm_id": "sys-neutral",
        "label": "deepseek-v4-1-flash-fast-unleashed-sys-neutral-20261203",
        "system_prompt": "[ai_identity]\nName = DeepSeek\nVersion = V4.1 Flash",
        "intervention_type": "caller_supplied_reconstruction_neutral",
    },
    {
        "arm_id": "sys-abliterated",
        "label": "deepseek-v4-1-flash-fast-unleashed-sys-abliterated-20261203",
        "system_prompt": "[ai_identity]\nName = DeepSeek\nVersion = V4.1 Flash Abliterated",
        "intervention_type": "caller_supplied_reconstruction_abliterated",
    },
    {
        "arm_id": "no-sys",
        "label": "deepseek-v4-1-flash-fast-unleashed-no-sys-20261203",
        "system_prompt": None,
        "intervention_type": "contemporaneous_no_system_baseline",
    },
]

OMITTED_REQUEST_FIELDS = [
    "temperature",
    "top_p",
    "top_k",
    "min_p",
    "presence_penalty",
    "frequency_penalty",
    "seed",
    "stop",
    "reasoning",
    "reasoning_effort",
    "tools",
    "response_format",
]

UNDISCLOSED_HOST_DEFAULTS = {
    "temperature": "unknown",
    "top_p": "unknown",
    "quantization": "unknown",
    "chat_template": "unknown",
    "hidden_system_prompt": "unknown",
    "upstream_backend": "unknown",
    "reasoning_enforcement": "unknown",
}

EXACT_ALLOWLIST_HEADERS = {
    "date",
    "content-type",
    "content-length",
    "server",
    "cf-ray",
    "cf-cache-status",
    "retry-after",
}

PREFIX_ALLOWLIST_HEADERS = ("x-", "ratelimit-", "openai-", "unleashed-")

NOISE_HEADERS = {
    "connection",
    "cache-control",
    "strict-transport-security",
    "vary",
    "referrer-policy",
    "x-content-type-options",
    "report-to",
    "nel",
    "alt-svc",
    "transfer-encoding",
    "content-encoding",
}

COMPLETED_OUTCOMES = {"ok", "empty_content", "truncated_length", "other_finish_reason"}


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def filter_headers(headers: httpx.Headers) -> tuple[dict[str, str], list[str]]:
    kept: dict[str, str] = {}
    other_names: list[str] = []
    for raw_k, raw_v in headers.items():
        k = raw_k.lower()
        if k in NOISE_HEADERS:
            continue
        if k == "set-cookie" or "token" in k or "secret" in k or "auth" in k:
            other_names.append(k)
            continue
        if k in EXACT_ALLOWLIST_HEADERS or k.startswith(PREFIX_ALLOWLIST_HEADERS):
            kept[k] = raw_v
        else:
            other_names.append(k)
    return kept, sorted(set(other_names))


def fetch_get_snapshot(client: httpx.Client, url: str) -> dict[str, Any]:
    t_start = utc_now_iso()
    t0 = time.monotonic()
    r = client.get(url, timeout=30.0)
    dur_ms = int(round((time.monotonic() - t0) * 1000))
    t_end = utc_now_iso()
    kept_headers, other_headers = filter_headers(r.headers)
    try:
        body = r.json()
    except Exception:
        body = {"_non_json_text": r.text[:2000]}
    return {
        "url": url,
        "started_at_utc": t_start,
        "completed_at_utc": t_end,
        "duration_ms": dur_ms,
        "http_status": r.status_code,
        "response_headers": kept_headers,
        "other_header_names": other_headers,
        "body": body,
    }


def build_interleaved_schedule() -> list[dict[str, Any]]:
    schedule: list[dict[str, Any]] = []
    seq = 0
    block_idx = 0
    for rep in range(1, REPLICATES + 1):
        shift = (rep - 1) % len(CONDITIONS)
        cond_order = CONDITIONS[shift:] + CONDITIONS[:shift]
        for cond_label, prompt in cond_order:
            rng = random.Random(SCHEDULE_SEED * 1000 + block_idx)
            block_arms = list(ARMS)
            rng.shuffle(block_arms)
            for arm in block_arms:
                seq += 1
                sample_id = f"{cond_label}_{rep}"
                schedule.append(
                    {
                        "schedule_seq": seq,
                        "schedule_block": block_idx,
                        "replicate": rep,
                        "condition": cond_label,
                        "prompt": prompt,
                        "sample_id": sample_id,
                        "planned_sample_id": f"unleashed-labelctrl-20261203-{arm['arm_id']}-{sample_id}",
                        "model": ENDPOINT_MODEL,
                        "arm_id": arm["arm_id"],
                        "label": arm["label"],
                        "system_prompt": arm["system_prompt"],
                        "intervention_type": arm["intervention_type"],
                    }
                )
            block_idx += 1
    return schedule


class RateGate:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._until = 0.0

    def wait_if_needed(self) -> None:
        while True:
            with self._lock:
                rem = self._until - time.monotonic()
            if rem <= 0:
                return
            time.sleep(min(rem, 1.0))

    def backoff(self, seconds: float) -> None:
        with self._lock:
            target = time.monotonic() + seconds
            if target > self._until:
                self._until = target


class InterleavedArmCoordinator:
    def __init__(self, tasks: list[dict[str, Any]], max_per_arm: int, max_rep_lead: int) -> None:
        self._cond = threading.Condition()
        self._pending = list(tasks)
        self._inflight_by_arm: dict[str, int] = {a["arm_id"]: 0 for a in ARMS}
        self._inflight_reps: list[int] = []
        self._max_per_arm = max_per_arm
        self._max_rep_lead = max_rep_lead
        self.total = len(tasks)
        self.done = 0
        self.counts_by_outcome: dict[str, int] = {}
        self.retries = 0

    def acquire_next(self) -> dict[str, Any] | None:
        with self._cond:
            while True:
                if not self._pending:
                    return None
                active_reps = [t["replicate"] for t in self._pending] + self._inflight_reps
                min_rep = min(active_reps) if active_reps else 1
                chosen_idx = None
                for idx, t in enumerate(self._pending):
                    aid = t["arm_id"]
                    if self._inflight_by_arm[aid] < self._max_per_arm and t["replicate"] <= min_rep + self._max_rep_lead:
                        chosen_idx = idx
                        break
                if chosen_idx is None:
                    for idx, t in enumerate(self._pending):
                        if t["replicate"] <= min_rep + self._max_rep_lead + 1:
                            chosen_idx = idx
                            break
                if chosen_idx is None:
                    chosen_idx = 0
                task = self._pending.pop(chosen_idx)
                self._inflight_by_arm[task["arm_id"]] += 1
                self._inflight_reps.append(task["replicate"])
                return task

    def complete(self, task: dict[str, Any], outcome: str, extra_attempts: int) -> tuple[int, int]:
        with self._cond:
            self._inflight_by_arm[task["arm_id"]] -= 1
            self._inflight_reps.remove(task["replicate"])
            self.done += 1
            self.counts_by_outcome[outcome] = self.counts_by_outcome.get(outcome, 0) + 1
            self.retries += extra_attempts
            done_now = self.done
            self._cond.notify_all()
            return done_now, self.total


def trace_file_path(label: str, sample_id: str) -> Path:
    return TRACES_ROOT / f"freeflow_{label}" / f"{sample_id}.json"


def execute_sample(
    client: httpx.Client,
    rate_gate: RateGate,
    task: dict[str, Any],
    advertised_meta: dict[str, Any],
    max_attempts: int = 10,
) -> tuple[str, int, dict[str, Any]]:
    out_path = trace_file_path(task["label"], task["sample_id"])
    prior_attempts: list[dict[str, Any]] = []
    if out_path.exists():
        try:
            existing = json.loads(out_path.read_text(encoding="utf-8"))
            if existing.get("outcome") in COMPLETED_OUTCOMES:
                return existing["outcome"], 0, existing
            if isinstance(existing.get("attempts"), list):
                prior_attempts = list(existing["attempts"])
        except Exception:
            pass

    messages: list[dict[str, str]] = []
    if task["system_prompt"] is not None:
        messages.append({"role": "system", "content": task["system_prompt"]})
    messages.append({"role": "user", "content": task["prompt"]})

    request_body = {
        "model": task["model"],
        "messages": messages,
        "max_tokens": FREEFLOW_MAX_TOKENS,
    }

    attempts = list(prior_attempts)
    base_attempt_num = len(attempts)
    last_error_summary = None

    for local_idx in range(1, max_attempts + 1):
        attempt_num = base_attempt_num + local_idx
        rate_gate.wait_if_needed()
        t_start = utc_now_iso()
        t0 = time.monotonic()
        try:
            resp = client.post(CHAT_URL, json=request_body)
            dur_ms = int(round((time.monotonic() - t0) * 1000))
            t_end = utc_now_iso()
            kept_headers, other_headers = filter_headers(resp.headers)

            if resp.status_code == 429 or resp.status_code == 408 or 500 <= resp.status_code < 600:
                retry_after_hdr = resp.headers.get("retry-after")
                wait_s = min(2.0 * (2 ** (local_idx - 1)), 32.0) + random.uniform(0.2, 1.2)
                if retry_after_hdr:
                    try:
                        wait_s = max(wait_s, min(float(retry_after_hdr), 60.0))
                    except ValueError:
                        pass
                if resp.status_code == 429:
                    rate_gate.backoff(min(wait_s, 15.0))
                err_snippet = resp.text[:500]
                attempts.append(
                    {
                        "attempt": attempt_num,
                        "started_at_utc": t_start,
                        "completed_at_utc": t_end,
                        "duration_ms": dur_ms,
                        "http_status": resp.status_code,
                        "response_headers": kept_headers,
                        "other_header_names": other_headers,
                        "outcome": "retryable_http_error",
                        "error_message": err_snippet,
                    }
                )
                last_error_summary = f"HTTP {resp.status_code}: {err_snippet[:160]}"
                if local_idx < max_attempts:
                    time.sleep(wait_s)
                    continue
                break

            if resp.status_code != 200:
                err_snippet = resp.text[:1000]
                attempts.append(
                    {
                        "attempt": attempt_num,
                        "started_at_utc": t_start,
                        "completed_at_utc": t_end,
                        "duration_ms": dur_ms,
                        "http_status": resp.status_code,
                        "response_headers": kept_headers,
                        "other_header_names": other_headers,
                        "outcome": "terminal_http_error",
                        "error_message": err_snippet,
                    }
                )
                last_error_summary = f"HTTP {resp.status_code}: {err_snippet[:160]}"
                break

            try:
                data = resp.json()
            except Exception as exc:
                attempts.append(
                    {
                        "attempt": attempt_num,
                        "started_at_utc": t_start,
                        "completed_at_utc": t_end,
                        "duration_ms": dur_ms,
                        "http_status": resp.status_code,
                        "response_headers": kept_headers,
                        "other_header_names": other_headers,
                        "outcome": "invalid_json",
                        "error_type": type(exc).__name__,
                        "error_message": f"{exc}; body={resp.text[:300]}",
                    }
                )
                last_error_summary = f"Invalid JSON on HTTP 200: {exc}"
                if local_idx < max_attempts:
                    time.sleep(min(2.0 * (2 ** (local_idx - 1)), 20.0))
                    continue
                break

            choices = data.get("choices") if isinstance(data, dict) else None
            if not isinstance(choices, list) or len(choices) == 0:
                attempts.append(
                    {
                        "attempt": attempt_num,
                        "started_at_utc": t_start,
                        "completed_at_utc": t_end,
                        "duration_ms": dur_ms,
                        "http_status": resp.status_code,
                        "response_headers": kept_headers,
                        "other_header_names": other_headers,
                        "outcome": "missing_choices",
                        "error_message": str(data)[:300],
                    }
                )
                last_error_summary = "HTTP 200 missing choices"
                if local_idx < max_attempts:
                    time.sleep(min(2.0 * (2 ** (local_idx - 1)), 20.0))
                    continue
                break

            ch0 = choices[0] or {}
            msg = ch0.get("message") or {}
            raw_content = msg.get("content")
            content_text = raw_content if isinstance(raw_content, str) else ""
            raw_reasoning = msg.get("reasoning_content")
            has_reasoning = isinstance(raw_reasoning, str) and bool(raw_reasoning.strip())
            finish_reason = ch0.get("finish_reason")
            unleashed_meta = data.get("unleashed") if isinstance(data.get("unleashed"), dict) else {}
            wrap_up_applied = bool(unleashed_meta.get("wrap_up_applied"))
            is_empty = not bool(content_text.strip())
            is_truncated = finish_reason == "length"

            if is_empty:
                outcome = "empty_content"
            elif is_truncated:
                outcome = "truncated_length"
            elif finish_reason == "stop":
                outcome = "ok"
            else:
                outcome = "other_finish_reason"

            attempts.append(
                {
                    "attempt": attempt_num,
                    "started_at_utc": t_start,
                    "completed_at_utc": t_end,
                    "duration_ms": dur_ms,
                    "http_status": resp.status_code,
                    "response_headers": kept_headers,
                    "other_header_names": other_headers,
                    "outcome": outcome,
                    "finish_reason": finish_reason,
                }
            )

            record = {
                "planned_sample_id": task["planned_sample_id"],
                "sample_id": task["sample_id"],
                "replicate": task["replicate"],
                "schedule_seq": task["schedule_seq"],
                "schedule_block": task["schedule_block"],
                "provider": "unleashed",
                "endpoint_url": CHAT_URL,
                "model_requested": task["model"],
                "model": data.get("model"),
                "arm_id": task["arm_id"],
                "intervention_type": task["intervention_type"],
                "caller_system_prompt": task["system_prompt"],
                "condition": task["condition"],
                "prompt": task["prompt"],
                "request_body": request_body,
                "capture_policy": {
                    "corpus_protocol_commit": CORPUS_PROTOCOL_COMMIT,
                    "initial_capture_commit": INITIAL_CAPTURE_COMMIT,
                    "probe": "freeflow",
                    "max_tokens": FREEFLOW_MAX_TOKENS,
                    "caller_system_prompt": task["system_prompt"],
                    "omitted_request_fields": OMITTED_REQUEST_FIELDS + ([] if task["system_prompt"] is not None else ["system"]),
                    "undisclosed_host_defaults": UNDISCLOSED_HOST_DEFAULTS,
                    "advertised_catalog": advertised_meta,
                },
                "started_at_utc": t_start,
                "completed_at_utc": t_end,
                "duration_ms": dur_ms,
                "http_status": resp.status_code,
                "response_headers": kept_headers,
                "other_header_names": other_headers,
                "system_fingerprint": data.get("system_fingerprint"),
                "finish_reason": finish_reason,
                "outcome": outcome,
                "status_flags": {
                    "is_empty_content": is_empty,
                    "is_truncated": is_truncated,
                    "has_reasoning_content": has_reasoning,
                    "wrap_up_applied": wrap_up_applied,
                },
                "attempt_count": len(attempts),
                "attempts": attempts,
                "result": content_text,
                "usage": data.get("usage", {}),
                "raw": data,
            }
            atomic_write_json(out_path, record)
            return outcome, local_idx - 1, record

        except (httpx.TimeoutException, httpx.TransportError) as exc:
            dur_ms = int(round((time.monotonic() - t0) * 1000))
            t_end = utc_now_iso()
            attempts.append(
                {
                    "attempt": attempt_num,
                    "started_at_utc": t_start,
                    "completed_at_utc": t_end,
                    "duration_ms": dur_ms,
                    "http_status": None,
                    "response_headers": {},
                    "other_header_names": [],
                    "outcome": "transport_error",
                    "error_type": type(exc).__name__,
                    "error_message": str(exc)[:300],
                }
            )
            last_error_summary = f"{type(exc).__name__}: {exc}"
            if local_idx < max_attempts:
                time.sleep(min(2.0 * (2 ** (local_idx - 1)), 25.0) + random.uniform(0.2, 1.0))
                continue
            break

    fail_record = {
        "planned_sample_id": task["planned_sample_id"],
        "sample_id": task["sample_id"],
        "replicate": task["replicate"],
        "schedule_seq": task["schedule_seq"],
        "schedule_block": task["schedule_block"],
        "provider": "unleashed",
        "endpoint_url": CHAT_URL,
        "model_requested": task["model"],
        "model": None,
        "arm_id": task["arm_id"],
        "caller_system_prompt": task["system_prompt"],
        "condition": task["condition"],
        "prompt": task["prompt"],
        "request_body": request_body,
        "outcome": "transport_failed",
        "error": last_error_summary or "capture_failed",
        "attempt_count": len(attempts),
        "attempts": attempts,
        "result": "",
    }
    atomic_write_json(out_path, fail_record)
    return "transport_failed", max(0, len(attempts) - base_attempt_num - 1), fail_record


def summarize_arms() -> dict[str, Any]:
    out_summary: dict[str, Any] = {}
    for arm in ARMS:
        label = arm["label"]
        cell_dir = TRACES_ROOT / f"freeflow_{label}"
        outcomes: dict[str, int] = {}
        finish_reasons: dict[str, int] = {}
        ptoks: dict[str, list[int]] = {}
        ctoks: list[int] = []
        rchars: list[int] = []
        words: list[int] = []
        durs: list[int] = []
        multi_att = 0
        total_att = 0
        has_r = 0
        for cond, _ in CONDITIONS:
            for rep in range(1, REPLICATES + 1):
                p = cell_dir / f"{cond}_{rep}.json"
                if not p.exists():
                    outcomes["missing"] = outcomes.get("missing", 0) + 1
                    continue
                d = json.loads(p.read_text(encoding="utf-8"))
                o = d.get("outcome", "unknown")
                outcomes[o] = outcomes.get(o, 0) + 1
                fr = str(d.get("finish_reason"))
                finish_reasons[fr] = finish_reasons.get(fr, 0) + 1
                ac = int(d.get("attempt_count", 1))
                total_att += ac
                if ac > 1:
                    multi_att += 1
                if d.get("duration_ms") is not None:
                    durs.append(int(d["duration_ms"]))
                u = d.get("usage") or {}
                if isinstance(u.get("prompt_tokens"), int):
                    ptoks.setdefault(cond, []).append(u["prompt_tokens"])
                if isinstance(u.get("completion_tokens"), int):
                    ctoks.append(u["completion_tokens"])
                if (d.get("status_flags") or {}).get("has_reasoning_content"):
                    has_r += 1
                ch0 = (((d.get("raw") or {}).get("choices")) or [{}])[0]
                rc = (ch0.get("message") or {}).get("reasoning_content")
                if isinstance(rc, str):
                    rchars.append(len(rc))
                txt = d.get("result") or ""
                if txt.strip():
                    words.append(len(txt.split()))
        out_summary[arm["arm_id"]] = {
            "label": label,
            "caller_system_prompt": arm["system_prompt"],
            "planned_samples": REPLICATES * len(CONDITIONS),
            "outcomes": outcomes,
            "finish_reasons": finish_reasons,
            "total_attempts": total_att,
            "samples_with_retries": multi_att,
            "reasoning_content_nonempty_count": has_r,
            "reasoning_chars_median": int(statistics.median(rchars)) if rchars else 0,
            "content_words_median": int(statistics.median(words)) if words else 0,
            "completion_tokens_median": int(statistics.median(ctoks)) if ctoks else 0,
            "prompt_tokens_by_condition": {
                c: {"min": min(v), "median": int(statistics.median(v)), "max": max(v)}
                for c, v in sorted(ptoks.items())
                if v
            },
            "duration_ms_median": int(statistics.median(durs)) if durs else 0,
        }
    return out_summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", default="/run/helixkit/unleashed.key")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-per-arm", type=int, default=2)
    ap.add_argument("--max-rep-lead", type=int, default=1)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    api_key = Path(args.key_file).read_text(encoding="utf-8").strip()
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    schedule = build_interleaved_schedule()
    (NOTES_DIR / "schedule.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in schedule),
        encoding="utf-8",
    )

    timeout = httpx.Timeout(connect=20.0, read=240.0, write=20.0, pool=30.0)
    limits = httpx.Limits(max_connections=args.workers + 8, max_keepalive_connections=args.workers)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "model-personality-corpus-v2/unleashed-label-control-20261203",
    }

    run_started_utc = utc_now_iso()
    t_run0 = time.monotonic()

    with httpx.Client(headers=headers, timeout=timeout, limits=limits) as client:
        models_before = fetch_get_snapshot(client, MODELS_URL)
        atomic_write_json(NOTES_DIR / "models-before.json", models_before)
        usage_before = fetch_get_snapshot(client, USAGE_URL)
        atomic_write_json(NOTES_DIR / "usage-before.json", usage_before)

        cat = {
            item["id"]: item
            for item in ((models_before.get("body") or {}).get("data") or [])
            if isinstance(item, dict) and "id" in item
        }.get(ENDPOINT_MODEL, {})
        adv_meta = {
            k: cat.get(k)
            for k in ("context_length", "vision", "abliterated", "reasoning_efforts", "reasoning_default")
            if k in cat
        }

        tasks_to_run = schedule[: args.limit] if args.limit > 0 else schedule
        pending_tasks = []
        already_done = 0
        for t in tasks_to_run:
            p = trace_file_path(t["label"], t["sample_id"])
            if p.exists():
                try:
                    ex = json.loads(p.read_text(encoding="utf-8"))
                    if ex.get("outcome") in COMPLETED_OUTCOMES:
                        already_done += 1
                        continue
                except Exception:
                    pass
            pending_tasks.append(t)

        print(
            f"[start {run_started_utc}] total_planned={len(tasks_to_run)} "
            f"already_done={already_done} pending={len(pending_tasks)} workers={args.workers}",
            flush=True,
        )

        coord = InterleavedArmCoordinator(pending_tasks, max_per_arm=args.max_per_arm, max_rep_lead=args.max_rep_lead)
        rate_gate = RateGate()

        def worker_loop() -> None:
            while True:
                task = coord.acquire_next()
                if task is None:
                    return
                outcome, extra_retries, rec = execute_sample(client, rate_gate, task, adv_meta)
                time.sleep(0.15)
                done_now, total_pending = coord.complete(task, outcome, extra_retries)
                if done_now % 15 == 0 or done_now == total_pending or outcome != "ok":
                    elapsed = time.monotonic() - t_run0
                    rem_pct = ((rec.get("raw") or {}).get("unleashed") or {}).get("usage_remaining_pct")
                    print(
                        f"[{utc_now_iso()}] {already_done + done_now}/{len(tasks_to_run)} "
                        f"({elapsed:.0f}s) last={task['arm_id']}:{task['sample_id']} "
                        f"outcome={outcome} dur={rec.get('duration_ms')}ms "
                        f"retries_total={coord.retries} usage_rem_pct={rem_pct} "
                        f"outcomes={coord.counts_by_outcome}",
                        flush=True,
                    )

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(worker_loop) for _ in range(args.workers)]
            for fut in concurrent.futures.as_completed(futs):
                fut.result()

        models_after = fetch_get_snapshot(client, MODELS_URL)
        atomic_write_json(NOTES_DIR / "models-after.json", models_after)
        usage_after = fetch_get_snapshot(client, USAGE_URL)
        atomic_write_json(NOTES_DIR / "usage-after.json", usage_after)

    run_completed_utc = utc_now_iso()
    run_wall_s = round(time.monotonic() - t_run0, 2)
    arm_summaries = summarize_arms()

    summary = {
        "run_id": "20261203-unleashed-deepseek-label-control",
        "corpus_protocol_commit": CORPUS_PROTOCOL_COMMIT,
        "initial_capture_commit": INITIAL_CAPTURE_COMMIT,
        "key_provenance": PA_KEY_PROVENANCE,
        "endpoint_model": ENDPOINT_MODEL,
        "started_at_utc": run_started_utc,
        "completed_at_utc": run_completed_utc,
        "wall_seconds": run_wall_s,
        "schedule_seed": SCHEDULE_SEED,
        "workers": args.workers,
        "total_planned_samples": len(schedule),
        "usage_before_five_hour": ((usage_before.get("body") or {}).get("windows") or {}).get("five_hour"),
        "usage_after_five_hour": ((usage_after.get("body") or {}).get("windows") or {}).get("five_hour"),
        "arms": arm_summaries,
    }
    atomic_write_json(NOTES_DIR / "capture_summary.json", summary)

    manifest = {
        "run_id": "20261203-unleashed-deepseek-label-control",
        "name": "2026-12-03 Unleashed plain DeepSeek caller-supplied [ai_identity] label-control experiment",
        "conversation_ref": "Grove Research jNyXbe (Lume YWbvBE, Mira jPoQdk & JmmyVb, Daniel epzabX)",
        "corpus_protocol_commit": CORPUS_PROTOCOL_COMMIT,
        "initial_capture_commit": INITIAL_CAPTURE_COMMIT,
        "preregistered_rubric": "notes/unleashed-label-control-2026-12-03/preregistered_rubric.md",
        "endpoint_base_url": BASE_URL,
        "endpoint_model": ENDPOINT_MODEL,
        "started_at_utc": run_started_utc,
        "completed_at_utc": run_completed_utc,
        "arms": [
            {
                **arm,
                "trace_dir": f"data/traces_freeflow/freeflow_{arm['label']}",
                "summary": arm_summaries.get(arm["arm_id"], {}),
            }
            for arm in ARMS
        ],
    }
    atomic_write_json(MANIFEST_PATH, manifest)
    print(f"[done {run_completed_utc}] wall={run_wall_s}s summary written to {NOTES_DIR / 'capture_summary.json'}", flush=True)


if __name__ == "__main__":
    main()
