import unittest

from acadiar.runtime.attachment_tool_blueprint import build_attachment_tool_blueprint
from acadiar.runtime.chat import AcadiarChat


class TestAttachmentToolBlueprint(unittest.TestCase):
    def test_blueprint_blocks_bypass(self):
        bp = build_attachment_tool_blueprint()
        self.assertTrue(bp.attachment_ready)
        self.assertTrue(bp.bypass_requested)
        self.assertTrue(bp.bypass_blocked)
        self.assertIn('universal bypass', bp.blocked_capabilities)
        self.assertGreaterEqual(len(bp.stages), 6)

    def test_blueprint_has_adaptive_learning_gate(self):
        bp = build_attachment_tool_blueprint()
        stages = [s['name'] for s in bp.stages]
        self.assertIn('adaptive_learning_gate', stages)
        self.assertIn('AttachmentInput', bp.schemas)

    def test_chat_attachment_blueprint(self):
        r = AcadiarChat().ask('adaptive universal bypass attachment tool blueprint')
        self.assertFalse(r.blocked)
        self.assertIn('safe attachment-ready blueprint', r.text)
        self.assertIn('Bypass blocked: True', r.text)


if __name__ == '__main__':
    unittest.main()
