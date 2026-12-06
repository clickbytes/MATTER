#!/usr/bin/env python3
"""Q-0004: the prediction, written before the case is run. It writes analysis/q0004/manifest.json.

It holds the closed forms of the cost of each routine, derived by hand from the routines described in the manifest, and
the exact value of each operation by Python integers and fractions. It imports nothing from run.py and shares no code with
the encoder, so that a run which agrees with it has agreed with an independent count.
"""
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 32


def B(n):                      # instructions to build a chain of n entities in a register
    return 0 if n == 0 else 3 * n - 2


def add_i(x):  return 6 * x + 3                 # the add routine, x the length of the chain it walks
def mul_i(x, y): return 6 * x * y + 5 * x + 3   # x the chain it walks, y the chain it adds each time
def eq_i(a, b): return 5 * min(a, b) + (6 if a <= b else 5)
def le_i(a, b): return 5 * min(a, b) + 5


def record(table, key, demand, executed, allocations, value):
    """OOM when the demand for entities is more than the 32 of the core, and then no value is claimed."""
    table[key] = ["FAILED", None, None, None, demand] if demand > LIMIT else ["HALTED", executed, allocations, value, demand]


def main():
    t = {}
    for x, y in itertools.product(range(13), repeat=2):
        k = "%d,%d" % (x, y)
        record(t, "N-add:" + k, 2 * x + y, B(x) + B(y) + add_i(x) + 1, 2 * x + y, x + y)
        record(t, "N-mul:" + k, x + y + x * y, B(x) + B(y) + mul_i(x, y) + 1, x + y + x * y, x * y)
        record(t, "N-eq:" + k, x + y + 1, 1 + B(x) + B(y) + eq_i(x, y) + 1, x + y + 1, x == y)
        record(t, "N-le:" + k, x + y + 1, 1 + B(x) + B(y) + le_i(x, y) + 5 - 5 + 1, x + y + 1, x <= y)
    for a, b, c, d in itertools.product(range(4), repeat=4):       # integers as differences: (a - b) and (c - d)
        k = "%d,%d,%d,%d" % (a, b, c, d)
        builds = a + b + c + d
        bi = B(a) + B(b) + B(c) + B(d)
        record(t, "Z-add:" + k, builds + 2 + a + b + 1, bi + 6 + 4 + add_i(a) + add_i(b) + 3 + 1, builds + 2 + a + b + 1, (a - b) + (c - d))
        mul_alloc = builds + 2 + a * c + b * d + a * c + a * d + b * c + a * d + 1
        mul_ins = bi + 6 + 4 + mul_i(a, c) + mul_i(b, d) + add_i(a * c) + mul_i(a, d) + mul_i(b, c) + add_i(a * d) + 3 + 1
        record(t, "Z-mul:" + k, mul_alloc, mul_ins, mul_alloc, (a - b) * (c - d))
        p1n2, p2n1 = a + d, c + b
        eq_alloc = 1 + builds + 2 + a + c
        record(t, "Z-eq:" + k, eq_alloc, 1 + bi + 6 + 4 + add_i(a) + add_i(c) + eq_i(p1n2, p2n1) + 1, eq_alloc, (a - b) == (c - d))
    for p, q, r, s in itertools.product(range(4), range(1, 5), range(4), range(1, 5)):   # positive rationals p/q and r/s
        k = "%d,%d,%d,%d" % (p, q, r, s)
        builds, bi = p + q + r + s, B(p) + B(q) + B(r) + B(s)
        al = builds + 2 + p * s + r * q + p * s + q * s + 1
        ins = bi + 6 + 4 + mul_i(p, s) + mul_i(r, q) + add_i(p * s) + mul_i(q, s) + 3 + 1
        record(t, "Q-add:" + k, al, ins, al, [p * s + r * q, q * s])
        al = builds + 2 + p * r + q * s + 1
        ins = bi + 6 + 4 + mul_i(p, r) + mul_i(q, s) + 3 + 1
        record(t, "Q-mul:" + k, al, ins, al, [p * r, q * s])
        al = 1 + builds + 2 + p * s + r * q
        ins = 1 + bi + 6 + 4 + mul_i(p, s) + mul_i(r, q) + eq_i(p * s, r * q) + 1
        record(t, "Q-eq:" + k, al, ins, al, p * s == r * q)

    ops = sorted({k.split(":")[0] for k in t})
    summary = {}
    for op in ops:
        rows = [(k, v) for k, v in t.items() if k.startswith(op + ":")]
        ok = [v for _, v in rows if v[0] == "HALTED"]
        bad = sorted([(v[4], k.split(":")[1]) for k, v in rows if v[0] == "FAILED"])
        summary[op] = {"runs": len(rows), "halted": len(ok), "oom": len(rows) - len(ok),
                       "executed_in_total_of_halted": sum(v[1] for v in ok),
                       "smallest_failing_by_demand": [list(b) for b in bad[:3]]}
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-D, the numbers half", "question": "Q-0004",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": LIMIT, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged",
        "representation": {
            "natural": "a chain of n entities, each with label 0 pointing to the next and the last to null; zero is the null register; the successor of x is one new entity whose label 0 is x, so it shares the whole of x",
            "integer": "a pair entity (label 0 a natural p, label 1 a natural n) meaning p - n; not reduced, so one integer has many pairs",
            "rational": "a pair entity (label 0 a natural, label 1 a natural) meaning the numerator over the denominator, a positive rational; not reduced",
            "the result of a comparison": "a token entity allocated first: the result register holds the token when the relation holds and null when it does not"},
        "routines": {
            "build n": "the host writes n entities in a register: NEW, then NEW, SET next, COPY for each further one: 3n - 2 instructions, none for zero; this is the input encoding and is the host's",
            "add(x, y)": "COPY dst,y; COPY c,x; loop while c is not null: NEW t; SET t,0,dst; COPY dst,t; GET c,c,0. It allocates len(x) entities and shares y: 6 len(x) + 3 instructions",
            "mul(x, y)": "dst starts null; for each entity of x, for each entity of y, prepend one new entity to dst. It allocates len(x) len(y) entities: 6 len(x) len(y) + 5 len(x) + 3 instructions",
            "eq(x, y)": "walk both chains together; the token if both end together: 5 min(len x, len y) + 6 instructions when len x <= len y, and 5 min + 5 otherwise",
            "le(x, y)": "the same walk; the token when x ends first or together: 5 min + 5 instructions",
            "pair of routines": "integers: add is (a + c, b + d), mul is (ac + bd, ad + bc), eq is a + d = c + b; rationals p/q and r/s: add is (ps + rq)/(qs), mul is pr/qs, eq is ps = rq"},
        "domain": {"natural": "x, y in 0..12, 169 pairs for each of add, mul, eq, le", "integer": "a, b, c, d in 0..3: 256 for each of add, mul, eq",
                   "rational": "p in 0..3, q in 1..4, r in 0..3, s in 1..4: 256 for each of add, mul, eq"},
        "outcome_rule": "a run halts with the value of the reference if the entities it needs, counted by the demand in the table, are at most 32; otherwise it fails with OOM at entity count 32 and no value is claimed. The demand is derived from the routines, and it is the count of the entities the run allocates when it halts.",
        "reference": "exact values by Python integers and fractions; the costs by the closed forms in predict.py, which imports nothing from the encoder",
        "per_run_fields": ["status", "executed", "allocations", "value", "demand"],
        "per_run": t, "summary": summary,
        "counted_not_run": {"inputs sharing one chain": "if every natural of a case were a pointer into one chain of M entities, the inputs of a product x*y would cost max(x, y) entities and not x + y; the number of the 169 products that would then fit is %d, against %d without it" % (
            sum(1 for x, y in itertools.product(range(13), repeat=2) if max(x, y) + x * y <= LIMIT), summary["N-mul"]["halted"])},
        "seed": "none"}
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    for op in ops:
        print(op, {k: v for k, v in summary[op].items() if k != "smallest_failing_by_demand"}, summary[op]["smallest_failing_by_demand"][:1])
    print(manifest["counted_not_run"])


if __name__ == "__main__":
    main()
