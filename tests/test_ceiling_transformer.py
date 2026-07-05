import unittest

from acadiar.transformer.autotrain import ceiling_status, generate_ceiling


class TestCeilingTransformer(unittest.TestCase):
    def test_ceiling_status_shape(self):
        status = ceiling_status()
        self.assertIn('version', status)
        if status.get('ceiling_expansion_completed'):
            self.assertGreaterEqual(status['training_config']['d_model'], 64)
            self.assertGreaterEqual(status['training_config']['n_layers'], 4)
            self.assertIn('ceiling_basis', status)

    def test_ceiling_generate_returns_text(self):
        text = generate_ceiling('ACADIAR', max_new_tokens=2)
        self.assertIsInstance(text, str)
        self.assertGreaterEqual(len(text), 7)


if __name__ == '__main__':
    unittest.main()
