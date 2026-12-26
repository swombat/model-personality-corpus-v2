"""RunPod BF16 source adoption (ERRATA-2026-11-28 recollections).

Same offline contract as Colab, but a cell may have been served by several
pods: every permitted deployment is enumerated in full and a trace must carry
exactly one of them.
"""
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import worker
from engine import atomic, digest

POD_A = "https://skifpd9y3qgcae-8000.proxy.runpod.net/v1/chat/completions"
POD_B = "https://xgq3sh485rfzvg-8000.proxy.runpod.net/v1/chat/completions"


class RunpodSourceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        p = patch("worker.RAW", self.root / "raw")
        p.start()
        self.addCleanup(p.stop)
        p = patch("httpx.post", side_effect=AssertionError("NO NETWORK"))
        self.http = p.start()
        self.addCleanup(p.stop)
        base = dict(runtime="vllm-openai (runpod)", model_revision="c" * 40,
                    weight_precision="bfloat16", stop_sequence=None)
        self.deps = [
            dict(base, endpoint=POD_A, runtime_version="vllm/vllm-openai:v0.34.0",
                 hardware="RunPod 4x Blackwell; pod skifpd9y3qgcae"),
            dict(base, endpoint=POD_B,
                 runtime_version="vllm/vllm-openai:v0.34.0; template=bare_verified_exact_token_ids",
                 hardware="RunPod 4x Blackwell; pod xgq3sh485rfzvg"),
        ]
        self.c = dict(
            provider="local-openai", model="test/Model", label="test-runpod",
            slug="test-runpod", family="test", id_prefix="TEST", quantization="bfloat16",
            bv1_evaluator=worker.LUNA_ARM, phase_name="test-phase",
            phase=str(self.root / "phase"), analysis_root=str(self.root / "analysis"),
            source_adoption=dict(
                mode="runpod-bf16", source_commit="a" * 40, model_revision="c" * 40,
                local_deployments=self.deps,
                counts={"freeflow": 125, "values": 120},
                sha256={p: {sid: "0" * 64 for sid in worker.identities(p)}
                        for p in ("freeflow", "values")}))

    def trace(self, dep=0, sid="CTRL1_1"):
        text = "Preserved answer for " + sid + "."
        usage = dict(prompt_tokens=10, completion_tokens=8, total_tokens=18)
        return dict(
            result=text, model=self.c["model"], model_requested=self.c["model"],
            provider="local-openai", condition=sid.rsplit("_", 1)[0],
            prompt=worker.prompts("values")[sid.rsplit("_", 1)[0]], usage=usage,
            local_deployment=copy.deepcopy(self.deps[dep]),
            raw=dict(model=self.c["model"], usage=copy.deepcopy(usage),
                     choices=[dict(index=0, finish_reason="stop",
                                   message=dict(role="assistant", content=text))]))

    def problem(self, d):
        p = worker.trace_path(self.c, "values", "CTRL1_1")
        atomic(p, d)
        self.c["source_adoption"]["sha256"]["values"]["CTRL1_1"] = digest(p)
        return worker.raw_problem(d, self.c, "values", "CTRL1_1")

    def test_each_enumerated_deployment_is_accepted_whole(self):
        worker.validate_source_config(self.c)
        for i in range(2):
            self.assertIsNone(self.problem(self.trace(i)))
        self.http.assert_not_called()

    def test_a_deployment_is_matched_exactly_not_field_by_field(self):
        mutations = [
            # Pod A's endpoint with pod B's runtime string: each field is permitted somewhere.
            lambda d: d["local_deployment"].update(runtime_version=self.deps[1]["runtime_version"]),
            lambda d: d["local_deployment"].update(hardware=self.deps[1]["hardware"]),
            lambda d: d["local_deployment"].update(
                endpoint="https://9gbzuqtfxu3x5n-8000.proxy.runpod.net/v1/chat/completions"),
            lambda d: d["local_deployment"].update(model_revision="d" * 40),
            lambda d: d["local_deployment"].update(weight_precision="awq"),
            lambda d: d["local_deployment"].update(stop_sequence="</s>"),
            lambda d: d["local_deployment"].update(runtime="vllm-openai (colab)"),
            lambda d: d["local_deployment"].update(extra="unapproved"),
            lambda d: d["local_deployment"].pop("endpoint"),
            lambda d: d.update(local_deployment=None),
            lambda d: d.update(provider="openrouter"),
            lambda d: d["raw"].update(model="different"),
            lambda d: d["raw"]["choices"][0].update(finish_reason="length"),
        ]
        for mutate in mutations:
            with self.subTest(mutation=mutate):
                d = self.trace(0)
                mutate(d)
                self.assertIsNotNone(self.problem(d))

    def test_hash_still_binds_the_bytes(self):
        d = self.trace(0)
        self.assertIsNone(self.problem(d))
        self.c["source_adoption"]["sha256"]["values"]["CTRL1_1"] = "0" * 64
        self.assertEqual(worker.raw_problem(d, self.c, "values", "CTRL1_1"), "source_sha256")

    def test_config_is_strict(self):
        def dep(c):
            return c["source_adoption"]["local_deployments"][0]
        mutations = [
            lambda c: c["source_adoption"].update(local_deployments=[]),
            lambda c: c["source_adoption"].pop("local_deployments"),
            lambda c: c["source_adoption"].update(local_deployment=copy.deepcopy(self.deps[0])),
            lambda c: c["source_adoption"].update(endpoints=[POD_A]),
            lambda c: c["source_adoption"]["local_deployments"].append(copy.deepcopy(self.deps[0])),
            lambda c: dep(c).update(runtime="vllm-openai (colab)"),
            lambda c: dep(c).update(model_revision="d" * 40),
            lambda c: dep(c).update(weight_precision="awq"),
            lambda c: dep(c).update(stop_sequence="x"),
            lambda c: dep(c).update(hardware=" "),
            lambda c: dep(c).update(extra="x"),
            lambda c: dep(c).pop("endpoint"),
            lambda c: c.update(or_provider="Mistral"),
            lambda c: c.update(quantization="awq"),
        ] + [
            (lambda e: lambda c: dep(c).update(endpoint=e))(e) for e in [
                "http://skifpd9y3qgcae-8000.proxy.runpod.net/v1/chat/completions",
                "https://skifpd9y3qgcae-8001.proxy.runpod.net/v1/chat/completions",
                "https://skifpd9y3qgcae-8000.proxy.runpod.net.evil.example/v1/chat/completions",
                "https://user@skifpd9y3qgcae-8000.proxy.runpod.net/v1/chat/completions",
                "https://SKIFPD9Y3QGCAE-8000.proxy.runpod.net/v1/chat/completions",
                POD_A + "?x=1", POD_A + "/", "http://127.0.0.1:8000/v1/chat/completions", None,
            ]
        ]
        for mutate in mutations:
            c = copy.deepcopy(self.c)
            mutate(c)
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                worker.validate_source_config(c)

    def test_colab_config_may_not_borrow_the_runpod_list(self):
        c = copy.deepcopy(self.c)
        c["source_adoption"]["mode"] = "colab-bf16"
        with self.assertRaises(ValueError):
            worker.validate_source_config(c)


if __name__ == "__main__":
    unittest.main()
