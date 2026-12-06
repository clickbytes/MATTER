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


def set_partitions(n):
    """Every partition of 0..n-1, as a block number for each state, with blocks numbered in order of first appearance."""
    def rec(i, blocks):
        if i == n:
            yield list(blocks)
            return
        for b in range(max(blocks, default=-1) + 2):
            blocks.append(b)
            yield from rec(i + 1, blocks)
            blocks.pop()
    yield from rec(0, [])


class AutomatonProof(unittest.TestCase):
    def test_a_congruence_keeps_the_language(self):
        spec = importlib.util.spec_from_file_location("p15", os.path.join(ROOT, "analysis", "q0015", "predict.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        partitions = list(set_partitions(6))
        self.assertEqual(len(partitions), 203)
        congruences = keep_not_congruence = 0
        for block in partitions:
            merged = [(i, j) for i in range(6) for j in range(i + 1, 6) if block[i] == block[j]]
            keeps = all(m.equivalent(i, j) for i, j in merged)
            congruent = m.first_violation(block) is None
            if congruent:
                congruences += 1
                self.assertTrue(keeps, block)
            elif keeps:
                keep_not_congruence += 1
        self.assertGreater(congruences, 0)
        self.assertGreater(keep_not_congruence, 0)
        self.assertTrue(m.equivalent(1, 2) and m.first_violation([0, 1, 1, 3, 4, 5]) is not None)
        self.assertEqual((congruences, keep_not_congruence), self.counts)

    counts = (3, 1)
