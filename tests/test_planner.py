import json
import tempfile
import unittest
from pathlib import Path

from linux_distro_build_engine.planner import PlanError, load_lock, make_plan


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.lock = {
            "schema_version": "linux-distro-source-lock.v1",
            "sources": {
                name: {
                    "repository": f"https://github.com/Interested-Deving-1896/{name}",
                    "commit": "a" * 40,
                }
                for name in ("stage3", "prefix", "recovery", "ota")
            },
        }
        self.request = {
            "schema_version": "linux-distro-build-request.v1",
            "target": {"distro": "debian", "release": "trixie", "architecture": "amd64"},
        }

    def test_plan_is_offline_and_does_not_execute(self):
        plan = make_plan(self.request, self.lock)
        self.assertEqual(plan["status"], "planned")
        self.assertFalse(plan["execution_available"])
        self.assertFalse(plan["safety"]["performed_build"])
        self.assertEqual([step["id"] for step in plan["steps"]], ["stage3"])

    def test_optional_prefix_is_distro_native_and_separate_step(self):
        request = dict(self.request, use_prefix=True)
        plan = make_plan(request, self.lock)
        self.assertEqual([step["id"] for step in plan["steps"]], ["stage3", "prefix"])
        prefix = plan["steps"][1]
        self.assertEqual(prefix["operation"], "distro-native-prefix-construction")
        self.assertEqual(prefix["target"], self.request["target"])
        self.assertEqual(prefix["adapter_status"], "not-implemented")
        self.assertEqual(prefix["execution"], "not-implemented")

    def test_missing_target_is_rejected(self):
        with self.assertRaises(PlanError):
            make_plan({"schema_version": "linux-distro-build-request.v1"}, self.lock)

    def test_floating_or_invalid_source_revision_is_rejected(self):
        self.lock["sources"]["stage3"]["commit"] = "main"
        with self.assertRaises(PlanError):
            make_plan(self.request, self.lock)

    def test_source_lock_loads(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lock.json"
            path.write_text(json.dumps(self.lock), encoding="utf-8")
            self.assertEqual(load_lock(path)["schema_version"], "linux-distro-source-lock.v1")


if __name__ == "__main__":
    unittest.main()
