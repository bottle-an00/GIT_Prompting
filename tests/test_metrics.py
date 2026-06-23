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


class TestTokenValueRatio(unittest.TestCase):
    def test_passed_trial_returns_input_tokens(self):
        ratio = token_value_ratio(input_tokens=100, passed=True)
        self.assertEqual(ratio, 100)

    def test_failed_trial_applies_penalty(self):
        ratio = token_value_ratio(input_tokens=100, passed=False)
        self.assertEqual(ratio, 200)


if __name__ == "__main__":
    unittest.main()
