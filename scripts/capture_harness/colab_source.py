"""Strict, offline source contract for preserved local BF16 completions.

Two modes. ``colab-bf16`` (Mira, 2026-11-25): one deployment, loopback
endpoints. ``runpod-bf16`` (Lume, 2026-12-26, for the ERRATA-2026-11-28
recollections): a cell may have been served by several pods, so the config
enumerates every permitted deployment in full, endpoint included, and a trace
must carry exactly one of them. The Colab path is unchanged.

No transport, copying or repair lives here. SHA256 binds the bytes actually read,
not a build-time observation or a re-serialization of the parsed JSON.
"""

import hashlib
import json
import re


def valid_endpoint(endpoint):
    # Deliberately narrower than a general URL parser: no userinfo, escapes,
    # queries, fragments, alternate loopback spellings or zero/out-of-range port.
    if not isinstance(endpoint, str):
        return False
    match = re.fullmatch(r"http://127\.0\.0\.1:([1-9][0-9]{0,4})/v1/chat/completions", endpoint)
    return bool(match and int(match[1]) <= 65535)


def valid_runpod_endpoint(endpoint):
    # RunPod's HTTP proxy for one pod's port 8000; nothing else is accepted.
    return isinstance(endpoint, str) and bool(re.fullmatch(
        r"https://[a-z0-9]{14}-8000\.proxy\.runpod\.net/v1/chat/completions", endpoint))


DEPLOYMENT_FIELDS = {"runtime", "runtime_version", "model_revision", "weight_precision",
                     "hardware", "stop_sequence"}


def _validate_runpod_deployments(s):
    if "local_deployment" in s or "endpoints" in s:
        raise ValueError("RunPod source enumerates local_deployments, not a single deployment")
    deps = s.get("local_deployments")
    if not isinstance(deps, list) or not deps:
        raise ValueError("RunPod source needs enumerated local_deployments")
    for dep in deps:
        if not isinstance(dep, dict) or set(dep) != DEPLOYMENT_FIELDS | {"endpoint"}:
            raise ValueError("RunPod source needs the exact local_deployment provenance")
        if (dep["runtime"] != "vllm-openai (runpod)"
                or dep["weight_precision"] != "bfloat16"
                or dep["model_revision"] != s["model_revision"]
                or dep["stop_sequence"] is not None
                or not valid_runpod_endpoint(dep["endpoint"])
                or any(not isinstance(dep[k], str) or not dep[k].strip()
                       for k in ("runtime_version", "hardware"))):
            raise ValueError("invalid RunPod BF16 deployment provenance")
    if len({json.dumps(d, sort_keys=True) for d in deps}) != len(deps):
        raise ValueError("duplicate RunPod deployment")


def validate_config(c, inventories):
    s = c.get("source_adoption")
    if c.get("provider") != "local-openai" or not isinstance(s, dict):
        raise ValueError("Colab adoption requires local-openai and source_adoption")
    if s.get("mode") not in ("colab-bf16", "runpod-bf16") or c.get("quantization") != "bfloat16":
        raise ValueError("only colab-bf16 / runpod-bf16 bfloat16 source adoption is supported")
    if any(k in c for k in ("or_provider", "reasoning_effort", "token_policy", "route_max_tokens")):
        raise ValueError("Colab sources must not declare OpenRouter capture policy")
    for field in ("source_commit", "model_revision"):
        if not re.fullmatch(r"[0-9a-f]{40}", str(s.get(field, ""))):
            raise ValueError("Colab source needs full pinned " + field)
    if s["mode"] == "runpod-bf16":
        _validate_runpod_deployments(s)
    else:
        if "local_deployments" in s:
            raise ValueError("Colab source declares one local_deployment")
        dep = s.get("local_deployment")
        fields = DEPLOYMENT_FIELDS
        if not isinstance(dep, dict) or set(dep) != fields:
            raise ValueError("Colab source needs the exact local_deployment provenance")
        if (dep["runtime"] != "vllm-openai (colab)"
                or dep["weight_precision"] != "bfloat16"
                or dep["model_revision"] != s["model_revision"]
                or dep["stop_sequence"] is not None
                or any(not isinstance(dep[k], str) or not dep[k].strip()
                       for k in ("runtime_version", "hardware"))):
            raise ValueError("invalid Colab BF16 deployment provenance")
        endpoints = s.get("endpoints")
        if (not isinstance(endpoints, list) or not endpoints
                or any(not valid_endpoint(e) for e in endpoints)
                or len(set(endpoints)) != len(endpoints)):
            raise ValueError("Colab source needs enumerated strict loopback endpoints")
    if not isinstance(c.get("model"), str) or not c["model"].strip():
        raise ValueError("Colab source needs exact model identity")
    counts, hashes = s.get("counts"), s.get("sha256")
    if not isinstance(counts, dict) or not isinstance(hashes, dict):
        raise ValueError("Colab source needs counts and per-sample SHA256 inventory")
    if set(counts) != set(inventories) or set(hashes) != set(inventories):
        raise ValueError("Colab source requires both canonical probes")
    for probe, ids in inventories.items():
        if type(counts[probe]) is not int or counts[probe] != len(ids):
            raise ValueError("Colab source count mismatch: " + probe)
        h = hashes[probe]
        if not isinstance(h, dict) or set(h) != set(ids):
            raise ValueError("Colab source sample inventory mismatch: " + probe)
        if any(not isinstance(v, str) or not re.fullmatch(r"[0-9a-f]{64}", v)
               for v in h.values()):
            raise ValueError("invalid Colab source SHA256: " + probe)


def problem(d, c, probe, sid, canonical_prompt, source_bytes):
    s = c["source_adoption"]
    expected = s["sha256"].get(probe, {}).get(sid)
    if not expected or hashlib.sha256(source_bytes).hexdigest() != expected:
        return "source_sha256"
    if json.loads(source_bytes) != d:
        return "source_snapshot_mismatch"
    if not isinstance(d, dict):
        return "source_schema"
    dep = d.get("local_deployment")
    if s["mode"] == "runpod-bf16":
        deployment_ok = isinstance(dep, dict) and dep in s["local_deployments"]
    else:
        deployment_ok = (isinstance(dep, dict)
                         and valid_endpoint(dep.get("endpoint"))
                         and dep["endpoint"] in s["endpoints"]
                         and {k: v for k, v in dep.items() if k != "endpoint"} == s["local_deployment"])
    if (not deployment_ok
            or d.get("provider") != "local-openai"
            or any(d.get(k) != c["model"] for k in ("model", "model_requested"))
            ):
        return "source_identity_provenance"
    if d.get("condition") != sid.rsplit("_", 1)[0] or d.get("prompt") != canonical_prompt:
        return "prompt_identity"
    raw = d.get("raw")
    if not isinstance(raw, dict) or raw.get("model") != c["model"]:
        return "route_identity"
    choices = raw.get("choices")
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        return "source_choices"
    choice = choices[0]
    if choice.get("finish_reason") != "stop":
        return "finish_" + str(choice.get("finish_reason"))
    message = choice.get("message")
    if not isinstance(message, dict) or message.get("role") != "assistant":
        return "source_message"
    text = message.get("content")
    if not isinstance(text, str) or not text.strip():
        return "empty_final"
    if d.get("error") or d.get("result") != text:
        return "result_mismatch"
    if message.get("tool_calls") or message.get("function_call") or message.get("refusal"):
        return "non_text_completion"
    if "\ufffd" in text or any(t in text for t in ("<|im_start|>", "<|im_end|>", "<|endoftext|>")):
        return "text_fidelity"
    usage = raw.get("usage")
    if not isinstance(usage, dict) or usage != d.get("usage"):
        return "usage_mismatch"
    if (any(type(usage.get(k)) is not int or usage[k] < 0
            for k in ("prompt_tokens", "completion_tokens", "total_tokens"))
            or usage["completion_tokens"] == 0
            or usage["total_tokens"] != usage["prompt_tokens"] + usage["completion_tokens"]):
        return "usage_counts"
    return None
