#!/usr/bin/env python3
"""Q-0020: the prediction, written before the case is run. It writes analysis/q0020/manifest.json.

The orbital counts of Q-0018 again, with a sum done in place on bit chains (least significant bit first, label 0 the next bit, label 1 a
token for a one, null for a zero). IP1: the accumulator is rewritten bit by bit, an entity is appended only to grow it, and the addend
2l + 1 is built fresh each time. IP2: as IP1, and the one addend chain is rewritten too, so it only grows. The demand is derived by hand
from this description and imports nothing from run.py. Instruction counts are not predicted.

  demand IP1 (n) = 1 token + b(n^2) accumulator + sum over l = 1..n-1 of b(2l + 1) fresh addends + b(n^2) the host's n^2 for the comparison
  demand IP2 (n) = 1 token + b(n^2) accumulator + b(2n - 1) the one addend chain (n >= 2) + b(n^2) the host's n^2
with b the bit length. For n = 1 there is no addend.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 32
b = lambda m: m.bit_length()


def ip1(n): return 1 + b(n * n) + sum(b(2 * l + 1) for l in range(1, n)) + b(n * n)
def ip2(n): return 1 + b(n * n) + (b(2 * n - 1) if n >= 2 else 0) + b(n * n)


def main():
    first_fail = {"IP1": next(n for n in range(1, 10 ** 4) if ip1(n) > LIMIT), "IP2": next(n for n in range(1, 10 ** 4) if ip2(n) > LIMIT)}
    ns = sorted(set(range(1, 9)) | {first_fail["IP1"] - 1, first_fail["IP1"], first_fail["IP2"] - 1, first_fail["IP2"]})
    t = {}
    for n in ns:
        for op, f in (("IP1", ip1), ("IP2", ip2)):
            d = f(n)
            t["%s:%d" % (op, n)] = ["FAILED", None, d, None] if d > LIMIT else ["HALTED", d, d, True]
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-H3, the orbital counts with a sum done in place", "question": "Q-0020",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": LIMIT, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged; Prog of analysis/q0004/run.py; the bit-chain representation of analysis/q0018",
        "first_failing_level": first_fail,
        "reference_levels_of_0_19": {"unary": 3, "bits": 4},
        "per_run": t,
        "key": "[status, entities, allocations, value]; FAILED means out of memory at entity 32; the value is that the accumulator equals the host's n*n",
        "expectation": {"halted": sorted(k for k, v in t.items() if v[0] == "HALTED"), "failed": sorted(k for k, v in t.items() if v[0] == "FAILED")},
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print(first_fail, {k: v[2] for k, v in t.items()})


if __name__ == "__main__":
    main()
