import unittest

from acadiar.oracle.model_gateway import GatewayOffline, ModelGateway


class TestOracleOffline(unittest.TestCase):
    def test_gateway_refuses_to_come_online(self):
        gw = ModelGateway(online=True)  # requested online, but contract forbids
        self.assertFalse(gw.online)

    def test_propose_fails_closed(self):
        gw = ModelGateway()
        with self.assertRaises(GatewayOffline):
            gw.propose({"task": "anything"})


if __name__ == "__main__":
    unittest.main()
