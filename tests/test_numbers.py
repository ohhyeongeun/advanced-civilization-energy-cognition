"""Recompute headline numbers cited in paper.md from physical constants.
Verifies arithmetic only, not feasibility of hypothetical technologies."""
import math, unittest
C = 299_792_458.0
KB = 1.380649e-23
SIGMA = 5.670374419e-8
class TestNumbers(unittest.TestCase):
    def test_mass_energy_1kg(self):
        e = C**2
        self.assertAlmostEqual(e/1e16, 8.99, delta=0.01)
        self.assertAlmostEqual(e/3.6e15, 25.0, delta=0.1)  # TWh
    def test_matter_conversion_rate(self):
        # 50% efficiency: mdot = P/(0.5 c^2); 1 GW for one day in grams
        g_per_day = 1e9/(0.5*C**2)*86400*1000
        self.assertAlmostEqual(g_per_day, 1.92, delta=0.01)
        self.assertAlmostEqual(g_per_day*1e9/1e6, 1920, delta=5)  # 1 EW, tonnes/day
    def test_landauer_300k(self):
        e = KB*300*math.log(2)
        self.assertAlmostEqual(e/1e-21, 2.87, delta=0.01)
        self.assertAlmostEqual(1/e/1e20, 3.48, delta=0.01)
    def test_radiator_300k(self):
        self.assertAlmostEqual(SIGMA*300**4, 459, delta=1)
if __name__ == "__main__":
    unittest.main()
