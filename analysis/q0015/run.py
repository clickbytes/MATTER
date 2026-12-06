#!/usr/bin/env python3
"""Q-0015: a reduction of a finite automaton that states its loss as a witness, on the pinned core.

    python3 analysis/q0015/run.py            writes analysis/results/q0015.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. Uses the driver of analysis/q0002 and the assembler of
analysis/q0004, unchanged, and compares each of five candidate partitions with analysis/q0015/manifest.json, written by predict.py and
committed before this script was run. No seed. Host work: writing the automaton, the candidate and the token, and reading the outcome.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0015.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A4 = _load("q0004_run", ("analysis", "q0004", "run.py"))
Q = A4.Q
NEW, GET, SET, COPY, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.COPY, Q.JEQ, Q.HALT
STATUS = Q.STATUS
SKIP_ACCEPTANCE = False     # set by a test: a scan that never compares acceptance
SKIP_LETTER_A = False       # set by a test: a scan that never follows the letter a
RES, TOKEN = 1, 14


def state_reg(i):
    return 2 + i


def program(manifest, block):
    p = A4.Prog()
    delta, accepting = manifest["automaton"]["delta"], set(manifest["automaton"]["accepting"])
    p.emit(NEW, RES)
    p.emit(NEW, TOKEN)
    for i in range(6):
        p.emit(NEW, state_reg(i))
    breg = {}
    for b in sorted(set(block)):
        breg[b] = 8 + len(breg)
        p.emit(NEW, breg[b])
    for i in range(6):
        p.emit(SET, state_reg(i), 2, breg[block[i]])
        p.emit(SET, state_reg(i), 0, state_reg(delta[str(i)][0]))
        p.emit(SET, state_reg(i), 1, state_reg(delta[str(i)][1]))
        if i in accepting:
            p.emit(SET, state_reg(i), 3, TOKEN)
    for i in range(6):
        for j in range(i + 1, 6):
            nxt, inb = p.label(), p.label()
            p.emit(GET, 8, state_reg(i), 2)
            p.emit(GET, 9, state_reg(j), 2)
            p.jeq(8, 9, inb)
            p.jump(nxt)
            p.here(inb)
            steps = []
            if not SKIP_ACCEPTANCE:
                steps.append(("acceptance", None))
            if not SKIP_LETTER_A:
                steps.append(("a", 0))
            steps.append(("b", 1))
            for what, k in steps:
                ok = p.label()
                if k is None:
                    p.emit(GET, 8, state_reg(i), 3)
                    p.emit(GET, 9, state_reg(j), 3)
                else:
                    p.emit(GET, 8, state_reg(i), k)
                    p.emit(GET, 9, state_reg(j), k)
                    p.emit(GET, 8, 8, 2)
                    p.emit(GET, 9, 9, 2)
                p.jeq(8, 9, ok)
                p.emit(SET, RES, 0, state_reg(i))
                p.emit(SET, RES, 1, state_reg(j))
                if what in ("acceptance", "a"):
                    p.emit(SET, RES, 2, TOKEN)
                if what in ("acceptance", "b"):
                    p.emit(SET, RES, 3, TOKEN)
                p.emit(HALT)
                p.here(ok)
            p.here(nxt)
    p.emit(HALT)
    return p.code()


def outcome(state):
    row = state["relations"][RES - 1]
    if not row[0]:
        return {"reported_lossless": True, "first_violation": None}
    breaks = {(1, 1): "acceptance", (1, 0): "letter a", (0, 1): "letter b"}[(int(row[2] != 0), int(row[3] != 0))]
    # state i is entity 3 + i: the result, the token, then the six states
    return {"reported_lossless": False, "first_violation": {"pair": [row[0] - 3, row[1] - 3], "breaks": breaks}}


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    cands = manifest["candidates"]
    progs = [("k%02d" % i, program(manifest, c["block_of_state"])) for i, c in enumerate(cands.values())]
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        runs = dict(zip(cands, Q.run_driver(exe, progs)))
    checks, got = [], {}

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    not_halted = [k for k, r in runs.items() if "c" not in r or STATUS[r["c"]["status"]] != "HALTED"]
    for k, r in runs.items():
        got[k] = outcome(r["c"]) if k not in not_halted else {"status": "NOT HALTED"}
    check("candidates run", 5, len(runs))
    check("candidates that did not halt", [], not_halted)
    check("backend divergences", 0, sum(0 if r.get("backends_equal") else 1 for r in runs.values()))
    for k, c in cands.items():
        e = c["expected"]
        check("candidate %s: outcome" % k, {"reported_lossless": e["reported_lossless"], "first_violation": e["first_violation"]}, got[k])
    check("reported lossless exactly when the language is kept", [k for k, c in cands.items() if c["expected"]["language_kept"]],
          [k for k in cands if got[k].get("reported_lossless")])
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
