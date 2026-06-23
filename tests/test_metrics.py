import unittest
from experiment.metrics import judge_pass, token_value_ratio


class TestJudgePass(unittest.TestCase):
    def test_exact_match_passes(self):
        response_text = '{"host": "10.0.0.1", "port": 8080}'
        expected = {"host": "10.0.0.1", "port": 8080}
        self.assertTrue(judge_pass(response_text, expected))

    def test_extra_whitespace_or_text_around_json_still_passes(self):
        response_text = 'Sure, here it is:\n{"host": "10.0.0.1", "port": 8080}\nDone.'
        expected = {"host": "10.0.0.1", "port": 8080}
        self.assertTrue(judge_pass(response_text, expected))

    def test_wrong_value_fails(self):
        response_text = '{"host": "10.0.0.1", "port": 9999}'
        expected = {"host": "10.0.0.1", "port": 8080}
        self.assertFalse(judge_pass(response_text, expected))

    def test_invalid_json_fails(self):
        response_text = "이건 JSON이 아닙니다"
        expected = {"host": "10.0.0.1", "port": 8080}
        self.assertFalse(judge_pass(response_text, expected))

    def test_response_with_verification_narrative_before_json_still_passes(self):
        response_text = (
            '검증 결과: {"check": "looks valid", "status": "ok"}\n'
            '최종 답변: {"host": "10.0.0.1", "port": 8080}'
        )
        expected = {"host": "10.0.0.1", "port": 8080}
        self.assertTrue(judge_pass(response_text, expected))

    def test_nested_reasoning_block_before_flat_final_answer_still_passes(self):
        response_text = (
            "생각: 설정값을 분석하면 "
            '{"connection": {"host": "10.0.0.5", "port": 443}} 같은 구조가 보이지만, '
            "최종 답은 평탄화된 형태여야 합니다.\n"
            '{"host": "10.0.0.5", "port": 443}'
        )
        expected = {"host": "10.0.0.5", "port": 443}
        self.assertTrue(judge_pass(response_text, expected))


class TestTokenValueRatio(unittest.TestCase):
    def test_passed_trial_returns_input_tokens(self):
        ratio = token_value_ratio(input_tokens=100, passed=True)
        self.assertEqual(ratio, 100)

    def test_failed_trial_applies_penalty(self):
        ratio = token_value_ratio(input_tokens=100, passed=False)
        self.assertEqual(ratio, 200)


if __name__ == "__main__":
    unittest.main()
