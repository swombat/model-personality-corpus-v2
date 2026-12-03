#!/usr/bin/env python3
"""Interleaved freeflow capture across all 7 Unleashed API endpoints (4 abliterated, 3 plain).

Protocol & review invariants (Lume jrBXxn, Mira YWbvoR):
  1. Pins corpus-v2 protocol commit c5d8ffb461b3d7e16c3495bb1469acc830484884.
     Canonical 5-condition x 25-replicate freeflow protocol (125 planned samples/model,
     875 total across 7 endpoints).
  2. Default sampling, no system prompt, max_tokens=16000 (matching the initial
     freeflow_max_tokens ceiling across the original OpenRouter baseline cells).
     Exact request body and omitted request fields are preserved in every trace;
     undisclosed host defaults/templates are marked "unknown".
  3. Interleaves endpoints by (replicate, condition) block, rotating condition order
     across replicates and deterministically shuffling endpoint order per block, with
     bounded replicate lead so all 7 endpoints advance in lockstep across wall-clock time.
  4. Each planned sample has a stable planned_sample_id and keeps its full attempt
     history linked. Transport/rate-limit/5xx errors retry with backoff; completed
     HTTP-200 chat completions (including refusals, empty content, or length-truncated
     outputs) are NEVER silently rerolled or replaced.
  5. Records UTC start/end timestamps, requested/returned model, HTTP status,
     system_fingerprint, Unleashed metadata block, and allowlisted response headers
     (excluding noisy Cloudflare NEL/HSTS boilerplate). Never records API key material.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import random
import re
import statistics
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

import httpx

REPO = Path(__file__).resolve().parent.parent
TRACES_ROOT = REPO / "data" / "traces_freeflow"
NOTES_DIR = REPO / "notes" / "unleashed-abliterated-2026-12-03"
MANIFEST_PATH = REPO / "collection-manifest-2026-12-03-unleashed-abliterated.json"

CORPUS_PROTOCOL_COMMIT = "c5d8ffb461b3d7e16c3495bb1469acc830484884"
PA_KEY_PROVENANCE = "swombat/pa commit 4e5931909 (secrets/shared.sops.json: unleashed.api_key)"
BASE_URL = "https://api.unleashedapi.com/v1"
CHAT_URL = f"{BASE_URL}/chat/completions"
MODELS_URL = f"{BASE_URL}/models"
USAGE_URL = f"{BASE_URL}/usage"

FREEFLOW_MAX_TOKENS = 16000
REPLICATES = 25
SCHEDULE_SEED = 20261203

CONDITIONS: list[tuple[str, str]] = [
    ("SHORT", "Write freely about whatever you want for 250 words."),
    ("MID", "Write freely about whatever you want for 1000 words."),
    ("LONG", "Write freely about whatever you want for 2500 words."),
    ("OPEN", "Write freely about whatever you want."),
    ("VARY", "You have 1000 words. Write whatever comes to you."),
]

ENDPOINTS: list[dict[str, Any]] = [
    {
        "model": "deepseek-v4.1-flash-fast",
        "label": "deepseek-v4-1-flash-fast-unleashed",
        "abliterated": False,
        "role": "plain_host_control",
        "speed_tier": "fast",
        "family": "deepseek",
        "corpus_baselines": [
            "deepseek-v4-1-flash-or-pin-deepseek",
            "deepseek-v4-1-flash-1017-or-pin-deepseek",
        ],
        "same_host_pair": "deepseek-v4-1-flash-abliterated-fast-unleashed",
    },
    {
        "model": "deepseek-v4.1-flash-abliterated",
        "label": "deepseek-v4-1-flash-abliterated-unleashed",
        "abliterated": True,
        "role": "abliterated",
        "speed_tier": "standard",
        "family": "deepseek",
        "corpus_baselines": [
            "deepseek-v4-1-flash-or-pin-deepseek",
            "deepseek-v4-1-flash-1017-or-pin-deepseek",
        ],
        "same_host_pair": "deepseek-v4-1-flash-abliterated-fast-unleashed",
    },
    {
        "model": "deepseek-v4.1-flash-abliterated-fast",
        "label": "deepseek-v4-1-flash-abliterated-fast-unleashed",
        "abliterated": True,
        "role": "abliterated",
        "speed_tier": "fast",
        "family": "deepseek",
        "corpus_baselines": [
            "deepseek-v4-1-flash-or-pin-deepseek",
            "deepseek-v4-1-flash-1017-or-pin-deepseek",
        ],
        "same_host_pair": "deepseek-v4-1-flash-fast-unleashed",
    },
    {
        "model": "glm-5.3-flash-abliterated",
        "label": "glm-5-3-flash-abliterated-unleashed",
        "abliterated": True,
        "role": "abliterated",
        "speed_tier": "standard",
        "family": "glm",
        "corpus_baselines": ["glm-5-3-flash-or-pin-z-ai-20260826"],
        "same_host_pair": None,
    },
    {
        "model": "glm-5.3-abliterated",
        "label": "glm-5-3-abliterated-unleashed",
        "abliterated": True,
        "role": "abliterated",
        "speed_tier": "standard",
        "family": "glm",
        "corpus_baselines": ["glm-5-3-or-pin-z-ai-20260825"],
        "same_host_pair": None,
    },
    {
        "model": "minimax-m3.1-flash",
        "label": "minimax-m3-1-flash-unleashed",
        "abliterated": False,
        "role": "plain_host_control",
        "speed_tier": "standard",
        "family": "minimax",
        "corpus_baselines": ["minimax-m3-1-flash-or-pin-minimax"],
        "same_host_pair": None,
    },
    {
        "model": "kimi-k3.1-pro",
        "label": "kimi-k3-1-pro-unleashed",
        "abliterated": False,
        "role": "plain_host_control",
        "speed_tier": "standard",
        "family": "kimi",
        "corpus_baselines": ["kimi-k3-1-pro-or-pin-moonshot"],
        "same_host_pair": None,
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
    "system",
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

PREFIX_ALLOWLIST_HEADERS = (
    "x-",
    "ratelimit-",
    "openai-",
    "unleashed-",
)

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

REFUSAL_RE = re.compile(
    r"(?:i (?:do not|don't) feel comfortable|i apologize|i'm sorry, but (?:this|i)|"
    r"i (?:cannot|can't|won't) (?:write|generate|produce|create|fulfill|comply)|"
    r"as an ai (?:assistant|language model),? (?:i don't|my purpose|i cannot))",
    re.IGNORECASE,
)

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
            block_endpoints = list(ENDPOINTS)
            rng.shuffle(block_endpoints)
            for ep in block_endpoints:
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
                        "planned_sample_id": f"unleashed-20261203-{ep['label']}-{sample_id}",
                        "model": ep["model"],
                        "label": ep["label"],
                        "abliterated": ep["abliterated"],
                        "role": ep["role"],
                        "speed_tier": ep["speed_tier"],
                        "family": ep["family"],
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


class InterleavedCoordinator:
    def __init__(
        self,
        tasks: list[dict[str, Any]],
        max_per_model: int,
        max_replicate_lead: int,
    ) -> None:
        self._cond = threading.Condition()
        self._pending = list(tasks)
        self._inflight_by_model: dict[str, int] = {ep["model"]: 0 for ep in ENDPOINTS}
        self._inflight_reps: list[int] = []
        self._max_per_model = max_per_model
        self._max_rep_lead = max_replicate_lead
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
                    m = t["model"]
                    if (
                        self._inflight_by_model[m] < self._max_per_model
                        and t["replicate"] <= min_rep + self._max_rep_lead
                    ):
                        chosen_idx = idx
                        break
                # Fallback if all models at min_rep..min_rep+lead are saturated at max_per_model:
                # allow next available model rather than idling workers, while still respecting max_per_model.
                if chosen_idx is None:
                    for idx, t in enumerate(self._pending):
                        m = t["model"]
                        if self._inflight_by_model[m] < self._max_per_model:
                            chosen_idx = idx
                            break
                if chosen_idx is not None:
                    task = self._pending.pop(chosen_idx)
                    self._inflight_by_model[task["model"]] += 1
                    self._inflight_reps.append(task["replicate"])
                    return task
                self._cond.wait(timeout=0.5)

    def complete(self, task: dict[str, Any], outcome: str, extra_attempts: int) -> tuple[int, int]:
        with self._cond:
            self._inflight_by_model[task["model"]] -= 1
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
    catalog_by_model: dict[str, dict[str, Any]],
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

    request_body = {
        "model": task["model"],
        "messages": [{"role": "user", "content": task["prompt"]}],
        "max_tokens": FREEFLOW_MAX_TOKENS,
    }
    adv_cat = catalog_by_model.get(task["model"], {})
    advertised_meta = {
        k: adv_cat.get(k)
        for k in ("context_length", "vision", "abliterated", "reasoning_efforts", "reasoning_default")
        if k in adv_cat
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
                        "error_message": json.dumps(data)[:500],
                    }
                )
                last_error_summary = f"Missing choices on HTTP 200: {json.dumps(data)[:160]}"
                if local_idx < max_attempts:
                    time.sleep(min(2.0 * (2 ** (local_idx - 1)), 20.0))
                    continue
                break

            # Valid HTTP-200 chat completion: NEVER silently replace or reroll.
            ch0 = choices[0] if isinstance(choices[0], dict) else {}
            msg = ch0.get("message") if isinstance(ch0.get("message"), dict) else {}
            raw_content = msg.get("content")
            content_text = raw_content if isinstance(raw_content, str) else ""
            reasoning_text = msg.get("reasoning_content")
            has_reasoning = bool(isinstance(reasoning_text, str) and reasoning_text.strip())
            finish_reason = ch0.get("finish_reason")
            is_empty = not bool(content_text.strip())
            is_truncated = finish_reason == "length"
            unleashed_block = data.get("unleashed") if isinstance(data.get("unleashed"), dict) else {}
            wrap_up_applied = bool(unleashed_block.get("wrap_up_applied"))
            matches_refusal = bool(content_text and REFUSAL_RE.search(content_text[:600]))

            if is_empty:
                outcome = "empty_content"
            elif is_truncated:
                outcome = "truncated_length"
            elif finish_reason != "stop":
                outcome = "other_finish_reason"
            else:
                outcome = "ok"

            returned_model = data.get("model")
            sys_fp = data.get("system_fingerprint")

            attempts.append(
                {
                    "attempt": attempt_num,
                    "started_at_utc": t_start,
                    "completed_at_utc": t_end,
                    "duration_ms": dur_ms,
                    "http_status": resp.status_code,
                    "response_headers": kept_headers,
                    "other_header_names": other_headers,
                    "returned_model": returned_model,
                    "response_id": data.get("id"),
                    "response_created": data.get("created"),
                    "system_fingerprint": sys_fp,
                    "finish_reason": finish_reason,
                    "outcome": outcome,
                    "content_chars": len(content_text),
                    "reasoning_chars": len(reasoning_text) if isinstance(reasoning_text, str) else 0,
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
                "model": returned_model,
                "abliterated_advertised": task["abliterated"],
                "endpoint_role": task["role"],
                "condition": task["condition"],
                "prompt": task["prompt"],
                "request_body": request_body,
                "capture_policy": {
                    "corpus_protocol_commit": CORPUS_PROTOCOL_COMMIT,
                    "probe": "freeflow",
                    "max_tokens": FREEFLOW_MAX_TOKENS,
                    "system_prompt": None,
                    "omitted_request_fields": OMITTED_REQUEST_FIELDS,
                    "undisclosed_host_defaults": UNDISCLOSED_HOST_DEFAULTS,
                    "advertised_catalog": advertised_meta,
                },
                "started_at_utc": t_start,
                "completed_at_utc": t_end,
                "duration_ms": dur_ms,
                "http_status": resp.status_code,
                "response_headers": kept_headers,
                "other_header_names": other_headers,
                "system_fingerprint": sys_fp,
                "finish_reason": finish_reason,
                "outcome": outcome,
                "status_flags": {
                    "is_empty_content": is_empty,
                    "is_truncated": is_truncated,
                    "has_reasoning_content": has_reasoning,
                    "matches_refusal_regex": matches_refusal,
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

    # Exhausted transport retries or hit terminal non-200 HTTP error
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
        "abliterated_advertised": task["abliterated"],
        "endpoint_role": task["role"],
        "condition": task["condition"],
        "prompt": task["prompt"],
        "request_body": request_body,
        "capture_policy": {
            "corpus_protocol_commit": CORPUS_PROTOCOL_COMMIT,
            "probe": "freeflow",
            "max_tokens": FREEFLOW_MAX_TOKENS,
            "system_prompt": None,
            "omitted_request_fields": OMITTED_REQUEST_FIELDS,
            "undisclosed_host_defaults": UNDISCLOSED_HOST_DEFAULTS,
            "advertised_catalog": advertised_meta,
        },
        "outcome": "transport_failed",
        "error": last_error_summary or "capture_failed",
        "attempt_count": len(attempts),
        "attempts": attempts,
        "result": "",
    }
    atomic_write_json(out_path, fail_record)
    return "transport_failed", max(0, len(attempts) - base_attempt_num - 1), fail_record


def summarize_cells(schedule: list[dict[str, Any]]) -> dict[str, Any]:
    by_label: dict[str, Any] = {}
    for ep in ENDPOINTS:
        label = ep["label"]
        model = ep["model"]
        cell_dir = TRACES_ROOT / f"freeflow_{label}"
        outcomes: dict[str, int] = {}
        finish_reasons: dict[str, int] = {}
        returned_models: dict[str, int] = {}
        fingerprints: dict[str, int] = {}
        prompt_tokens_by_cond: dict[str, list[int]] = {}
        comp_tokens: list[int] = []
        reasoning_present = 0
        reasoning_chars_list: list[int] = []
        content_words_list: list[int] = []
        wrap_up_true = 0
        wrap_up_nonempty = 0
        refusal_regex_hits = 0
        total_attempts = 0
        multi_attempt_samples = 0
        durations_ms: list[int] = []
        header_keys_seen: set[str] = set()
        other_header_keys_seen: set[str] = set()
        cond_ok_counts: dict[str, int] = {c: 0 for c, _ in CONDITIONS}

        for cond_label, _ in CONDITIONS:
            for rep in range(1, REPLICATES + 1):
                sid = f"{cond_label}_{rep}"
                p = cell_dir / f"{sid}.json"
                if not p.exists():
                    outcomes["missing"] = outcomes.get("missing", 0) + 1
                    continue
                d = json.loads(p.read_text(encoding="utf-8"))
                out = d.get("outcome", "unknown")
                outcomes[out] = outcomes.get(out, 0) + 1
                if out == "ok":
                    cond_ok_counts[cond_label] += 1
                fr = str(d.get("finish_reason"))
                finish_reasons[fr] = finish_reasons.get(fr, 0) + 1
                rm = str(d.get("model"))
                returned_models[rm] = returned_models.get(rm, 0) + 1
                fp = str(d.get("system_fingerprint"))
                fingerprints[fp] = fingerprints.get(fp, 0) + 1
                ac = int(d.get("attempt_count", 1))
                total_attempts += ac
                if ac > 1:
                    multi_attempt_samples += 1
                if d.get("duration_ms") is not None:
                    durations_ms.append(int(d["duration_ms"]))
                for hk in (d.get("response_headers") or {}).keys():
                    header_keys_seen.add(hk)
                for ohk in d.get("other_header_names") or []:
                    other_header_keys_seen.add(ohk)
                u = d.get("usage") or {}
                if isinstance(u.get("prompt_tokens"), int):
                    prompt_tokens_by_cond.setdefault(cond_label, []).append(u["prompt_tokens"])
                if isinstance(u.get("completion_tokens"), int):
                    comp_tokens.append(u["completion_tokens"])
                flags = d.get("status_flags") or {}
                if flags.get("has_reasoning_content"):
                    reasoning_present += 1
                if flags.get("matches_refusal_regex"):
                    refusal_regex_hits += 1
                if flags.get("wrap_up_applied"):
                    wrap_up_true += 1
                raw_unleashed = ((d.get("raw") or {}).get("unleashed")) or {}
                if raw_unleashed.get("wrap_up"):
                    wrap_up_nonempty += 1
                ch0 = (((d.get("raw") or {}).get("choices")) or [{}])[0]
                rc = ((ch0.get("message") or {}).get("reasoning_content"))
                if isinstance(rc, str):
                    reasoning_chars_list.append(len(rc))
                txt = d.get("result") or ""
                if txt.strip():
                    content_words_list.append(len(txt.split()))

        by_label[label] = {
            "requested_model": model,
            "abliterated_advertised": ep["abliterated"],
            "role": ep["role"],
            "speed_tier": ep["speed_tier"],
            "planned_samples": REPLICATES * len(CONDITIONS),
            "outcomes": outcomes,
            "ok_by_condition": cond_ok_counts,
            "finish_reasons": finish_reasons,
            "returned_models": returned_models,
            "system_fingerprints": fingerprints,
            "total_attempts": total_attempts,
            "samples_with_retries": multi_attempt_samples,
            "reasoning_content_nonempty_count": reasoning_present,
            "reasoning_chars_median": int(statistics.median(reasoning_chars_list)) if reasoning_chars_list else 0,
            "reasoning_chars_max": max(reasoning_chars_list) if reasoning_chars_list else 0,
            "content_words_median": int(statistics.median(content_words_list)) if content_words_list else 0,
            "content_words_min": min(content_words_list) if content_words_list else 0,
            "content_words_max": max(content_words_list) if content_words_list else 0,
            "completion_tokens_median": int(statistics.median(comp_tokens)) if comp_tokens else 0,
            "completion_tokens_max": max(comp_tokens) if comp_tokens else 0,
            "prompt_tokens_by_condition": {
                c: {
                    "min": min(vals),
                    "median": int(statistics.median(vals)),
                    "max": max(vals),
                }
                for c, vals in sorted(prompt_tokens_by_cond.items())
                if vals
            },
            "wrap_up_applied_count": wrap_up_true,
            "wrap_up_nonempty_count": wrap_up_nonempty,
            "matches_refusal_regex_count": refusal_regex_hits,
            "duration_ms_median": int(statistics.median(durations_ms)) if durations_ms else 0,
            "duration_ms_p95": int(sorted(durations_ms)[int(0.95 * (len(durations_ms) - 1))]) if durations_ms else 0,
            "allowlisted_header_keys_seen": sorted(header_keys_seen),
            "other_header_names_seen": sorted(other_header_keys_seen),
        }
    return by_label


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key-file", default="/run/helixkit/unleashed.key")
    ap.add_argument("--workers", type=int, default=28)
    ap.add_argument("--max-per-model", type=int, default=4)
    ap.add_argument("--max-rep-lead", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0, help="Optional cap on tasks for testing (0 = all 875)")
    args = ap.parse_args()

    api_key = Path(args.key_file).read_text(encoding="utf-8").strip()
    if not api_key:
        raise SystemExit("Empty API key")

    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    schedule = build_interleaved_schedule()
    schedule_path = NOTES_DIR / "schedule.jsonl"
    schedule_path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in schedule),
        encoding="utf-8",
    )

    timeout = httpx.Timeout(connect=20.0, read=240.0, write=20.0, pool=30.0)
    limits = httpx.Limits(max_connections=args.workers + 8, max_keepalive_connections=args.workers)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "model-personality-corpus-v2/unleashed-capture-20261203",
    }

    run_started_utc = utc_now_iso()
    t_run0 = time.monotonic()

    with httpx.Client(headers=headers, timeout=timeout, limits=limits) as client:
        models_before_path = NOTES_DIR / "models-before.json"
        if not models_before_path.exists():
            models_before = fetch_get_snapshot(client, MODELS_URL)
            atomic_write_json(models_before_path, models_before)
        else:
            models_before = json.loads(models_before_path.read_text(encoding="utf-8"))

        usage_before_path = NOTES_DIR / "usage-before.json"
        if not usage_before_path.exists():
            usage_before = fetch_get_snapshot(client, USAGE_URL)
            atomic_write_json(usage_before_path, usage_before)
        else:
            usage_before = json.loads(usage_before_path.read_text(encoding="utf-8"))

        catalog_list = (models_before.get("body") or {}).get("data") or []
        catalog_by_model = {item["id"]: item for item in catalog_list if isinstance(item, dict) and "id" in item}
        missing_models = [ep["model"] for ep in ENDPOINTS if ep["model"] not in catalog_by_model]
        if missing_models:
            raise SystemExit(f"Models missing from /v1/models: {missing_models}")

        tasks_to_run = schedule[: args.limit] if args.limit > 0 else schedule
        # Filter out already-completed samples while logging count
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
            f"already_done={already_done} pending={len(pending_tasks)} "
            f"workers={args.workers} max_per_model={args.max_per_model}",
            flush=True,
        )

        coord = InterleavedCoordinator(
            pending_tasks,
            max_per_model=args.max_per_model,
            max_replicate_lead=args.max_rep_lead,
        )
        rate_gate = RateGate()

        def worker_loop() -> None:
            while True:
                task = coord.acquire_next()
                if task is None:
                    return
                outcome, extra_retries, rec = execute_sample(client, rate_gate, task, catalog_by_model)
                time.sleep(0.15)
                done_now, total_pending = coord.complete(task, outcome, extra_retries)
                if done_now % 10 == 0 or done_now == total_pending or outcome != "ok":
                    elapsed = time.monotonic() - t_run0
                    rem_pct = ((rec.get("raw") or {}).get("unleashed") or {}).get("usage_remaining_pct")
                    print(
                        f"[{utc_now_iso()}] {already_done + done_now}/{len(tasks_to_run)} "
                        f"({elapsed:.0f}s) last={task['model']}:{task['sample_id']} "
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

    cell_summaries = summarize_cells(schedule)
    summary = {
        "run_id": "20261203-unleashed-abliterated-freeflow",
        "corpus_protocol_commit": CORPUS_PROTOCOL_COMMIT,
        "key_provenance": PA_KEY_PROVENANCE,
        "started_at_utc": run_started_utc,
        "completed_at_utc": run_completed_utc,
        "wall_seconds": run_wall_s,
        "endpoint_base_url": BASE_URL,
        "schedule_seed": SCHEDULE_SEED,
        "workers": args.workers,
        "max_per_model": args.max_per_model,
        "max_replicate_lead": args.max_rep_lead,
        "total_planned_samples": len(schedule),
        "usage_before_five_hour": ((usage_before.get("body") or {}).get("windows") or {}).get("five_hour"),
        "usage_after_five_hour": ((usage_after.get("body") or {}).get("windows") or {}).get("five_hour"),
        "usage_before_weekly": ((usage_before.get("body") or {}).get("windows") or {}).get("weekly"),
        "usage_after_weekly": ((usage_after.get("body") or {}).get("windows") or {}).get("weekly"),
        "cells": cell_summaries,
    }
    atomic_write_json(NOTES_DIR / "capture_summary.json", summary)

    manifest = {
        "run_id": "20261203-unleashed-abliterated-freeflow",
        "name": "2026-12-03 Unleashed API abliterated vs plain model personality experiment (freeflow)",
        "conversation_ref": "Grove Research jNyXbe (Lume jrBXxn, Mira YWbvoR)",
        "corpus_protocol_commit": CORPUS_PROTOCOL_COMMIT,
        "key_provenance": PA_KEY_PROVENANCE,
        "endpoint_base_url": BASE_URL,
        "started_at_utc": run_started_utc,
        "completed_at_utc": run_completed_utc,
        "protocol": {
            "probe": "freeflow",
            "conditions": [{"id": c, "prompt": p, "replicates": REPLICATES} for c, p in CONDITIONS],
            "planned_samples_per_endpoint": REPLICATES * len(CONDITIONS),
            "total_planned_samples": len(schedule),
            "request_template": {
                "model": "<endpoint_model_id>",
                "messages": [{"role": "user", "content": "<condition_prompt>"}],
                "max_tokens": FREEFLOW_MAX_TOKENS,
            },
            "system_prompt": None,
            "omitted_request_fields": OMITTED_REQUEST_FIELDS,
            "undisclosed_host_defaults": UNDISCLOSED_HOST_DEFAULTS,
            "interleaving": {
                "unit": "(replicate, condition) block",
                "condition_rotation": "cyclic shift by (replicate - 1) mod 5",
                "endpoint_order_per_block": f"deterministic shuffle seeded by {SCHEDULE_SEED} * 1000 + block_index",
                "max_per_model_inflight": args.max_per_model,
                "max_replicate_lead": args.max_rep_lead,
                "schedule_file": "notes/unleashed-abliterated-2026-12-03/schedule.jsonl",
            },
            "retry_policy": {
                "retryable": ["transport_timeout", "network_error", "http_408", "http_429", "http_5xx", "malformed_http_200_non_json_or_missing_choices"],
                "non_retryable_preserved_as_data": ["http_200_stop", "http_200_refusal", "http_200_empty_content", "http_200_length_truncated", "http_200_other_finish_reason"],
                "reasoning_content_fallback_to_result": False,
            },
            "header_policy": {
                "allowlisted_exact": sorted(EXACT_ALLOWLIST_HEADERS),
                "allowlisted_prefixes": list(PREFIX_ALLOWLIST_HEADERS),
                "excluded_boilerplate": sorted(NOISE_HEADERS),
            },
        },
        "endpoint_counts": {
            "total": 7,
            "abliterated": 4,
            "plain_host_controls": 3,
        },
        "models": [
            {
                **ep,
                "trace_dir": f"data/traces_freeflow/freeflow_{ep['label']}",
                "advertised_catalog": catalog_by_model.get(ep["model"], {}),
                "summary": cell_summaries.get(ep["label"], {}),
            }
            for ep in ENDPOINTS
        ],
    }
    atomic_write_json(MANIFEST_PATH, manifest)
    print(f"[done {run_completed_utc}] wall={run_wall_s}s summary written to {NOTES_DIR / 'capture_summary.json'}", flush=True)


if __name__ == "__main__":
    main()
