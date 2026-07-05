import unittest

from acadiar.transformer import CharTokenizer, TinyDecoderTransformer, TransformerConfig
from acadiar.transformer.runtime import build_seed_transformer, generate_from_seed, transformer_status
from acadiar.runtime.chat import AcadiarChat


class TestTransformerRuntime(unittest.TestCase):
    def test_tokenizer_round_trip(self):
        tok = CharTokenizer.from_text('acadiar')
        self.assertEqual(tok.decode(tok.encode('acadiar')), 'acadiar')

    def test_forward_shape(self):
        tok = CharTokenizer.from_text('acadiar transformer')
        model = TinyDecoderTransformer(TransformerConfig(vocab_size=tok.vocab_size, context_size=16, d_model=16, n_heads=4, n_layers=1, d_ff=32), tokenizer=tok)
        logits = model.forward(tok.encode('aca'))
        self.assertEqual(len(logits), 3)
        self.assertEqual(len(logits[-1]), tok.vocab_size)

    def test_seed_transformer_status(self):
        status = build_seed_transformer()
        self.assertTrue(status['is_transformer_architecture'])
        self.assertFalse(status['trained_frontier_model'])
        self.assertGreater(status['vocab_size'], 10)

    def test_generation_returns_text(self):
        out = generate_from_seed('ACADIAR', max_new_tokens=4)
        self.assertIsInstance(out, str)
        self.assertGreaterEqual(len(out), len('ACADIAR'))

    def test_chat_transformer_command(self):
        response = AcadiarChat().ask('transformer')
        self.assertFalse(response.blocked)
        self.assertIn('transformer scaffold is active', response.text)


if __name__ == '__main__':
    unittest.main()
