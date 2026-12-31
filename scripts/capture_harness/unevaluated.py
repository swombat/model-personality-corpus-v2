"""BV1 unevaluated receipts, version bv1-unevaluated-v1 (2026-12-31).

A freeflow sample is *unevaluated* when every evaluator attempt it was allowed
failed the evidence checks and the reviewer has closed it to further attempts.
This differs from ineligibility (ineligibility.py), which says no quotation
could satisfy the instruction. Here one could have; the evaluator never gave it.

Like ineligibility it is a distinct outcome, never an evaluation: no output, no
binding, no rewritten quote. The answer stays in the raw corpus and in its word
counts; only BV1 aggregation leaves it out, with both counts disclosed.

Nothing here trusts the receipt. Every field except the reviewer reference is
recomputed from the source and from every evaluator arm's attempt directory.
"""
from __future__ import annotations

import json, sqlite3
from pathlib import Path

import ineligibility as INEL

VERSION = "bv1-unevaluated-v1"
REASON = "no_accepted_evaluation"
APPLIED_REASON = f"unevaluated: {VERSION}"
FIELDS = ("version", "reason", "capture", "cell", "slug", "sample", "task",
          "source", "source_sha256", "attempts")


def receipt_path(phase, sid) -> Path:
    return Path(phase) / "bv1_unevaluated" / f"{sid}.json"


def facts(c, sid, source, arms) -> dict:
    """`arms` maps every evaluator arm to its (attempts root, output, binding)."""
    attempts = []
    for arm in sorted(arms):
        for f in sorted(INEL.attempt_dir(arms[arm][0], c, sid).glob("*.json")):
            r = json.loads(f.read_text())
            attempts.append({
                "arm": arm, "recorded_arm": r.get("arm"), "file": f.name,
                "sha256": INEL.sha256(f), "qa_pass": r.get("qa_pass"),
                "qa_reason": r.get("qa_reason"), "source_sha256": r.get("source_sha256"),
            })
    return {
        "version": VERSION, "reason": REASON, "capture": c["id_prefix"],
        "cell": c["label"], "slug": c["slug"], "sample": sid,
        "task": INEL.task_id(c, sid), "source": str(source),
        "source_sha256": INEL.sha256(source), "attempts": attempts,
    }


def check(receipt, c, sid, source, arms) -> dict:
    expected = facts(c, sid, source, arms)
    assert set(receipt) == set(FIELDS) | {"reviewer"}, "unexpected receipt fields"
    for k in FIELDS:
        assert receipt[k] == expected[k], f"unevaluated receipt field changed: {k}"
    assert isinstance(receipt["reviewer"], str) and receipt["reviewer"].strip(), "reviewer reference required"
    assert expected["attempts"], "no preserved attempts"
    for a in expected["attempts"]:
        assert a["qa_pass"] is False, "an attempt passed QA"
        assert a["qa_reason"], "attempt without a QA reason"
        assert a["recorded_arm"] == a["arm"], "attempt from another evaluator arm"
        assert a["source_sha256"] == expected["source_sha256"], "attempt for another source"
    for arm, (_, out, binding) in arms.items():
        assert not Path(out).exists(), f"evaluation output exists under {arm}"
        assert not Path(binding).exists(), f"evaluation binding exists under {arm}"
    return receipt


def check_blocked(state_db, task) -> None:
    db = sqlite3.connect(f"file:{state_db}?mode=ro", uri=True)
    try:
        row = db.execute("SELECT state,reason FROM jobs WHERE id=?", (task,)).fetchone()
        done = db.execute("SELECT count(*) FROM events WHERE id=? AND event='done'", (task,)).fetchone()[0]
    finally:
        db.close()
    assert row is not None, "unknown task"
    assert row[0] == "blocked" and not (row[1] or "").startswith("dependency "), (
        "only a task blocked on its own attempts can be declared unevaluated"
    )
    assert not done, "task completed at some point"


def check_applied(state_db, task, receipt_file) -> None:
    """A receipt counts only once its application committed."""
    digest = INEL.sha256(receipt_file)
    db = sqlite3.connect(f"file:{state_db}?mode=ro", uri=True)
    try:
        row = db.execute("SELECT state,reason,receipts FROM jobs WHERE id=?", (task,)).fetchone()
        events = db.execute("SELECT event,details FROM events WHERE id=? ORDER BY at", (task,)).fetchall()
    finally:
        db.close()
    assert row is not None, "unknown task"
    assert row[0] == "done" and row[1] == APPLIED_REASON, "unevaluated receipt not applied"
    assert json.loads(row[2] or "{}") == {str(Path(receipt_file).resolve()): digest}, "applied receipt digest differs"
    applied = [json.loads(d) for e, d in events if e == "unevaluated_applied"]
    assert len(applied) == 1, "expected exactly one unevaluated_applied event"
    assert applied[0].get("receipt_sha256") == digest and applied[0].get("version") == VERSION, (
        "applied event does not match this receipt"
    )
    assert events[-1][0] == "unevaluated_applied", "task history changed after application"
    assert not any(e == "done" for e, _ in events), "task completed at some point"
