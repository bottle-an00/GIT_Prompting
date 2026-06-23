import unittest
from unittest.mock import MagicMock, patch

from experiment.runner import run_single_trial, run_all_trials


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
