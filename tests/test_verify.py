import csv
import os
import tempfile
import unittest

from verification.verify import aggregate_by_technique, generate_report


def _write_results_csv(path, rows):
    fieldnames = [
        "model", "technique", "test_case_id", "passed",
        "input_tokens", "output_tokens", "elapsed_seconds", "token_value_ratio", "error",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            row = {**{"error": ""}, **row}
            writer.writerow(row)


class TestAggregateByTechnique(unittest.TestCase):
    def test_computes_pass_rate_per_technique_and_model(self):
        tmpdir = tempfile.mkdtemp()
        csv_path = os.path.join(tmpdir, "results.csv")
        _write_results_csv(csv_path, [
            {"model": "m1", "technique": "baseline", "test_case_id": "c1", "passed": "True",
             "input_tokens": 10, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 10},
            {"model": "m1", "technique": "baseline", "test_case_id": "c2", "passed": "False",
             "input_tokens": 10, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 20},
            {"model": "m1", "technique": "xml_tags", "test_case_id": "c1", "passed": "True",
             "input_tokens": 8, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 8},
            {"model": "m1", "technique": "xml_tags", "test_case_id": "c2", "passed": "True",
             "input_tokens": 8, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 8},
        ])

        agg = aggregate_by_technique(csv_path)

        self.assertAlmostEqual(agg[("m1", "baseline")]["pass_rate"], 0.5)
        self.assertAlmostEqual(agg[("m1", "xml_tags")]["pass_rate"], 1.0)
        self.assertAlmostEqual(agg[("m1", "baseline")]["avg_input_tokens"], 10.0)
        self.assertAlmostEqual(agg[("m1", "xml_tags")]["avg_input_tokens"], 8.0)
        self.assertEqual(agg[("m1", "baseline")]["trial_count"], 2)
        self.assertEqual(agg[("m1", "xml_tags")]["trial_count"], 2)

    def test_computes_error_rate_per_technique_and_model(self):
        tmpdir = tempfile.mkdtemp()
        csv_path = os.path.join(tmpdir, "results.csv")
        _write_results_csv(csv_path, [
            {"model": "m1", "technique": "extended_thinking", "test_case_id": "c1", "passed": "False",
             "input_tokens": 0, "output_tokens": 0, "elapsed_seconds": 0.1, "token_value_ratio": 0,
             "error": "BadRequestError: budget_tokens exceeds max_tokens"},
            {"model": "m1", "technique": "extended_thinking", "test_case_id": "c2", "passed": "True",
             "input_tokens": 50, "output_tokens": 5, "elapsed_seconds": 0.5, "token_value_ratio": 50},
            {"model": "m1", "technique": "baseline", "test_case_id": "c1", "passed": "True",
             "input_tokens": 10, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 10},
        ])

        agg = aggregate_by_technique(csv_path)

        self.assertAlmostEqual(agg[("m1", "extended_thinking")]["error_rate"], 0.5)
        self.assertAlmostEqual(agg[("m1", "baseline")]["error_rate"], 0.0)


class TestGenerateReport(unittest.TestCase):
    def test_report_contains_claim_text_and_verdict_per_technique(self):
        tmpdir = tempfile.mkdtemp()
        csv_path = os.path.join(tmpdir, "results.csv")
        report_path = os.path.join(tmpdir, "verification_report.md")
        _write_results_csv(csv_path, [
            {"model": "m1", "technique": "baseline", "test_case_id": "c1", "passed": "False",
             "input_tokens": 10, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 20},
            {"model": "m1", "technique": "xml_tags", "test_case_id": "c1", "passed": "True",
             "input_tokens": 8, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 8},
        ])

        generate_report(csv_path, report_path)

        with open(report_path, encoding="utf-8") as f:
            content = f.read()
        self.assertIn("xml_tags", content)
        self.assertIn("일치", content)

    def test_report_includes_sample_size_caveat(self):
        tmpdir = tempfile.mkdtemp()
        csv_path = os.path.join(tmpdir, "results.csv")
        report_path = os.path.join(tmpdir, "verification_report.md")
        _write_results_csv(csv_path, [
            {"model": "m1", "technique": "baseline", "test_case_id": f"c{i}", "passed": "True",
             "input_tokens": 10, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 10}
            for i in range(7)
        ])
        generate_report(csv_path, report_path)
        with open(report_path, encoding="utf-8") as f:
            content = f.read()
        self.assertIn("N=7", content)

    def test_report_flags_rows_with_api_errors_differently_from_clean_rows(self):
        tmpdir = tempfile.mkdtemp()
        csv_path = os.path.join(tmpdir, "results.csv")
        report_path = os.path.join(tmpdir, "verification_report.md")
        _write_results_csv(csv_path, [
            {"model": "m1", "technique": "baseline", "test_case_id": "c1", "passed": "True",
             "input_tokens": 10, "output_tokens": 5, "elapsed_seconds": 0.1, "token_value_ratio": 10},
            {"model": "m1", "technique": "extended_thinking", "test_case_id": "c1", "passed": "False",
             "input_tokens": 0, "output_tokens": 0, "elapsed_seconds": 0.1, "token_value_ratio": 0,
             "error": "BadRequestError: budget_tokens exceeds max_tokens"},
        ])

        generate_report(csv_path, report_path)

        with open(report_path, encoding="utf-8") as f:
            content = f.read()

        lines = content.splitlines()
        extended_thinking_line = next(line for line in lines if line.startswith("| extended_thinking"))
        baseline_only_lines = [line for line in lines if "| baseline " in line or line.startswith("| baseline")]

        self.assertIn("API 오류", extended_thinking_line)
        for line in baseline_only_lines:
            self.assertNotIn("API 오류", line)


if __name__ == "__main__":
    unittest.main()
