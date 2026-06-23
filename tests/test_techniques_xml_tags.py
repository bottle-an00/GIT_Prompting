import unittest
from techniques.xml_tags import apply


class TestXmlTags(unittest.TestCase):
    def test_wraps_task_and_data_in_xml_tags(self):
        result = apply("host와 port를 추출해줘", {"config_text": "host=1.2.3.4"})
        self.assertIn("<task>", result.prompt)
        self.assertIn("</task>", result.prompt)
        self.assertIn("<data>", result.prompt)
        self.assertIn("host=1.2.3.4", result.prompt)

    def test_does_not_set_system_or_prefill(self):
        result = apply("base", {"config_text": "x"})
        self.assertIsNone(result.system)
        self.assertIsNone(result.prefill)
        self.assertEqual(result.extra_params, {})


if __name__ == "__main__":
    unittest.main()
