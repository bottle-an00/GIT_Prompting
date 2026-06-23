import csv
import json
import os
import tempfile
import unittest

from experiment.logger import ResultLogger


class TestResultLogger(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.csv_path = os.path.join(self.tmpdir, "results.csv")
        self.jsonl_path = os.path.join(self.tmpdir, "conversations.jsonl")
        self.logger = ResultLogger(self.csv_path, self.jsonl_path)

    def test_log_trial_writes_csv_row(self):
        self.logger.log_trial(
            model="claude-haiku-4-5-20251001",
            technique="baseline",
            test_case_id="case_01_simple",
            passed=True,
            input_tokens=50,
            output_tokens=10,
            elapsed_seconds=0.5,
            token_value_ratio=50,
            request_prompt="질문 원문",
            response_text="답변 원문",
        )
        self.logger.close()

        with open(self.csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["model"], "claude-haiku-4-5-20251001")
        self.assertEqual(rows[0]["technique"], "baseline")
        self.assertEqual(rows[0]["passed"], "True")

    def test_log_trial_writes_jsonl_line_with_full_conversation(self):
        self.logger.log_trial(
            model="claude-haiku-4-5-20251001",
            technique="baseline",
            test_case_id="case_01_simple",
            passed=True,
            input_tokens=50,
            output_tokens=10,
            elapsed_seconds=0.5,
            token_value_ratio=50,
            request_prompt="질문 원문 전체",
            response_text="답변 원문 전체",
        )
        self.logger.close()

        with open(self.jsonl_path, encoding="utf-8") as f:
            lines = f.readlines()
        self.assertEqual(len(lines), 1)
        record = json.loads(lines[0])
        self.assertEqual(record["request"], "질문 원문 전체")
        self.assertEqual(record["response"], "답변 원문 전체")
        self.assertEqual(record["model"], "claude-haiku-4-5-20251001")


if __name__ == "__main__":
    unittest.main()
