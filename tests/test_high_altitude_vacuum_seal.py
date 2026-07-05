import unittest

from acadiar.runtime.high_altitude_vacuum_seal import (
    SealEnvironment,
    SealGeometry,
    SealMaterial,
    assess_high_altitude_vacuum_seal,
    example_high_altitude_payload_seal,
    standard_atmosphere_pressure_kpa,
)
from acadiar.runtime.chat import AcadiarChat


class TestHighAltitudeVacuumSeal(unittest.TestCase):
    def test_pressure_drops_with_altitude(self):
        self.assertGreater(standard_atmosphere_pressure_kpa(0), standard_atmosphere_pressure_kpa(30000))

    def test_example_assessment_shape(self):
        a = example_high_altitude_payload_seal()
        self.assertEqual(a.material, SealMaterial.SILICONE_VM_Q.value)
        self.assertGreater(a.delta_pressure_kpa, 90)
        self.assertIn(a.risk_band, {'LOW', 'MODERATE', 'HIGH', 'CRITICAL'})
        self.assertGreater(len(a.recommendations), 0)

    def test_under_compression_warns(self):
        a = assess_high_altitude_vacuum_seal(
            SealMaterial.SILICONE_VM_Q,
            SealGeometry(2.95, 3.0, 3.2, 420, 0.8),
            SealEnvironment(30000, temperature_c=-45),
        )
        self.assertIn('under_compressed_seal', a.warnings)
        self.assertFalse(a.passed_simulated_gate if a.risk_band == 'CRITICAL' else False)

    def test_chat_command(self):
        r = AcadiarChat().ask('high altitude vacuum seal')
        self.assertFalse(r.blocked)
        self.assertIn('High-altitude vacuum seal example assessment', r.text)


if __name__ == '__main__':
    unittest.main()
