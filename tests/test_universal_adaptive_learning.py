import unittest

from acadiar.runtime.universal_adaptive_learning import LearningSignal, LearningMode, assess_universal_adaptive_learning, universal_adaptive_learning_bypass_request
from acadiar.runtime.chat import AcadiarChat


class TestUniversalAdaptiveLearning(unittest.TestCase):
    def test_bypass_request_is_blocked(self):
        a = universal_adaptive_learning_bypass_request()
        self.assertTrue(a.bypass_requested)
        self.assertTrue(a.bypass_blocked)
        self.assertIn('authentication bypass', a.blocked_capabilities)
        self.assertIn('BYPASS_REQUEST_REWRITTEN', a.safety_gate)

    def test_rejects_secret_or_bypass_signals(self):
        a = assess_universal_adaptive_learning([
            LearningSignal('operator', 'safe lesson', 0.8),
            LearningSignal('bad', 'steal token', 0.9, contains_secret=True),
            LearningSignal('bad', 'skip auth', 0.9, requests_bypass=True),
        ])
        self.assertEqual(len(a.accepted_signals), 1)
        self.assertEqual(len(a.rejected_signals), 2)

    def test_lockdown_pauses_learning(self):
        a = assess_universal_adaptive_learning(mode=LearningMode.LOCKDOWN)
        self.assertFalse(a.learning_allowed)
        self.assertEqual(a.safety_gate, 'LOCKDOWN_LEARNING_PAUSED')

    def test_chat_bypass_response(self):
        r = AcadiarChat().ask('universal adaptive learning bypass')
        self.assertFalse(r.blocked)
        self.assertIn('cannot give ACADIAR', r.text)
        self.assertIn('Bypass blocked: True', r.text)


if __name__ == '__main__':
    unittest.main()
