import unittest

from acadiar.runtime.program_vicinity_voice import program_vicinity_scan
from acadiar.runtime.chat import AcadiarChat


class TestProgramVicinityVoice(unittest.TestCase):
    def test_program_scan_shape(self):
        report = program_vicinity_scan(include_processes=False)
        self.assertIn('local_process_names', report.scan_scope)
        self.assertGreater(report.acadiar_modules_count, 10)
        self.assertIn('network reconnaissance', report.blocked_capabilities)
        self.assertTrue(report.voice_summary.startswith('Program vicinity scan complete'))

    def test_chat_program_scan(self):
        r = AcadiarChat().ask('program vicinity')
        self.assertFalse(r.blocked)
        self.assertIn('AI system voice', r.text)
        self.assertIn('Boundary', r.text)


if __name__ == '__main__':
    unittest.main()
