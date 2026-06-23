import unittest
from techniques import TECHNIQUES


class TestTechniqueRegistry(unittest.TestCase):
    def test_contains_baseline_and_11_techniques(self):
        self.assertEqual(len(TECHNIQUES), 12)
        self.assertIn("baseline", TECHNIQUES)

    def test_all_values_are_callable(self):
        for name, fn in TECHNIQUES.items():
            self.assertTrue(callable(fn), f"{name} is not callable")

    def test_expected_technique_names_present(self):
        expected = {
            "baseline",
            "xml_tags",
            "positional_bias",
            "prefilling",
            "extended_thinking",
            "plan_mode",
            "self_verification",
            "few_shot",
            "role_prompting",
            "plain_cot",
            "markdown_headers",
            "multilayer_context",
        }
        self.assertEqual(set(TECHNIQUES.keys()), expected)


if __name__ == "__main__":
    unittest.main()
