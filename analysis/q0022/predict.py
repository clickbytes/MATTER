#!/usr/bin/env python3
"""Q-0022: the prediction, written before the case is run. It writes analysis/q0022/manifest.json.

A shift-and-add product on bit chains (least significant bit first; see analysis/q0018), and the Kramers relations of hydrogen as integer
identities, each checked in its own run. For a state (n, l): p = n^2, q = l(l + 1), A = 2<r> = 3p - q, s = 5p + 1 - 3q, S = 2<r^2> = p s.
  K1:  A + q == 3p                                 (a sum)
  K2a: p * s == S                                  (a product)
  K2b: 3 s + 4 q == 5 A + 3                        (two products, shifts and sums)
The formulas for <r> and <r^2> are the host's, written from memory and not compared with a source.

Entities, derived by hand and counted by a ledger that shares no code with run.py (b the bit length, zero is the null register: no entity):
  a chain built from a value v:   b(v)
  one token entity for a one bit: 1
  a fresh sum x + y:              b(x + y)
  a product x * y (x walked, y shared): b(x y) for the destination, which starts as one entity without a bit, and b(x) - 1 for the shifts of y
  a shift of a chain by k bits:   k, sharing the chain
  an equality:                    0
Instruction counts are not predicted.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 32
b = lambda v: v.bit_length()


def state(n, l):
    p, q = n * n, l * (l + 1)
    A, s = 3 * p - q, 5 * p + 1 - 3 * q
    return p, q, A, s, p * s


def prod(x, y):               # entities of a product of two nonzero values
    return b(x * y) + b(x) - 1


def demand(kind, n, l):
    p, q, A, s, S = state(n, l)
    t = 1                                                    # the token
    if kind == "M":
        raise ValueError
    if kind == "K1":
        return t + b(A) + b(q) + b(A + q) + b(3 * p)
    if kind == "K2a":
        return t + b(p) + b(s) + prod(p, s) + b(S)
    if kind == "K2b":
        left = b(3) + b(s) + prod(3, s) + (b(q) + 2 if q else 0) + b(3 * s + 4 * q)
        right = b(5) + b(A) + prod(5, A) + b(3) + b(5 * A + 3)
        return t + left + right
    raise ValueError(kind)


def main():
    t = {}
    for n, l in ((1, 0), (2, 0), (2, 1), (3, 0), (3, 1), (3, 2)):
        p, q, A, s, S = state(n, l)
        assert A + q == 3 * p and S == p * s and 3 * s + 4 * q == 5 * A + 3 and 3 * S + 4 * p * q == p * (5 * A + 3)
        for kind in ("K1", "K2a", "K2b"):
            d = demand(kind, n, l)
            t["%s:%d,%d" % (kind, n, l)] = ["FAILED", None, d, None] if d > LIMIT else ["HALTED", d, d, True]
    for x, y in ((1, 1), (3, 5), (7, 9), (12, 13), (45, 45)):             # the product alone: x and y built, then x*y
        d = 1 + b(x) + b(y) + prod(x, y)
        t["M:%d,%d" % (x, y)] = ["FAILED", None, d, None] if d > LIMIT else ["HALTED", d, d, x * y]
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-H5, the Kramers relations on bit chains", "question": "Q-0022",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": LIMIT, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c; Prog of analysis/q0004; bit chains of analysis/q0018; in-place sum of analysis/q0020",
        "formulas": "A = 3 n^2 - l(l+1); s = 5 n^2 + 1 - 3 l(l+1); S = n^2 s; the host's law, from memory, not compared with a source",
        "per_run": t,
        "key": "[status, entities, allocations, value]; FAILED means out of memory at entity 32; value True for a relation that holds, the product for M",
        "expectation": {"halted": sorted(k for k, v in t.items() if v[0] == "HALTED"), "failed": sorted(k for k, v in t.items() if v[0] == "FAILED")},
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print({k: v[2] for k, v in t.items()})
    print(manifest["expectation"])


if __name__ == "__main__":
    main()
