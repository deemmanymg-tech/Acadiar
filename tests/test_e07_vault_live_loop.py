import os
import unittest

from acadiar.galactic.vault_inject import provision_e07_vault, inject_e07_key, verify_e07


class TestE07VaultLiveLoop(unittest.TestCase):
    def test_provision_creates_no_key_and_no_closure(self):
        r = provision_e07_vault()
        self.assertEqual(r.status, 'E07_PROVISIONING_STARTED')
        self.assertFalse(r.provider_key_fingerprint_present)
        self.assertFalse(r.e07_closed)

    def test_mock_injection_never_real_closure(self):
        r = inject_e07_key(mock=True)
        self.assertTrue(r.provider_key_fingerprint_present)
        self.assertFalse(r.e07_closed)
        v = verify_e07(allow_mock=True)
        self.assertEqual(v.status, 'E07_MOCK_REHEARSAL_VERIFIED_NOT_CLOSED')
        self.assertFalse(v.e07_closed)

    def test_missing_env_key_stays_no_go(self):
        old1 = os.environ.pop('PROVIDER_API_KEY', None)
        old2 = os.environ.pop('E07_PROVIDER_KEY', None)
        try:
            r = inject_e07_key(mock=False)
            self.assertIn('MISSING', r.status)
            self.assertFalse(r.e07_closed)
        finally:
            if old1 is not None:
                os.environ['PROVIDER_API_KEY'] = old1
            if old2 is not None:
                os.environ['E07_PROVIDER_KEY'] = old2

if __name__ == '__main__':
    unittest.main()
