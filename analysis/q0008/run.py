#!/usr/bin/env python3
"""Q-0008: the loss of the one-spin description of two spins, on the pinned core.

    python3 analysis/q0008/run.py            writes analysis/results/q0008.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. Uses the driver of analysis/q0002 and the helpers of
analysis/q0004, unchanged, and compares each of six pairs of states with analysis/q0008/manifest.json, written by predict.py and committed
before this script was run. No seed. Host work: writing the sign tokens, the blocks of the states and of the operators, and reading the outcome.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0008.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A4 = _load("q0004_run", ("analysis", "q0004", "run.py"))
Q = A4.Q
NEW, GET, SET, COPY, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.COPY, Q.JEQ, Q.HALT
STATUS = Q.STATUS
ALWAYS_EQUAL = False        # set by a test: a comparison of the one-spin states that always says equal
NEVER_REFUSE = False        # set by a test: a reduction that returns one value and never reports the loss
PLUS, MINUS, GL, GR, OUTR = 15, 14, 2, 3, 1
OPS = {"XX": 4, "YY": 5, "ZZ": 6}
A, B = 7, 8


def grid(p, reg, signs):
    p.emit(NEW, reg)
    for idx, s in enumerate(signs):
        if s:
            p.emit(SET, reg, idx, PLUS if s > 0 else MINUS)


def inc(p, acc):
    p.emit(NEW, 11)
    p.emit(SET, 11, 0, acc)
    p.emit(COPY, acc, 11)


def program(manifest, left, right):
    p = A4.Prog()
    st, ops = manifest["states"], manifest["operators_block_signs"]
    p.emit(NEW, OUTR)
    p.emit(NEW, PLUS)
    p.emit(NEW, MINUS)
    grid(p, GL, st[left]["rho_block_signs"])
    grid(p, GR, st[right]["rho_block_signs"])
    for name, reg in OPS.items():
        grid(p, reg, ops[name])
    p.emit(COPY, A, 0)
    p.emit(COPY, B, 0)
    skip = p.label()
    for g in (GL, GR):
        nxt = p.label()
        p.emit(GET, 9, g, 1)
        p.emit(GET, 10, g, 2)
        p.jeq(9, 10, nxt)
        p.jump(skip)
        p.here(nxt)
    p.emit(SET, OUTR, 1, PLUS)
    p.here(skip)
    differ = p.label()
    if not ALWAYS_EQUAL:
        for idx in (0, 3):
            nxt = p.label()
            p.emit(GET, 9, GL, idx)
            p.emit(GET, 10, GR, idx)
            p.jeq(9, 10, nxt)
            p.jump(differ)
            p.here(nxt)
    p.emit(SET, OUTR, 0, PLUS)
    for side, g in (("left", GL), ("right", GR)):
        plus_to, minus_to = (B, A) if side == "left" else (A, B)
        for reg in OPS.values():
            for r in range(2):
                for c in range(2):
                    nxt, pos = p.label(), p.label()
                    p.emit(GET, 9, reg, 2 * r + c)
                    p.jeq(9, 0, nxt)
                    p.emit(GET, 10, g, 2 * c + r)
                    p.jeq(10, 0, nxt)
                    p.jeq(9, 10, pos)
                    inc(p, minus_to)
                    p.jump(nxt)
                    p.here(pos)
                    inc(p, plus_to)
                    p.here(nxt)
    done, top, aend, bend, have, half = (p.label() for _ in range(6))
    if NEVER_REFUSE:
        p.jump(done)
    p.here(top)
    p.jeq(A, 0, aend)
    p.jeq(B, 0, bend)
    p.emit(GET, A, A, 0)
    p.emit(GET, B, B, 0)
    p.jump(top)
    p.here(aend)
    p.emit(COPY, 9, B)
    p.jump(have)
    p.here(bend)
    p.emit(COPY, 9, A)
    p.here(have)
    p.jeq(9, 0, done)
    p.emit(COPY, 12, 9)
    p.emit(COPY, 13, 9)
    p.here(half)
    p.jeq(12, 0, done + "x")
    p.emit(GET, 12, 12, 0)
    p.emit(GET, 12, 12, 0)
    p.emit(GET, 13, 13, 0)
    p.jump(half)
    p.here(done + "x")
    p.emit(SET, OUTR, 2, 13)
    p.emit(SET, OUTR, 3, PLUS)
    p.here(done)
    p.emit(HALT)
    p.here(differ)
    p.emit(HALT)
    return p.code()


def outcome(state):
    row = state["relations"][0]
    rows = state["relations"]
    return {"same_one_spin_state": row[0] != 0, "hermitian": row[1] != 0,
            "loss_bound_in_eighths_of_J": A4.chain(rows, row[2]) if row[2] else 0, "single_value_refused": row[3] != 0}


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    pairs = manifest["pairs"]
    progs = [("p%02d" % i, program(manifest, c["left"], c["right"])) for i, c in enumerate(pairs.values())]
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        runs = dict(zip(pairs, Q.run_driver(exe, progs)))
    checks, got = [], {}

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    not_halted = [k for k, r in runs.items() if "c" not in r or STATUS[r["c"]["status"]] != "HALTED"]
    for k, r in runs.items():
        got[k] = outcome(r["c"]) if k not in not_halted else {"status": "NOT HALTED"}
    check("pairs run", 6, len(runs))
    check("pairs that did not halt", [], not_halted)
    check("backend divergences", 0, sum(0 if r.get("backends_equal") else 1 for r in runs.values()))
    for k, c in pairs.items():
        check("pair %s: outcome" % k, c["expected"], got[k])
    result = {"case": manifest["case"], "question": manifest["question"], "core_revision": rev, "checks": checks, "outcomes": got,
              "entities": {k: r["c"]["entity_count"] for k, r in runs.items() if "c" in r},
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
