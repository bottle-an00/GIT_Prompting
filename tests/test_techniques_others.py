import unittest

from techniques import (
    baseline,
    positional_bias,
    prefilling,
    extended_thinking,
    plan_mode,
    self_verification,
    few_shot,
    role_prompting,
    plain_cot,
    markdown_headers,
    multilayer_context,
)

CTX = {"config_text": "host=1.2.3.4\nport=8080"}
BASE = "host와 port를 추출해 JSON으로 반환해줘"


class TestBaseline(unittest.TestCase):
    def test_baseline_is_plain_concatenation(self):
        result = baseline.apply(BASE, CTX)
        self.assertIn(BASE, result.prompt)
        self.assertIn(CTX["config_text"], result.prompt)
        self.assertIsNone(result.system)
        self.assertIsNone(result.prefill)


class TestPositionalBias(unittest.TestCase):
    def test_data_comes_before_instruction(self):
        result = positional_bias.apply(BASE, CTX)
        data_pos = result.prompt.find(CTX["config_text"])
        instruction_pos = result.prompt.find(BASE)
        self.assertGreaterEqual(data_pos, 0)
        self.assertGreaterEqual(instruction_pos, 0)
        self.assertLess(data_pos, instruction_pos)


class TestPrefilling(unittest.TestCase):
    def test_sets_prefill_token(self):
        result = prefilling.apply(BASE, CTX)
        self.assertIsNotNone(result.prefill)
        self.assertTrue(result.prefill.strip().startswith("{"))


class TestExtendedThinking(unittest.TestCase):
    def test_sets_thinking_param(self):
        result = extended_thinking.apply(BASE, CTX)
        self.assertIn("thinking", result.extra_params)
        self.assertEqual(result.extra_params["thinking"]["type"], "enabled")

    def test_max_tokens_exceeds_budget_tokens(self):
        result = extended_thinking.apply(BASE, CTX)
        budget_tokens = result.extra_params["thinking"]["budget_tokens"]
        max_tokens = result.extra_params["max_tokens"]
        self.assertGreater(max_tokens, budget_tokens)


class TestPlanMode(unittest.TestCase):
    def test_adds_plan_first_instruction(self):
        result = plan_mode.apply(BASE, CTX)
        self.assertIn("계획", result.prompt)


class TestSelfVerification(unittest.TestCase):
    def test_adds_verification_instruction(self):
        result = self_verification.apply(BASE, CTX)
        self.assertIn("검증", result.prompt)


class TestFewShot(unittest.TestCase):
    def test_adds_example_tags(self):
        result = few_shot.apply(BASE, CTX)
        self.assertIn("<example>", result.prompt)
        self.assertGreaterEqual(result.prompt.count("<example>"), 2)


class TestRolePrompting(unittest.TestCase):
    def test_sets_system_role(self):
        result = role_prompting.apply(BASE, CTX)
        self.assertIsNotNone(result.system)
        self.assertGreater(len(result.system), 0)


class TestPlainCot(unittest.TestCase):
    def test_adds_step_by_step_instruction(self):
        result = plain_cot.apply(BASE, CTX)
        self.assertIn("단계", result.prompt)


class TestMarkdownHeaders(unittest.TestCase):
    def test_uses_markdown_headers_not_xml(self):
        result = markdown_headers.apply(BASE, CTX)
        self.assertIn("## ", result.prompt)
        self.assertNotIn("<task>", result.prompt)


class TestMultilayerContext(unittest.TestCase):
    def test_puts_rules_in_system_prompt(self):
        result = multilayer_context.apply(BASE, CTX)
        self.assertIsNotNone(result.system)
        self.assertIn(CTX["config_text"], result.prompt)


if __name__ == "__main__":
    unittest.main()
