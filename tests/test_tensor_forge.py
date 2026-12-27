import unittest
from tensor_forge.core import check_compatible, convert

class TestTensorForge(unittest.TestCase):
    def test_energy_and_force_identities(self):
        self.assertTrue(check_compatible("kg*m/s^2", "N")["compatible"])
        self.assertTrue(check_compatible("N*m", "J")["compatible"])
        self.assertTrue(check_compatible("V*A", "W")["compatible"])
        self.assertTrue(check_compatible("kg*m^2/s^3", "W")["compatible"])
        self.assertFalse(check_compatible("N", "J")["compatible"])

    def test_conversions(self):
        self.assertAlmostEqual(convert(1.0, "kWh", "J"), 3.6e6, places=2)
        self.assertAlmostEqual(convert(1.0, "eV", "J"), 1.602176634e-19, places=28)
        with self.assertRaises(ValueError):
            convert(1.0, "m", "s")
