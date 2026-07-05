import unittest

from acadiar.transformer.autotrain import max_expansion_status, generate_max_expanded
from acadiar.runtime.chat import AcadiarChat


class TestMaxTransformerExpansion(unittest.TestCase):
    def test_max_expansion_status_exists_after_run(self):
        status = max_expansion_status()
        self.assertIn('version', status)

    def test_max_generation_returns_text_if_model_exists_or_builds(self):
        text = generate_max_expanded('ACADIAR', max_new_tokens=3)
        self.assertIsInstance(text, str)
        self.assertGreaterEqual(len(text), 7)

    def test_chat_max_status(self):
        response = AcadiarChat().ask('max expansion status')
        self.assertFalse(response.blocked)
        self.assertIn('v16.39-max-transformer-expansion', response.text)


if __name__ == '__main__':
    unittest.main()
