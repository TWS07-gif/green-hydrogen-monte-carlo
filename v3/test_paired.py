import unittest
from paired_monte_carlo import simulate, quantile

class TestPaired(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(simulate(20, 42), simulate(20, 42))

    def test_pairing(self):
        old,new,paired=simulate(20,42)
        self.assertEqual(len(paired),20)
        for a,b,c in zip(old,new,paired):
            self.assertAlmostEqual(b-a,c)

    def test_quantile_interpolation(self):
        self.assertEqual(quantile([0,10],.5),5)
