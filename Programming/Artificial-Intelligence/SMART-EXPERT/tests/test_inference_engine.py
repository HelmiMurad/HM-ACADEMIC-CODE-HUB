import unittest

from inference_engine import backward_chaining, forward_chaining, validate_knowledge_base


class InferenceEngineTests(unittest.TestCase):
    def setUp(self):
        self.rules = [
            {"id": "R1", "conditions": ["slow", "disk_full"], "result": "cleanup", "confidence": 0.9},
            {"id": "R2", "conditions": ["cleanup", "old_files"], "result": "storage_issue", "confidence": 0.8},
            {"id": "R3", "conditions": ["offline", "wifi"], "result": "network_issue", "confidence": 0.85},
        ]

    def test_forward_chaining_reaches_multistep_conclusion(self):
        facts, applied = forward_chaining({"slow", "disk_full", "old_files"}, self.rules)
        self.assertIn("cleanup", facts)
        self.assertIn("storage_issue", facts)
        self.assertEqual([r["id"] for r in applied], ["R1", "R2"])

    def test_backward_chaining_proves_goal(self):
        applied = backward_chaining(["storage_issue"], {"slow", "disk_full", "old_files"}, self.rules)
        self.assertEqual({r["id"] for r in applied}, {"R1", "R2"})

    def test_backward_chaining_rejects_unproven_goal(self):
        applied = backward_chaining(["network_issue"], {"offline"}, self.rules)
        self.assertEqual(applied, [])

    def test_validation_detects_unknown_condition(self):
        kb = {"demo": {"facts": [("known", "Known")], "rules": [
            {"id": "BAD", "conditions": ["missing"], "result": "out", "confidence": 1.2}
        ]}}
        issues = validate_knowledge_base(kb)
        self.assertEqual(len(issues), 2)


if __name__ == "__main__":
    unittest.main()
