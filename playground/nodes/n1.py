"""Level 1: numbers as chains. The core is expected to lose: it holds only a few numbers, and says so."""
import os
from .common import judge, rec, legacy, checks_ok, HERE
import core as corelib, host
import asm

RULE = "score = how many cases the description could hold (higher is better); the answers must agree"


def n11(c):
    progs = [("n%02d" % n, asm.assemble("CHAIN r1 %d r2\nHALT" % n)) for n in range(0, 36)]
    runs = c.run(progs)
    held = [n for n, r in enumerate(runs) if r["c"]["status"] == 1]
    oom = [n for n, r in enumerate(runs) if r["c"]["status"] == 3 and r["c"]["error"] == 2]
    agree = held == list(range(0, 33)) and oom[0] == 33
    base = 2 ** 63
    return rec("a number as a chain of entities", judge(agree, max(held), base), RULE,
               {"largest_number_held": max(held), "first_out_of_memory": oom[0]}, {"largest_number_held": "unbounded, a Python int"},
               agree, host.ledger().count("encode", len(progs)), "the chain is unary: n takes n entities, the core has 32")


def _totals(res, op):
    return res["totals"][op]


def n12(c):
    res = legacy("q0004")
    t = res["totals"]
    adds = t["N-add"]
    ok = adds["wrong_value"] == 0 and adds["halted"] + adds["oom"] == adds["runs"]
    core_fit = adds["halted"]
    return rec("addition and comparison of two natural numbers 0..12 (169 pairs)", judge(ok, core_fit, adds["runs"]), RULE,
               {"sums_fit": adds["halted"], "sums_oom": adds["oom"], "eq_fit": t["N-eq"]["halted"], "le_fit": t["N-le"]["halted"],
                "wrong_values": adds["wrong_value"] + t["N-eq"]["wrong_value"] + t["N-le"]["wrong_value"], "legacy": checks_ok(res)},
               {"sums_fit": adds["runs"]}, ok, host.ledger().count("law", 169).count("compare", 169 * 3),
               "no value is wrong; some do not fit (out of memory) and are reported as such")


def n13(c):
    res = legacy("q0004")
    m = res["totals"]["N-mul"]
    ok = m["wrong_value"] == 0 and m["halted"] == 77 and m["oom"] == 92
    return rec("multiplication of two natural numbers 0..12 (169 pairs)", judge(ok, m["halted"], m["runs"]), RULE,
               {"products_fit": m["halted"], "products_oom": m["oom"], "wrong_values": m["wrong_value"]}, {"products_fit": m["runs"]},
               ok, host.ledger().count("law", 169), "a product of x and y needs x + y + xy entities: it fits when (x+1)(y+1) <= 33")


def n14(c):
    res = legacy("q0018")
    ok = res["all_as_predicted"]
    return rec("the same with bits instead of a unary chain", judge(ok, 0, 1), RULE,
               {"legacy": checks_ok(res), "note": "the table of three levels fits (14 entities) where the unary one did not"},
               {"unbounded": True}, ok, host.ledger().count("encode", 1),
               "bits move the limit by a few levels; they do not remove it, because nothing is freed")


NODES = {"1.1": n11, "1.2": n12, "1.3": n13, "1.4": n14}
