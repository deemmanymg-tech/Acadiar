import unittest

from acadiar.transformer.autotrain import TrainingConfig, autonomous_train_and_expand, generate_trained, trained_status
from acadiar.runtime.chat import AcadiarChat


class TestAutonomousTransformerTraining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = autonomous_train_and_expand(TrainingConfig(max_steps=24, d_model=32, n_layers=2, d_ff=64))

    def test_autonomous_training_report(self):
        self.assertTrue(self.report['autonomous_training_completed'])
        self.assertTrue(self.report['autonomous_expansion_completed'])
        self.assertFalse(self.report['frontier_training_claim'])
        self.assertIn('loss_before', self.report)
        self.assertIn('loss_after', self.report)

    def test_trained_status_loads(self):
        status = trained_status()
        self.assertTrue(status['autonomous_training_completed'])

    def test_trained_generation(self):
        text = generate_trained('ACADIAR', max_new_tokens=4)
        self.assertIsInstance(text, str)
        self.assertGreaterEqual(len(text), 7)

    def test_chat_training_status_command(self):
        response = AcadiarChat().ask('transformer trained status')
        self.assertFalse(response.blocked)
        self.assertIn('autonomous_training_completed', response.text)


if __name__ == '__main__':
    unittest.main()
