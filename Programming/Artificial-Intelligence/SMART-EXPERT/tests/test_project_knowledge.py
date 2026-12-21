import unittest

import main
from inference_engine import forward_chaining, validate_knowledge_base


class ProjectKnowledgeTests(unittest.TestCase):
    def test_all_rules_are_structurally_valid(self):
        self.assertEqual(validate_knowledge_base(main.KNOWLEDGE_BASE), [])

    def test_every_result_has_a_bilingual_solution(self):
        results = {
            rule["result"]
            for domain in main.KNOWLEDGE_BASE.values()
            for rule in domain["rules"]
        }
        self.assertTrue(results)
        self.assertTrue(results.issubset(main.SOLUTION_GUIDE))
        for result in results:
            arabic, english = main.SOLUTION_GUIDE[result]
            self.assertTrue(arabic.strip())
            self.assertTrue(english.strip())
            self.assertIn(result, main.ENGLISH_RESULTS)

    def test_car_battery_case(self):
        domain = main.KNOWLEDGE_BASE["car"]
        facts, applied = forward_chaining({"engine_not_starting", "lights_weak", "battery_old"}, domain["rules"])
        self.assertIn("battery_problem", facts)
        self.assertIn("replace_battery", facts)
        self.assertEqual({r["id"] for r in applied}, {"CAR-01", "CAR-02"})

    def test_network_dns_case(self):
        domain = main.KNOWLEDGE_BASE["network"]
        facts, applied = forward_chaining({"dns_problem", "websites_not_opening"}, domain["rules"])
        self.assertIn("dns_solution", facts)
        self.assertIn("NET-07", {r["id"] for r in applied})


if __name__ == "__main__":
    unittest.main()
