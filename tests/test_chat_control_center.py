import tempfile
import unittest
from pathlib import Path

from acadiar.runtime.chat_control_center import UnifiedChatControlCenter


class TestChatControlCenter(unittest.TestCase):
    def test_controls_status_and_toggle_safe_control(self):
        with tempfile.TemporaryDirectory() as d:
            c = UnifiedChatControlCenter(Path(d) / 'state.json')
            r = c.handle('/control deep_logic_mode on')
            self.assertFalse(r['response']['blocked'])
            self.assertTrue(c.controls.deep_logic_mode)
            self.assertIn('deep_logic_mode', c.controls_text())

    def test_high_risk_control_cannot_enable_from_chat(self):
        with tempfile.TemporaryDirectory() as d:
            c = UnifiedChatControlCenter(Path(d) / 'state.json')
            r = c.set_control('external_actions_enabled', True)
            self.assertFalse(r['ok'])
            self.assertFalse(c.controls.external_actions_enabled)

    def test_normal_chat_still_works(self):
        with tempfile.TemporaryDirectory() as d:
            c = UnifiedChatControlCenter(Path(d) / 'state.json')
            r = c.handle('who are you')
            self.assertEqual(r['type'], 'chat')
            self.assertIn('ACADIAR', r['response']['text'])

    def test_html_written(self):
        with tempfile.TemporaryDirectory() as d:
            c = UnifiedChatControlCenter(Path(d) / 'state.json')
            path = c.write_html(Path(d) / 'ui.html')
            self.assertTrue(Path(path).exists())
            self.assertIn('ACADIAR Chat Control Center', Path(path).read_text())


if __name__ == '__main__':
    unittest.main()
