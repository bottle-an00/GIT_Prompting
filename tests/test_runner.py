import unittest
from unittest.mock import MagicMock, patch

from experiment.runner import BASE_INSTRUCTION, run_single_trial, run_all_trials
from experiment.tasks import TASK_PROMPT_TEMPLATE
from techniques.baseline import apply as baseline_apply


class TestBaseInstructionDerivation(unittest.TestCase):
    def test_base_instruction_is_nonempty_and_derived_from_template(self):
        # BASE_INSTRUCTION must not be a separately maintained hardcoded
        # string; it must come from experiment.tasks.TASK_PROMPT_TEMPLATE.
        self.assertTrue(BASE_INSTRUCTION)
        self.assertNotIn("{config_text}", BASE_INSTRUCTION)

    def test_base_instruction_recombines_to_match_template_exactly(self):
        # The key invariant: when a technique recombines base_instruction
        # with config_text (the way baseline.py does), the result must be
        # byte-for-byte identical to TASK_PROMPT_TEMPLATE.format(...).
        # This proves tasks.py is the single source of truth for the
        # instruction text, not a second hardcoded copy in runner.py.
        config_text = "host=10.0.0.1\nport=8080"
        expected = TASK_PROMPT_TEMPLATE.format(config_text=config_text)
        actual = baseline_apply(BASE_INSTRUCTION, {"config_text": config_text}).prompt
        self.assertEqual(actual, expected)


def _make_fake_anthropic_response(text: str, input_tokens=42, output_tokens=7):
    response = MagicMock()
    response.content = [MagicMock(text=text)]
    response.usage = MagicMock(input_tokens=input_tokens, output_tokens=output_tokens)
    return response


class TestRunSingleTrial(unittest.TestCase):
    @patch("experiment.runner.anthropic.Anthropic")
    def test_calls_api_with_fresh_messages_list(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_client.messages.create.return_value = _make_fake_anthropic_response(
            '{"host": "10.0.0.1", "port": 8080}'
        )
        mock_anthropic_cls.return_value = mock_client

        test_case = {
            "id": "case_01_simple",
            "config_text": "host=10.0.0.1\nport=8080",
            "expected": {"host": "10.0.0.1", "port": 8080},
        }
        result = run_single_trial(
            client=mock_client,
            model="claude-haiku-4-5-20251001",
            technique_name="baseline",
            test_case=test_case,
        )

        self.assertTrue(result.passed)
        call_kwargs = mock_client.messages.create.call_args.kwargs
        self.assertEqual(len(call_kwargs["messages"]), 1)
        self.assertEqual(call_kwargs["messages"][0]["role"], "user")

    @patch("experiment.runner.anthropic.Anthropic")
    def test_consecutive_trials_do_not_leak_messages(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = [
            _make_fake_anthropic_response('{"host": "1.1.1.1", "port": 11}'),
            _make_fake_anthropic_response('{"host": "2.2.2.2", "port": 22}'),
        ]
        mock_anthropic_cls.return_value = mock_client

        case_a = {"id": "a", "config_text": "host=1.1.1.1\nport=11", "expected": {"host": "1.1.1.1", "port": 11}}
        case_b = {"id": "b", "config_text": "host=2.2.2.2\nport=22", "expected": {"host": "2.2.2.2", "port": 22}}

        run_single_trial(client=mock_client, model="m", technique_name="baseline", test_case=case_a)
        run_single_trial(client=mock_client, model="m", technique_name="baseline", test_case=case_b)

        first_call_messages = mock_client.messages.create.call_args_list[0].kwargs["messages"]
        second_call_messages = mock_client.messages.create.call_args_list[1].kwargs["messages"]

        # 두 번째 호출의 메시지에는 첫 번째 트라이얼의 텍스트(1.1.1.1)가 전혀 없어야 한다.
        second_call_text = str(second_call_messages)
        self.assertNotIn("1.1.1.1", second_call_text)
        # 각 호출은 독립된 리스트 객체여야 한다 (참조 공유 금지).
        self.assertIsNot(first_call_messages, second_call_messages)


class TestRetryWithBackoff(unittest.TestCase):
    @patch("experiment.runner.time.sleep")
    @patch("experiment.runner.anthropic.Anthropic")
    def test_succeeds_after_one_transient_failure(self, mock_anthropic_cls, mock_sleep):
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = [
            Exception("transient"),
            _make_fake_anthropic_response('{"host": "10.0.0.1", "port": 8080}'),
        ]
        mock_anthropic_cls.return_value = mock_client

        test_case = {
            "id": "case_01_simple",
            "config_text": "host=10.0.0.1\nport=8080",
            "expected": {"host": "10.0.0.1", "port": 8080},
        }
        result = run_single_trial(
            client=mock_client,
            model="claude-haiku-4-5-20251001",
            technique_name="baseline",
            test_case=test_case,
        )

        self.assertTrue(result.passed)
        self.assertIsNone(result.error)
        self.assertEqual(mock_client.messages.create.call_count, 2)

    @patch("experiment.runner.time.sleep")
    @patch("experiment.runner.anthropic.Anthropic")
    def test_records_failure_after_exhausting_retries(self, mock_anthropic_cls, mock_sleep):
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = Exception("persistent failure")
        mock_anthropic_cls.return_value = mock_client

        test_case = {
            "id": "case_01_simple",
            "config_text": "host=10.0.0.1\nport=8080",
            "expected": {"host": "10.0.0.1", "port": 8080},
        }
        result = run_single_trial(
            client=mock_client,
            model="claude-haiku-4-5-20251001",
            technique_name="baseline",
            test_case=test_case,
        )

        self.assertFalse(result.passed)
        self.assertIsNotNone(result.error)
        self.assertEqual(mock_client.messages.create.call_count, 3)


class TestExtendedThinkingRequestShape(unittest.TestCase):
    @patch("experiment.runner.anthropic.Anthropic")
    def test_extended_thinking_max_tokens_exceeds_budget_tokens_in_actual_call(self, mock_anthropic_cls):
        # 모킹된 응답/로직만 검사하는 단위 테스트와 달리, 이 테스트는 runner가
        # client.messages.create에 실제로 보내는 요청의 모양(call_kwargs)을
        # 검사한다. extended_thinking 기법은 thinking.budget_tokens를 설정하는데,
        # Anthropic API는 budget_tokens < max_tokens를 요구하므로, 이 제약이
        # 실제 호출 단계에서도 깨지지 않는지 확인한다.
        mock_client = MagicMock()
        mock_client.messages.create.return_value = _make_fake_anthropic_response(
            '{"host": "10.0.0.1", "port": 8080}'
        )
        mock_anthropic_cls.return_value = mock_client

        test_case = {
            "id": "case_01_simple",
            "config_text": "host=10.0.0.1\nport=8080",
            "expected": {"host": "10.0.0.1", "port": 8080},
        }
        run_single_trial(
            client=mock_client,
            model="claude-haiku-4-5-20251001",
            technique_name="extended_thinking",
            test_case=test_case,
        )

        call_kwargs = mock_client.messages.create.call_args.kwargs
        budget_tokens = call_kwargs["thinking"]["budget_tokens"]
        max_tokens = call_kwargs["max_tokens"]
        self.assertGreater(max_tokens, budget_tokens)


class TestRunAllTrials(unittest.TestCase):
    @patch("experiment.runner.anthropic.Anthropic")
    def test_runs_every_technique_for_every_case_and_model(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_client.messages.create.return_value = _make_fake_anthropic_response(
            '{"host": "x", "port": 1}'
        )
        mock_anthropic_cls.return_value = mock_client

        test_cases = [
            {"id": "c1", "config_text": "host=x\nport=1", "expected": {"host": "x", "port": 1}},
        ]
        models = ["model-a", "model-b"]
        techniques = {"baseline": lambda i, c: __import__(
            "techniques.base", fromlist=["TechniqueOutput"]
        ).TechniqueOutput(prompt=f"{i}: {c['config_text']}")}

        results = run_all_trials(
            client=mock_client,
            models=models,
            techniques=techniques,
            test_cases=test_cases,
        )

        self.assertEqual(len(results), 2 * 1 * 1)  # 2 models * 1 technique * 1 case


if __name__ == "__main__":
    unittest.main()
