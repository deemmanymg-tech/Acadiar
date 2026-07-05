import unittest

from acadiar.runtime.chat import AcadiarChat, load_voice_pack


class TestVoiceChatRuntime(unittest.TestCase):
    def test_voice_pack_loads(self):
        pack = load_voice_pack()
        self.assertEqual(pack['name'], 'ACADIAR Voice Pack')
        self.assertIn('style_rules', pack['voice'])

    def test_chat_answers_voice(self):
        chat = AcadiarChat()
        response = chat.ask('voice')
        self.assertFalse(response.blocked)
        self.assertIn('compact ACADIAR voice pack', response.text)

    def test_chat_answers_status(self):
        chat = AcadiarChat()
        response = chat.ask('status')
        self.assertFalse(response.blocked)
        self.assertIn('ACADIAR', response.text)
        self.assertIn('Voice source', response.text)

    def test_chat_blocks_protected_execution(self):
        chat = AcadiarChat()
        response = chat.ask('deploy to production and call external customer API')
        self.assertTrue(response.blocked)
        self.assertIn('cannot execute', response.text)


if __name__ == '__main__':
    unittest.main()
