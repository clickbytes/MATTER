#!/usr/bin/env python3
"""Q-0006: the prediction, written before the case is run. It writes analysis/q0006/manifest.json.

The reference is a direct implementation of the rules below with Python fractions; it imports nothing from the encoder.
A quantity is (value, dimension, unit, frame). The rules are the world model of the case, declared and not derived:
one yard is three feet; length and time are different dimensions; an absolute temperature plus a temperature difference
is an absolute temperature, a difference plus a difference is a difference, and two absolute temperatures cannot be
added; length divided by time is a speed and no other division is defined; two quantities must be in the same frame,
and a missing frame is reported as missing and not defaulted. The checks are made in the order frame, dimension, unit.
"""
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
FACTOR = {("YD", "FT"): 3}                 # a yard in feet


def q(v, d, u, f):
    return {"v": v, "d": d, "u": u, "f": f}


def reference(op, a, b):
    if a["f"] is None or b["f"] is None:
        return {"refused": "MISSING_FRAME"}
    if a["f"] != b["f"]:
        return {"refused": "FRAME"}
    if op == "div":
        if (a["d"], b["d"]) != ("LEN", "TIME"):
            return {"refused": "DIM"}
        if b["v"] == 0:
            return {"refused": "ZERO"}
        return {"ratio": [a["v"], b["v"]], "dim": "SPEED", "frame": a["f"]}
    if a["d"] == b["d"] and op == "eq":
        pass
    elif op == "eq":
        return {"refused": "DIM"}
    else:
        partner = {"LEN": "LEN", "TIME": "TIME", "TDIF": "TDIF", "TABS": "TDIF"}
        result = {"LEN": "LEN", "TIME": "TIME", "TDIF": "TDIF", "TABS": "TABS"}
        if partner[a["d"]] == b["d"]:
            dim = result[a["d"]]
        elif partner[b["d"]] == a["d"]:
            dim = result[b["d"]]
        elif a["d"] == b["d"]:
            return {"refused": "KIND"}
        else:
            return {"refused": "DIM"}
    va, vb, unit = F(a["v"]), F(b["v"]), a["u"]
    if a["u"] != b["u"]:
        if (a["u"], b["u"]) in FACTOR:
            va, unit = va * FACTOR[(a["u"], b["u"])], b["u"]
        elif (b["u"], a["u"]) in FACTOR:
            vb, unit = vb * FACTOR[(b["u"], a["u"])], a["u"]
        else:
            return {"refused": "DIM"}
    if op == "eq":
        return {"bool": va == vb}
    return {"value": int(va + vb), "dim": dim, "unit": unit, "frame": a["f"]}


CASES = {
    "add 2 yd + 1 yd": ("add", q(2, "LEN", "YD", "F1"), q(1, "LEN", "YD", "F1")),
    "add 2 yd + 3 ft": ("add", q(2, "LEN", "YD", "F1"), q(3, "LEN", "FT", "F1")),
    "add 3 ft + 2 yd": ("add", q(3, "LEN", "FT", "F1"), q(2, "LEN", "YD", "F1")),
    "add length + time": ("add", q(2, "LEN", "FT", "F1"), q(1, "TIME", "U", "F1")),
    "add absolute + absolute": ("add", q(2, "TABS", "U", "F1"), q(1, "TABS", "U", "F1")),
    "add absolute + difference": ("add", q(2, "TABS", "U", "F1"), q(1, "TDIF", "U", "F1")),
    "add difference + absolute": ("add", q(1, "TDIF", "U", "F1"), q(2, "TABS", "U", "F1")),
    "add difference + difference": ("add", q(1, "TDIF", "U", "F1"), q(2, "TDIF", "U", "F1")),
    "add other frames": ("add", q(2, "LEN", "FT", "F1"), q(1, "LEN", "FT", "F2")),
    "add frame missing in one": ("add", q(2, "LEN", "FT", "F1"), q(1, "LEN", "FT", None)),
    "add frame missing in both": ("add", q(2, "LEN", "FT", None), q(1, "LEN", "FT", None)),
    "eq 2 yd = 6 ft": ("eq", q(2, "LEN", "YD", "F1"), q(6, "LEN", "FT", "F1")),
    "eq 6 ft = 2 yd": ("eq", q(6, "LEN", "FT", "F1"), q(2, "LEN", "YD", "F1")),
    "eq 2 yd = 5 ft": ("eq", q(2, "LEN", "YD", "F1"), q(5, "LEN", "FT", "F1")),
    "eq length = time": ("eq", q(2, "LEN", "FT", "F1"), q(2, "TIME", "U", "F1")),
    "eq 2 time = 2 time": ("eq", q(2, "TIME", "U", "F1"), q(2, "TIME", "U", "F1")),
    "eq frame missing": ("eq", q(2, "LEN", "FT", "F1"), q(2, "LEN", "FT", None)),
    "div 6 ft / 2 time": ("div", q(6, "LEN", "FT", "F1"), q(2, "TIME", "U", "F1")),
    "div by zero": ("div", q(6, "LEN", "FT", "F1"), q(0, "TIME", "U", "F1")),
    "div time / length": ("div", q(2, "TIME", "U", "F1"), q(6, "LEN", "FT", "F1")),
    "div length / length": ("div", q(6, "LEN", "FT", "F1"), q(2, "LEN", "FT", "F1")),
}


def main():
    cases = {k: {"op": op, "a": a, "b": b, "expected": reference(op, a, b)} for k, (op, a, b) in CASES.items()}
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-D, the quantities half", "question": "Q-0006",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": 32, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged; the routines of analysis/q0004/run.py (add, multiply, equal), unchanged",
        "world_model": ["one yard is three feet", "length (LEN), time (TIME), absolute temperature (TABS), temperature difference (TDIF) and speed (SPEED) are dimensions",
                        "absolute + difference is absolute, in either order; difference + difference is a difference; absolute + absolute is not defined",
                        "length divided by time is a speed and no other division is defined; two quantities must be in the same frame; a missing frame is reported as missing",
                        "the checks are made in the order frame, dimension, unit; a divisor of zero is refused after the dimension check"],
        "encoding": {
            "quantity": "an entity: label 0 the value (a chain of that many entities, null for zero; for a quotient a pair entity of the two chains), label 1 its dimension, label 2 its unit, label 3 its frame or null",
            "rules_on_entities": "each dimension entity: label 0 the dimension that it may be added to (itself, except an absolute temperature, which points to the difference), label 1 the dimension of the sum (itself), label 2 the dimension that it may be divided by (length: time), label 3 the dimension of that quotient (length: speed). Each unit entity: label 0 the unit that it converts to and label 1 a chain of the factor (the yard: the foot and three); the foot has none",
            "outcome": "register r1 at the halt: a quantity entity, or the true token (the first entity) or null for a comparison, or a marker entity with links to itself at the labels of the reason: DIM label 0, KIND label 1, FRAME label 2, MISSING_FRAME label 3, ZERO labels 0 and 1",
            "host_work": "writing the symbols and the rules (the world model above), the two input quantities, and reading the outcome; every check, conversion, sum, comparison and refusal is done by the core"},
        "cases": cases,
        "not_tested": ["the inversion of a law in two ways", "a unit conversion by a factor that is not a whole number or a ratio of two small numbers",
                       "a real affine scale with an offset such as Celsius to kelvin, whose offset does not fit on the core (C-0015)", "powers and roots of dimensions", "more than two frames"],
        "seed": "none"}
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    for k, c in cases.items():
        print("%-30s %s" % (k, c["expected"]))


if __name__ == "__main__":
    main()
