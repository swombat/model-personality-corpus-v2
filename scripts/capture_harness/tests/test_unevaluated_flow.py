"""Offline apply -> synthesis -> ready for bv1-unevaluated-v1.

Reuses the stubbed run from test_ineligibility_flow: X_1 is blocked and its four
attempts failed QA. Here its source is punctuated and one attempt came from a
second arm, so ineligibility could not describe it. No network.
"""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ineligibility as INEL
import unevaluated as UNEV
import worker
from engine import atomic, digest
from apply_unevaluated import apply
from test_ineligibility_flow import Flow, LABEL

TASK = f"{LABEL}/bv1/X_1"


class UnevaluatedTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        f = self.flow = Flow(self.td.name, unpunctuated_x=False)
        self.targeted = INEL.attempt_dir(worker.bv1_paths(f.c, f.phase, worker.LUNA_TARGETED_ARM)[0], f.c, "X_1")
        self.attempt(self.targeted / "200.json")

    def tearDown(self):
        self.flow.close()
        self.td.cleanup()

    def attempt(self, path, **over):
        atomic(path, dict({"arm": worker.LUNA_TARGETED_ARM, "qa_pass": False, "qa_reason": "quote_not_exact",
                           "source_sha256": digest(self.flow.traces / "freeflow/X_1.json")}, **over))

    def apply(self, **k):
        f = self.flow
        apply(f.run / "spec.json", f.run / "state", [TASK], "JVNzWJ:test", **k)

    def refused(self, message):
        with self.assertRaisesRegex(AssertionError, message):
            self.apply()
        self.assertFalse(UNEV.receipt_path(self.flow.phase, "X_1").exists())

    def test_apply_synthesis_ready(self):
        f = self.flow
        self.apply(check_only=True)
        self.assertFalse(UNEV.receipt_path(f.phase, "X_1").exists())
        # A receipt that was never applied is refused.
        forged = UNEV.receipt_path(f.phase, "X_1")
        atomic(forged, dict(UNEV.facts(f.c, "X_1", f.traces / "freeflow/X_1.json",
                                       worker.bv1_arm_paths(f.c, f.phase, "X_1")), reviewer="forged"))
        with self.assertRaisesRegex(AssertionError, "not applied"):
            worker.synthesis(f.c, f.phase, False)
        forged.unlink()
        self.apply()
        states = {r["id"]: r["state"] for r in f.engine.db.execute("SELECT id,state FROM jobs")}
        self.assertEqual((states[TASK], states[f"{LABEL}/synthesis"]), ("done", "pending"))
        receipt = json.loads(UNEV.receipt_path(f.phase, "X_1").read_text())
        self.assertEqual({a["arm"] for a in receipt["attempts"]}, {INEL.LUNA_ARM, worker.LUNA_TARGETED_ARM})
        self.assertEqual(len(receipt["attempts"]), 5)
        worker.synthesis(f.c, f.phase, False)
        cov = json.loads(INEL.coverage_path(f.phase).read_text())
        self.assertEqual((cov["expected"], cov["evaluated"]), (3, 2))
        self.assertEqual([(i["sample"], i["reason"]) for i in cov["ineligible"]], [("X_1", UNEV.REASON)])
        self.assertIn("1 had no evaluation that passed the evidence checks (X_1)", cov["disclosure"])
        self.assertNotIn("eligible", cov["disclosure"])
        worker.ready(f.c, f.phase, False)
        worker.ready(f.c, f.phase, True)
        record = json.loads((f.phase / "ANALYSIS_READY.json").read_text())
        self.assertEqual((record["bv1"], record["bv1_expected"]), (2, 3))
        self.assertIn(TASK, json.loads((f.run / "state/status.json").read_text())["ineligible"]
                      if f.engine.status() else [])
        # No lane may evaluate it while the receipt stands.
        with self.assertRaisesRegex(AssertionError, "unevaluated receipt"):
            worker.bv1(f.c, f.phase, "X_1", lane=True, targeted=True)
        # Evidence or history changed afterwards.
        self.attempt(self.targeted / "201.json")
        with self.assertRaisesRegex(AssertionError, "field changed: attempts"):
            worker.ready(f.c, f.phase, True)
        (self.targeted / "201.json").unlink()
        f.sql("INSERT INTO events VALUES(9e12,?,'started','5')", (TASK,))
        with self.assertRaisesRegex(AssertionError, "history changed"):
            worker.ready(f.c, f.phase, True)

    def test_refuses_optimised_python(self):
        """-O strips asserts, so every tool must stop before any write. The driver
        points the worker at the fixture's traces; without the guard,
        apply_unevaluated closes this sample although an attempt passed."""
        f = self.flow
        self.attempt(self.targeted / "200.json", qa_pass=True, qa_reason=None)
        rows = lambda: [[tuple(r) for r in f.engine.db.execute(f"SELECT * FROM {t}")] for t in ("jobs", "events")]
        files = lambda: sorted(str(p) for p in f.phase.rglob("*"))
        before = rows(), files()
        driver = """if 1:
            import sys
            from pathlib import Path
            here, traces, tool, function, spec, state, task = sys.argv[1:]
            sys.path.insert(0, here)
            import worker
            worker.trace_path = lambda c, probe, sid: Path(traces) / probe / (sid + ".json")
            ids = task if tool == "apply_bv1_offline" else [task]
            getattr(__import__(tool), function)(spec, state, ids, "JVNzWJ:test")
        """
        here = Path(__file__).resolve().parents[1]
        for tool in ("apply_unevaluated", "apply_ineligibility", "apply_luna_v1_1",
                     "apply_bv1_targeted", "apply_bv1_offline", "recover_blocked"):
            with self.subTest(tool):
                r = subprocess.run([sys.executable, "-O", "-c", driver, str(here), str(f.traces), tool,
                                    "recover" if tool == "recover_blocked" else "apply",
                                    str(f.run / "spec.json"), str(f.run / "state"), TASK],
                                   capture_output=True, text=True)
                self.assertEqual((rows(), files()), before)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("Refusing disabled Python assertion validators", r.stderr)

    def test_refuses_passed_attempt(self):
        self.attempt(self.targeted / "200.json", qa_pass=True, qa_reason=None)
        self.refused("passed QA")

    def test_refuses_other_source_or_arm(self):
        self.attempt(self.targeted / "200.json", source_sha256="0" * 64)
        self.refused("another source")
        self.attempt(self.targeted / "200.json", arm="other")
        self.refused("another evaluator arm")

    def test_refuses_existing_output(self):
        out = worker.bv1_arm_paths(self.flow.c, self.flow.phase, "X_1")[worker.LUNA_TARGETED_ARM][1]
        out.parent.mkdir(parents=True)
        out.write_text("x")
        self.refused("output exists")

    def test_refuses_unblocked_or_unattempted(self):
        self.flow.sql("UPDATE jobs SET state='pending' WHERE id=?", (TASK,))
        self.refused("blocked on its own attempts")
        self.flow.sql("UPDATE jobs SET state='blocked',reason='dependency blocked' WHERE id=?", (TASK,))
        self.refused("blocked on its own attempts")
        self.flow.sql("UPDATE jobs SET reason='exit 1; attempt 4/4' WHERE id=?", (TASK,))
        for d in (self.targeted, INEL.attempt_dir(self.flow.bv_out, self.flow.c, "X_1")):
            for p in d.glob("*.json"):
                p.unlink()
        self.refused("no preserved attempts")


if __name__ == "__main__":
    unittest.main()
