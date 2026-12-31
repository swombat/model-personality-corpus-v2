#!/usr/bin/env python3
"""Declare blocked BV1 tasks unevaluated (bv1-unevaluated-v1). Never an evaluation.

For a blocked BV1-Luna task whose every preserved attempt, under every evaluator
arm, failed QA, and which the reviewer has closed to further attempts. The
receipt is recomputed from the source and the attempt directories; the reviewer
reference authorises it but is not evidence. Attempts and events are kept. The
task becomes done with reason "unevaluated: ..." and an `unevaluated_applied`
event, and only dependency-blocked descendants are released. The site page must
name the sample (docs/daily-mapping-runbook.md).
"""
import argparse, fcntl, hashlib, json, sqlite3, sys, time
from pathlib import Path

from engine import atomic, digest
import ineligibility as INEL
import unevaluated as UNEV


def apply(spec_path, directory, ids, reviewer, check_only=False):
    if sys.flags.optimize:
        raise RuntimeError("Refusing disabled Python assertion validators")
    import worker

    directory = Path(directory).resolve()
    spec = json.loads(Path(spec_path).read_text())
    db = sqlite3.connect(directory / "state.sqlite", timeout=30)
    fingerprint = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
    assert db.execute("SELECT v FROM meta WHERE k='spec'").fetchone()[0] == fingerprint
    assert reviewer.strip(), "reviewer reference required"
    tasks = {t["id"]: t for t in spec["tasks"]}
    lock = (directory / "repair.lock").open("a+")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        for id in ids:
            task = tasks[id]
            cmd = task["command"]
            assert cmd[3] == "bv1" and "--validate" not in cmd, "not a BV1 task"
            sid = cmd[cmd.index("--sample") + 1]
            c = json.loads(Path(cmd[2]).read_text())
            assert INEL.task_id(c, sid) == id
            phase = Path(c["phase"])
            assert c.get("bv1_evaluator") == INEL.LUNA_ARM, "only under a Luna v1 capture"
            assert not INEL.receipt_path(phase, sid).exists(), "task has an ineligibility receipt"
            src = worker.trace_path(c, "freeflow", sid)
            arms = worker.bv1_arm_paths(c, phase, sid)
            receipt = dict(UNEV.facts(c, sid, src, arms), reviewer=reviewer)
            UNEV.check(receipt, c, sid, src, arms)
            UNEV.check_blocked(directory / "state.sqlite", id)
            path = UNEV.receipt_path(phase, sid)
            assert not path.exists(), "receipt already exists"
            if check_only:
                print(json.dumps({"id": id, "would_write": str(path), "attempts": len(receipt["attempts"])}), flush=True)
                continue
            atomic(path, receipt)
            receipts = json.dumps({str(path.resolve()): digest(path)})
            with db:
                updated = db.execute(
                    "UPDATE jobs SET state='done',reason=?,receipts=?,pid=NULL WHERE id=? AND state='blocked'",
                    (UNEV.APPLIED_REASON, receipts, id),
                ).rowcount
                if updated != 1:
                    raise RuntimeError(f"{id}: expected to close 1 blocked task, updated {updated}")
                db.execute(
                    "INSERT INTO events VALUES(?,?,?,?)",
                    (
                        time.time(),
                        id,
                        "unevaluated_applied",
                        json.dumps(
                            {
                                "version": UNEV.VERSION,
                                "receipt": str(path),
                                "receipt_sha256": digest(path),
                                "reviewer": reviewer,
                                "attempts": len(receipt["attempts"]),
                            }
                        ),
                    ),
                )
                descendants = {id}
                for _ in tasks:
                    found = {
                        i for i, t in tasks.items() if any(d in descendants for d in t["deps"])
                    }
                    if found <= descendants:
                        break
                    descendants |= found
                for dep in descendants - {id}:
                    db.execute(
                        "UPDATE jobs SET state='pending',reason=NULL,next_at=0 WHERE id=? AND state='blocked' AND reason='dependency blocked'",
                        (dep,),
                    )
            print(json.dumps({"id": id, "unevaluated": str(path)}), flush=True)
    finally:
        db.close()
        lock.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("spec", type=Path)
    p.add_argument("--state", type=Path, required=True)
    p.add_argument("--reviewer", required=True)
    p.add_argument("--check", action="store_true", help="validate only; write nothing")
    p.add_argument("ids", nargs="+")
    a = p.parse_args()
    apply(a.spec, a.state, a.ids, a.reviewer, a.check)
