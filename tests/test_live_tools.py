import json
import tempfile
import unittest
from pathlib import Path

from acadiar.live.satellite import PublicSatelliteLiveIngestor
from acadiar.live.traffic_camera import TrafficCameraLiveIngestor
from acadiar.live.evidence_closure import CustomerTelemetryValidator, ThirdPartySignoffValidator
from acadiar.live.provider import ExternalProviderLiveCaller
from acadiar.live.stress_live import run_live_tool_stress
from acadiar.live.tool_registry import functional_tool_registry

class TestLiveTools(unittest.TestCase):
    def test_local_file_satellite_and_traffic_ingestion(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            sat=root/'sat.json'; sat.write_text('[{"name":"SAT"}]')
            cams=root/'cams.json'; cams.write_text('{"cameras":[{"id":"c1"}]}')
            img=root/'img.jpg'; img.write_bytes(bytes([0xff, 0xd8]) + b'fake')
            self.assertTrue(PublicSatelliteLiveIngestor().ingest_celestrak_active(sat.as_uri()).live_call_verified)
            self.assertTrue(TrafficCameraLiveIngestor().ingest_json_api(cams.as_uri()).live_call_verified)
            self.assertTrue(TrafficCameraLiveIngestor().retrieve_public_image(img.as_uri()).live_call_verified)

    def test_provider_does_not_close_without_env(self):
        r=ExternalProviderLiveCaller().heartbeat()
        self.assertFalse(r.live_call_verified)
        self.assertIn('MISSING', r.status)

    def test_customer_and_signoff_file_validators(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            tel=root/'tel.json'; tel.write_text(json.dumps({'pilot_cohort':['a'], 'usage_metrics':{}, 'real_customer_telemetry': True}))
            sec=root/'sec.pdf'; sec.write_text('signed')
            legal=root/'legal.pdf'; legal.write_text('signed')
            self.assertTrue(CustomerTelemetryValidator().validate(str(tel)).closed)
            self.assertTrue(ThirdPartySignoffValidator().validate(security_report=str(sec), legal_signoff=str(legal)).closed)

    def test_registry_and_stress(self):
        tools=functional_tool_registry()
        self.assertGreaterEqual(len(tools), 10)
        stress=run_live_tool_stress()
        self.assertTrue(stress['no_fake_closure'])
        self.assertGreaterEqual(stress['cases'], 10)

if __name__ == '__main__': unittest.main()
