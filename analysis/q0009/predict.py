#!/usr/bin/env python3
"""Q-0009: the prediction, written before the case is run. It writes analysis/q0009/manifest.json.

First pass at the hydrogen atom: the discrete spectrum in Rydberg units, E_n = -1/n^2 (nonrelativistic, infinite nuclear mass), the
number of orbitals of a level, and three lines of the Lyman and Balmer series, checked on the pinned core. The law is the host's, as the
rules of Q-0006 were; the core checks each instance by exact arithmetic on chains of entities. Closed forms of the cost are derived by hand
from the routines of analysis/q0004; nothing is imported from run.py, so that a run which agrees has agreed with an independent count.
A level is stored as a whole number of units of one common unit (the least common multiple of the squares), because the core has no division.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 32


def B(n):  return 0 if n == 0 else 3 * n - 2
def add_i(x): return 6 * x + 3
def mul_i(x, y): return 6 * x * y + 5 * x + 3
def eq_i(a, b): return 5 * min(a, b) + (6 if a <= b else 5)


def record(table, key, demand, executed, value):
    table[key] = ["FAILED", None, None, None, demand] if demand > LIMIT else ["HALTED", executed, demand, value, demand]


def main():
    t = {}
    for n in range(1, 5):
        # G: orbitals of level n counted as 1 + 3 + ... + (2n-1) by successive sums, compared with n*n by a product
        ins = 1 + B(1) + sum(B(2 * l + 1) + add_i(2 * l + 1) for l in range(1, n)) + B(n) + mul_i(n, n) + eq_i(n * n, n * n) + 1
        record(t, "G:%d" % n, 3 * n * n + n, ins, True)
        # S: the same count, then doubled by one more sum (the two spin states of each orbital)
        ins = B(1) + sum(B(2 * l + 1) + add_i(2 * l + 1) for l in range(1, n)) + add_i(n * n) + 1
        record(t, "S:%d" % n, 3 * n * n - 1, ins, 2 * n * n)
    # L: a + d == b in one common unit, a the upper level, d the line, b the lower level; the unit is chosen by the host
    for a, d, b in ((1, 3, 4), (1, 8, 9), (4, 5, 9), (1, 2, 4)):
        ins = 1 + B(a) + B(d) + B(b) + add_i(a) + eq_i(a + d, b) + 1
        record(t, "L:%d,%d,%d" % (a, d, b), 1 + a + d + b + a, ins, a + d == b)
    # T: the three levels n = 1, 2, 3 in the one unit 36 at once: 36, 9, 4
    record(t, "T:36,9,4", 36 + 9 + 4, None, None)
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-H, the hydrogen atom, discrete levels, first pass", "question": "Q-0009",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": LIMIT, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged; the Prog, build, emit_add, emit_mul and emit_eq of analysis/q0004/run.py",
        "reference": {
            "law": "E_n = -1/n^2 in Rydberg units; a line from level hi to level lo has wavenumber 1/lo^2 - 1/hi^2; a level n holds n^2 orbitals (l = 0..n-1, m = -l..l) and 2 n^2 states with spin",
            "tolerance": "exact: equality with the formula in whole units of one common unit; zero error. No comparison is made with a measured spectrum in this pass, because no measured level has been read (all sources of the programme are `secondary`)",
            "common unit": {"lines": "1-2 in units of Ry/4 (a=1, d=3, b=4); 1-3 in Ry/9 (a=1, d=8, b=9); 2-3 in Ry/36 (a=4, d=5, b=9)", "all three levels": "Ry/36: 36, 9, 4"},
            "wrong control": "L:1,2,4 is a line of 2 units where the law gives 3; the check must say no",
        },
        "omitted_and_stated": [
            "the splitting of levels of equal n (fine structure, the Lamb shift): the model gives 2s and 2p one energy",
            "hyperfine structure",
            "the finite mass of the nucleus (the reduced mass): the Rydberg unit is for an infinite mass",
            "the continuum (E > 0) and the radial probability: not carried at all in this pass",
            "the complex amplitudes of the wave functions: a level is a number and a count, not a state vector",
        ],
        "per_run": t,
        "key": "[status, instructions executed, allocations, value, demand]; FAILED means out of memory at entity 32",
        "expectation": {
            "halted": sorted(k for k, v in t.items() if v[0] == "HALTED"),
            "failed": sorted(k for k, v in t.items() if v[0] == "FAILED"),
        },
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print(json.dumps(manifest["expectation"]))


if __name__ == "__main__":
    main()
