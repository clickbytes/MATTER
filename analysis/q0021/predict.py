#!/usr/bin/env python3
"""Q-0021: the prediction, written before the case is run. It writes analysis/q0021/manifest.json.

A looped orbital count that stores no target: the accumulator (1) and the addend chain (1) are rewritten in place, the constant 2 is a chain
of two entities, and the loop ends when the accumulator equals the host's n*n, which the comparison needs anyway. Each pass adds 2 to the
addend and the addend to the accumulator, both in place (the in-place sum of analysis/q0020). Demand, by hand, with b the bit length:
  1 token + b(n^2) accumulator + b(2n - 1) addend + 2 the constant + b(n^2) the host's n^2.
Nothing is imported from run.py. Instruction counts are not predicted.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 32
b = lambda m: m.bit_length()


def ip4(n): return 1 + b(n * n) + b(2 * n - 1) + 2 + b(n * n)


def main():
    ns = (1, 2, 3, 4, 8, 16, 40, 44, 45, 46, 47)
    t = {}
    for n in ns:
        d = ip4(n)
        t["IP4:%d" % n] = ["FAILED", None, d, None] if d > LIMIT else ["HALTED", d, d, True]
    first = next(n for n in range(1, 10 ** 4) if ip4(n) > LIMIT)
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-H4, the orbital count by a loop that ends on the answer", "question": "Q-0021",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": LIMIT, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c with its line buffer enlarged (the correction of this iteration); Prog of analysis/q0004; the bit chains of analysis/q0018 and the in-place sum of analysis/q0020",
        "first_failing_level": first,
        "per_run": t,
        "key": "[status, entities, allocations, value]; FAILED means out of memory at entity 32",
        "expectation": {"halted": sorted(k for k, v in t.items() if v[0] == "HALTED"), "failed": sorted(k for k, v in t.items() if v[0] == "FAILED")},
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print(first, {k: v[2] for k, v in t.items()})


if __name__ == "__main__":
    main()
