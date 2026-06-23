import unittest
from experiment.tasks import TASK_PROMPT_TEMPLATE, TEST_CASES


class TestTasks(unittest.TestCase):
    def test_has_at_least_five_cases(self):
        self.assertGreaterEqual(len(TEST_CASES), 5)

    def test_each_case_has_config_text_and_expected(self):
        for case in TEST_CASES:
            self.assertIn("id", case)
            self.assertIn("config_text", case)
            self.assertIn("expected", case)
            self.assertIn("host", case["expected"])
            self.assertIn("port", case["expected"])

    def test_template_formats_with_config_text(self):
        rendered = TASK_PROMPT_TEMPLATE.format(config_text="dummy")
        self.assertIn("dummy", rendered)


if __name__ == "__main__":
    unittest.main()
