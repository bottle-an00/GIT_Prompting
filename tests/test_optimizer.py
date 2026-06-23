import csv
import os
import tempfile
import unittest

from optimizer.rules import derive_recommended_rules
from optimizer.cli import optimize_prompt


def _write_results_csv(path, rows):
    fieldnames = [
        "model", "technique", "test_case_id", "passed",
        "input_tokens", "output_tokens", "elapsed_seconds", "token_value_ratio",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


class TestDeriveRecommendedRules(unittest.TestCase):
    def test_recommends_technique_with_lower_tokens_and_equal_or_better_pass_rate(self):
        tmpdir = tempfile.mkdtemp()
        csv_path = os.path.join(tmpdir, "results.csv")
        _write_results_csv(csv_path, [
            {"model": "m1", "technique": "baseline", "test_case_id": "c1", "passed": "True",
             "input_tokens": 100, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 100},
            {"model": "m1", "technique": "xml_tags", "test_case_id": "c1", "passed": "True",
             "input_tokens": 80, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 80},
            {"model": "m1", "technique": "few_shot", "test_case_id": "c1", "passed": "True",
             "input_tokens": 150, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 150},
        ])

        rules = derive_recommended_rules(csv_path)

        self.assertIn("xml_tags", rules)
        self.assertNotIn("few_shot", rules)  # 토큰이 더 늘었으므로 권장하지 않음
        self.assertAlmostEqual(rules["xml_tags"]["token_savings_pct"], 20.0)


class TestOptimizePrompt(unittest.TestCase):
    def test_wraps_prompt_in_xml_and_explains_why(self):
        rules = {
            "xml_tags": {"token_savings_pct": 20.0, "pass_rate_delta": 0.0},
        }
        optimized_prompt, explanation = optimize_prompt("호스트와 포트를 추출해줘", rules)

        self.assertIn("<task>", optimized_prompt)
        self.assertIn("xml_tags", explanation)
        self.assertIn("20.0", explanation)

    def test_non_transformable_technique_is_explained_not_silently_dropped(self):
        rules = {
            "role_prompting": {"token_savings_pct": 5.0, "pass_rate_delta": 0.05},
        }
        optimized_prompt, explanation = optimize_prompt("호스트와 포트를 추출해줘", rules)

        self.assertEqual(optimized_prompt, "호스트와 포트를 추출해줘")  # text unchanged, no transformer exists
        self.assertIn("role_prompting", explanation)  # but still mentioned in the explanation


if __name__ == "__main__":
    unittest.main()
