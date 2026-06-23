import csv
import os
import tempfile
import unittest

from verification.verify import aggregate_by_technique, generate_report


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


if __name__ == "__main__":
    unittest.main()
