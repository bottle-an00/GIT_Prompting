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
        self.assertEqual(rows[0]["error"], "")

    def test_log_trial_writes_empty_error_column_when_no_error(self):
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
        self.assertEqual(rows[0]["error"], "")

    def test_log_trial_writes_error_message_in_error_column(self):
        self.logger.log_trial(
            model="claude-haiku-4-5-20251001",
            technique="extended_thinking",
            test_case_id="case_01_simple",
            passed=False,
            input_tokens=0,
            output_tokens=0,
            elapsed_seconds=0.1,
            token_value_ratio=0,
            request_prompt="질문 원문",
            response_text="",
            error="BadRequestError: budget_tokens exceeds max_tokens",
        )
        self.logger.close()

        with open(self.csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows[0]["error"], "BadRequestError: budget_tokens exceeds max_tokens")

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

    def test_can_be_used_as_context_manager(self):
        with ResultLogger(self.csv_path, self.jsonl_path) as logger:
            logger.log_trial(
                model="m",
                technique="baseline",
                test_case_id="c1",
                passed=True,
                input_tokens=10,
                output_tokens=5,
                elapsed_seconds=0.1,
                token_value_ratio=10,
                request_prompt="q",
                response_text="a",
            )

        self.assertTrue(logger._csv_file.closed)
        self.assertTrue(logger._jsonl_file.closed)

        with open(self.csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)

    def test_close_called_even_when_exception_raised_inside_with_block(self):
        logger_ref = {}
        with self.assertRaises(ValueError):
            with ResultLogger(self.csv_path, self.jsonl_path) as logger:
                logger_ref["logger"] = logger
                logger.log_trial(
                    model="m",
                    technique="baseline",
                    test_case_id="c1",
                    passed=True,
                    input_tokens=10,
                    output_tokens=5,
                    elapsed_seconds=0.1,
                    token_value_ratio=10,
                    request_prompt="q",
                    response_text="a",
                )
                raise ValueError("boom mid-loop")

        used_logger = logger_ref["logger"]
        self.assertTrue(used_logger._csv_file.closed)
        self.assertTrue(used_logger._jsonl_file.closed)

        with open(self.csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)


if __name__ == "__main__":
    unittest.main()
