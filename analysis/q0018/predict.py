#!/usr/bin/env python3
"""Q-0018: the prediction, written before the case is run. It writes analysis/q0018/manifest.json.

The runs of Q-0009 again with a number stored as a chain of its bits, least significant first: one entity per bit, label 0 the next bit,
label 1 a token for a one and null for a zero; zero is the null register. A sum walks both chains with a carry and allocates one entity
per bit of the result; an equality allocates nothing. Nothing is deallocated. The demand of a run is its entities, derived by hand from
this description; it imports nothing from run.py. Instruction counts are NOT predicted here (the path through the sum depends on the
bits and no closed form was derived), so the check is on status, entities and value.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 32


def bits(n): return n.bit_length()


def record(t, key, demand, value):
    t[key] = ["FAILED", None, demand, None] if demand > LIMIT else ["HALTED", demand, demand, value]


def count_demand(n):
    """The token, the first 1, then for l = 1..n-1 the chain 2l+1 and the sum (l+1)^2."""
    return 1 + 1 + sum(bits(2 * l + 1) + bits((l + 1) ** 2) for l in range(1, n))


def main():
    t = {}
    for n in range(1, 7):
        record(t, "GB:%d" % n, count_demand(n) + bits(n * n), True)           # then the host's n*n built and compared
        record(t, "SB:%d" % n, count_demand(n) + bits(2 * n * n), 2 * n * n)  # then acc + acc
    for a, d, b in ((1, 3, 4), (1, 8, 9), (4, 5, 9), (1, 2, 4), (9, 27, 36), (4, 32, 36)):
        record(t, "LB:%d,%d,%d" % (a, d, b), 1 + bits(a) + bits(d) + bits(b) + bits(a + d), a + d == b)
    lv = bits(36) + bits(9) + bits(4)
    record(t, "TB:levels", 1 + lv, True)                                        # the three levels held, nothing checked
    record(t, "TB:one", 1 + lv + bits(5) + bits(9), True)                        # and the line 2-3, 4 + 5 == 9
    record(t, "TB:all", 1 + lv + bits(27) + bits(32) + bits(5) + bits(36) + bits(36) + bits(9), True)   # and all three lines
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-H2, the hydrogen levels in a bit-chain encoding", "question": "Q-0018",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": LIMIT, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged; Prog of analysis/q0004/run.py",
        "representation": "a number is a chain of entities, label 0 the next higher bit (null at the top), label 1 a token entity for a one and null for a zero; the top entity of a nonzero number is a one; zero is the null register",
        "host_work": "the law, the unit, the product n*n (the core has no multiplication in this encoding), writing the input chains, decoding the final chain",
        "per_run": t,
        "key": "[status, entities, allocations, value]; FAILED means out of memory at entity 32; GB: orbitals 1+3+..+(2n-1) equal to the host's n*n; SB: the same doubled; LB: a + d == b in one unit; TB: the three levels 36, 9, 4 held, with none, one (2-3) or all three line checks",
        "expectation": {"halted": sorted(k for k, v in t.items() if v[0] == "HALTED"),
                        "failed": sorted(k for k, v in t.items() if v[0] == "FAILED")},
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print(json.dumps(manifest["expectation"]))
    print({k: v[2] for k, v in t.items()})


if __name__ == "__main__":
    main()
