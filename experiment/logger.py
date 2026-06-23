"""실험 결과를 CSV(요약)와 JSONL(원본 대화 전문)로 기록."""

import csv
import json

CSV_FIELDNAMES = [
    "model",
    "technique",
    "test_case_id",
    "passed",
    "input_tokens",
    "output_tokens",
    "elapsed_seconds",
    "token_value_ratio",
    "error",
]


class ResultLogger:
    def __init__(self, csv_path: str, jsonl_path: str):
        self._csv_file = open(csv_path, "w", newline="", encoding="utf-8")
        self._csv_writer = csv.DictWriter(self._csv_file, fieldnames=CSV_FIELDNAMES)
        self._csv_writer.writeheader()
        self._jsonl_file = open(jsonl_path, "w", encoding="utf-8")

    def log_trial(
        self,
        *,
        model: str,
        technique: str,
        test_case_id: str,
        passed: bool,
        input_tokens: int,
        output_tokens: int,
        elapsed_seconds: float,
        token_value_ratio: int,
        request_prompt: str,
        response_text: str,
        error: str | None = None,
    ) -> None:
        self._csv_writer.writerow(
            {
                "model": model,
                "technique": technique,
                "test_case_id": test_case_id,
                "passed": passed,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "elapsed_seconds": elapsed_seconds,
                "token_value_ratio": token_value_ratio,
                "error": error if error else "",
            }
        )
        self._csv_file.flush()

        record = {
            "model": model,
            "technique": technique,
            "test_case_id": test_case_id,
            "request": request_prompt,
            "response": response_text,
            "metrics": {
                "passed": passed,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "elapsed_seconds": elapsed_seconds,
                "token_value_ratio": token_value_ratio,
                "error": error,
            },
        }
        self._jsonl_file.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._jsonl_file.flush()

    def close(self) -> None:
        self._csv_file.close()
        self._jsonl_file.close()

    def __enter__(self) -> "ResultLogger":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        self.close()
        return False
