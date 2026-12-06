"""The computations that the proofs of C-0031 to C-0033, C-0043, C-0050 and C-0051 quote, recomputed. No machine run is needed."""

import importlib.util
import json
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


def saved(name):
    with open(os.path.join(ROOT, "analysis", "results", name), encoding="utf-8") as f:
        return json.load(f)["observed"]


def bits_demand(n, spin=False):
    b = lambda m: m.bit_length()
    base = 2 + sum(b(2 * l + 1) + b((l + 1) ** 2) for l in range(1, n))
    return base + (b(2 * n * n) if spin else b(n * n))


class CountLimits(unittest.TestCase):
    def test_the_unary_count_passes_the_limit(self):
        g = lambda n: 3 * n * n + n
        s = lambda n: 3 * n * n - 1
        q9 = saved("q0009.json")
        for n in (1, 2, 3, 4):
            want = ("HALTED", g(n)) if g(n) <= 32 else ("FAILED", None)
            got = q9["G:%d" % n]
            self.assertEqual((got["status"], got.get("allocations")), want)
            self.assertEqual(q9["S:%d" % n]["status"], "HALTED" if s(n) <= 32 else "FAILED")
            if s(n) <= 32:
                self.assertEqual(q9["S:%d" % n]["allocations"], s(n))
        self.assertEqual((g(3), s(3), g(4), s(4)), (30, 26, 52, 47))
        self.assertTrue(all(g(n + 1) > g(n) and s(n + 1) > s(n) for n in range(1, 5000)))
        self.assertTrue(all(g(n) > 32 and s(n) > 32 for n in range(4, 5000)))

    def test_the_bit_count_passes_the_limit(self):
        q18 = saved("q0018.json")
        for n in range(1, 7):
            for op, spin in (("GB", False), ("SB", True)):
                d = bits_demand(n, spin)
                got = q18["%s:%d" % (op, n)]
                self.assertEqual(got["status"], "HALTED" if d <= 32 else "FAILED")
                if d <= 32:
                    self.assertEqual(got["allocations"], d)
        self.assertEqual((bits_demand(4), bits_demand(5), bits_demand(4, True), bits_demand(5, True)), (27, 36, 28, 37))
        self.assertTrue(all(bits_demand(n + 1) > bits_demand(n) and bits_demand(n + 1, True) > bits_demand(n, True)
                            for n in range(1, 5000)))
        self.assertTrue(all(bits_demand(n) > 32 and bits_demand(n, True) > 32 for n in range(5, 5000)))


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
