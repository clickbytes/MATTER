#!/usr/bin/env python3
"""Q-0007: a step and an observation, on the pinned core.

    python3 analysis/q0007/run.py            writes analysis/results/q0007.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. It uses the driver and helpers of analysis/q0002
and the routines of analysis/q0004, unchanged, and compares every one of the 65 runs with analysis/q0007/manifest.json,
written by predict.py and committed before this script was run. No seed. Host operations: writing the world model, starting
the driver, reading the final table. The step, the comparisons and the cuts are done by the core.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0007.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A4 = _load("q0004_run", ("analysis", "q0004", "run.py"))
Q = A4.Q
NEW, GET, SET, COPY, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.COPY, Q.JEQ, Q.HALT
STATUS = Q.STATUS
WORLDS = [(x0, v) for v in (1, 2) for x0 in (0, 1)]          # entities 11..14 in this order
TOK, N1, N2, N3, N6, R = 15, 1, 2, 3, 4, 5                  # registers


def build(p):
    p.emit(NEW, TOK)
    p.emit(NEW, N1)
    p.emit(NEW, N2)
    p.emit(SET, N2, 0, N1)
    p.emit(NEW, N3)
    p.emit(SET, N3, 0, N2)
    p.emit(NEW, 6)
    p.emit(SET, 6, 0, N3)
    p.emit(NEW, 7)
    p.emit(SET, 7, 0, 6)
    p.emit(NEW, N6)
    p.emit(SET, N6, 0, 7)
    p.emit(NEW, R)
    p.emit(NEW, 6)                    # the speed node of speed 1
    p.emit(NEW, 7)                    # the speed node of speed 2
    p.emit(SET, R, 0, 6)
    p.emit(SET, R, 1, 7)
    for x0, v in WORLDS:
        p.emit(NEW, 8)
        if x0:
            p.emit(SET, 8, 0, N1)
        p.emit(SET, 8, 1, N1 if v == 1 else N2)
        p.emit(SET, 6 if v == 1 else 7, x0, 8)


def step(p):
    for v in (1, 2):
        A4.emit_mul(p, 9, N1 if v == 1 else N2, N3, 10, 11, 12)          # the product v * dt
        for x0 in (0, 1):
            A4.emit_add(p, 13, N1 if x0 else 0, 9, 10, 12)                # x0 + v * dt
            p.emit(GET, 14, R, v - 1)
            p.emit(GET, 14, 14, x0)
            p.emit(SET, 14, 2, 13)
    p.emit(SET, R, 3, TOK)                                               # the clock


def observe(p, op, clock, mode):
    constant, label = {"A": (N2, 1), "B": (N6, 2 if clock else 0), "D": (0, 2 if clock else 0)}[op]
    for v in (1, 2):
        for x0 in (0, 1):
            skip = p.label()
            p.emit(GET, 6, R, v - 1)
            p.emit(GET, 7, 6, x0)
            p.emit(GET, 8, 7, label)
            A4.emit_eq(p, 9, 8, constant, 10, 11, TOK)
            p.jeq(9, TOK, skip)
            if mode == "cut":
                p.emit(SET, 6, x0, 0)           # the first encoding: cut the world from its speed node
            else:
                p.emit(SET, 7, 3, TOK)          # the second: mark the world as excluded
            p.here(skip)


def program(seq, mode):
    p = A4.Prog()
    build(p)
    clock = 0
    for op in seq:
        if op == "S":
            step(p)
            clock = 1
        else:
            observe(p, op, clock, mode)
    p.emit(HALT)
    return p.code()


def chain(rows, e):
    n = 0
    while e:
        n, e = n + 1, rows[e - 1][0]
    return n


def say(values):
    values = sorted(set(values))
    if not values:
        return "CONTRADICTION"
    return ("EXACT:" if len(values) == 1 else "UNKNOWN:") + ",".join(str(x) for x in values)


def read(rows):
    """The worlds are the paths from the root, entity 8; the root's label 3 is the clock."""
    clock = 1 if rows[7][3] else 0
    worlds = []
    for vl in (0, 1):
        node = rows[7][vl]
        for xl in (0, 1):
            w = rows[node - 1][xl] if node else 0
            if w and not rows[w - 1][3]:
                x0, v = chain(rows, rows[w - 1][0]), chain(rows, rows[w - 1][1])
                worlds.append((x0, v, chain(rows, rows[w - 1][2]) if clock else x0))
    return {"worlds": len(worlds), "x0": say(w[0] for w in worlds), "x": say(w[2] for w in worlds),
            "v": say(w[1] for w in worlds), "clock": clock, "entities": len(rows)}


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    exp = manifest["expected"]
    keys = list(exp)
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        out = Q.run_driver(exe, [(k, program([] if k == "-" else k.split(","), "mark")) for k in keys])
        first = Q.run_driver(exe, [(k, program([] if k == "-" else k.split(","), "cut")) for k in keys])
    got, differ, status_bad, div, executed = {}, [], 0, 0, {}
    for k, r in zip(keys, out):
        c = r["c"]
        status_bad += STATUS[c["status"]] != "HALTED"
        div += 0 if r["backends_equal"] else 1
        got[k] = read(c["relations"][:c["entity_count"]])
        executed[k] = c["executed"]
        if got[k] != exp[k]:
            differ.append(k)
    checks = []

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    # The first encoding, a cut of the link, run and reported as observed; it was not predicted to fail.
    failed = {k: [STATUS[r["c"]["status"]], Q.ERROR[r["c"]["error"]]] for k, r in zip(keys, first)
              if STATUS[r["c"]["status"]] != "HALTED"}
    halted_first = [k for k in keys if k not in failed]
    first_wrong = [k for k, r in zip(keys, first) if k in halted_first and read(r["c"]["relations"][:r["c"]["entity_count"]]) != exp[k]]
    after_a_cut = [k for k in keys if "S" in k.split(",") and k.split(",").index("S") > 0]
    check("first encoding: sequences that did not halt are those with a step after an observation", sorted(after_a_cut), sorted(failed))
    check("first encoding: how they failed", [["FAILED", "NULL_SOURCE"]], sorted({tuple(v) for v in failed.values()}) and [list(v) for v in sorted({tuple(v) for v in failed.values()})])
    check("first encoding: the sequences that halted equal the manifest", [], first_wrong)

    check("sequences run", 65, len(got))
    check("sequences that halted", 65, 65 - status_bad)
    check("sequences that differ from the manifest in any field", [], differ[:5])
    check("backend divergences", 0, div)
    sw = manifest["swaps"]
    oo = [0, 0]
    os_ = {"A": [0, 0], "B": [0, 0], "D": [0, 0]}
    for k in keys:
        s = [] if k == "-" else k.split(",")
        for i in range(len(s) - 1):
            a, b = s[i], s[i + 1]
            t = s[:i] + [b, a] + s[i + 2:]
            same = got[k] == got[",".join(t) or "-"]
            if "S" not in (a, b):
                oo[0] += 1
                oo[1] += same
            else:
                o = a if b == "S" else b
                os_[o][0] += 1
                os_[o][1] += not same
    check("observations swapped with one another: [pairs, same result]", sw["obs_obs"], oo)
    for o in "ABD":
        check("observation %s swapped with the step: [pairs, different result]" % o, sw["obs_step"][o], os_[o])
    check("B alone is a contradiction", exp["B"], got["B"])
    check("S then B keeps the prior state and the new position", exp["S,B"], got["S,B"])
    check("B then S does not remove the contradiction", exp["B,S"], got["B,S"])
    check("entities are 14 or 25", sorted({m["entities"] for m in exp.values()}), sorted({m["entities"] for m in got.values()}))

    result = {"case": manifest["case"], "question": manifest["question"], "core_revision": rev, "checks": checks,
              "instructions_executed_not_compared": {"smallest": min(executed.values()), "largest": max(executed.values()),
                                                    "sequence_S": executed["S"], "sequence_empty": executed["-"]},
              "all_as_predicted": all(c["ok"] for c in checks)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    for c in checks:
        print("%-4s %s: expected %s, observed %s" % ("ok" if c["ok"] else "DIFF", c["check"], c["expected"], c["observed"]))
    print("as predicted:", result["all_as_predicted"])
    return 0 if result["all_as_predicted"] else 1


if __name__ == "__main__":
    sys.exit(main())
