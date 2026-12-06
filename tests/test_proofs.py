"""The computations that the proofs of C-0031 to C-0033 quote, recomputed. No machine run is needed."""

import importlib.util
import os
import unittest
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def predict8():
    spec = importlib.util.spec_from_file_location("p8", os.path.join(ROOT, "analysis", "q0008", "predict.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Proofs(unittest.TestCase):
    def test_the_products_that_fit(self):
        fits = [(x, y) for x in range(13) for y in range(13) if x + y + x * y <= 32]
        self.assertEqual(len(fits), 77)
        self.assertTrue(all((x + 1) * (y + 1) <= 33 for x, y in fits))
        self.assertEqual(sum(1 for x in range(13) for y in range(13) if (x + 1) * (y + 1) <= 33), 77)

    def test_the_tuples_do_not_fit(self):
        self.assertEqual(sum(2 ** k for k in range(5)), 31)
        self.assertEqual(sum(2 ** k for k in range(5)) + 2, 33)

    def test_the_two_spin_proof(self):
        m = predict8()
        s, t = m.STATES["S"], m.STATES["T"]
        self.assertEqual(m.energy(s), F(-3, 4))
        self.assertEqual(m.energy(t), F(1, 4))
        self.assertEqual(m.one_spin(s), [[F(1, 2), 0], [0, F(1, 2)]])
        self.assertEqual(m.one_spin(t), m.one_spin(s))
        gap = m.energy(t) - m.energy(s)
        self.assertEqual(gap, 1)
        for v in [F(n, 8) for n in range(-16, 17)]:
            self.assertGreaterEqual(max(abs(v - m.energy(s)), abs(v - m.energy(t))), gap / 2)


if __name__ == "__main__":
    unittest.main()
