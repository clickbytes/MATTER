#!/usr/bin/env python3
"""Q-0009: the discrete levels of hydrogen, their orbital counts and three lines, on the pinned core.

    python3 analysis/q0009/run.py            writes analysis/results/q0009.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. Uses the driver of analysis/q0002 and the helpers of
analysis/q0004, unchanged, and compares every run with analysis/q0009/manifest.json, written by predict.py and committed before this
script existed. No seed. Host work: the law E_n = -1/n^2, the choice of the common unit, writing the input chains, reading the flag or
the length of the final chain.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0009.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A4 = _load("q0004_run", ("analysis", "q0004", "run.py"))
Q = A4.Q
NEW, GET, SET, COPY, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.COPY, Q.JEQ, Q.HALT
STATUS, ERROR = Q.STATUS, Q.ERROR
SKIP_SUM = False            # set by a test: a line check whose sum is never formed
ALWAYS_YES = False          # set by a test: an equality that always says yes


def eq(p, dst, x, y, cx, cy, tok):
    if ALWAYS_YES:
        p.emit(COPY, dst, tok)
    else:
        A4.emit_eq(p, dst, x, y, cx, cy, tok)


def count_orbitals(p, n):
    """Register 1 gets the chain 1 + 3 + ... + (2n - 1), by successive sums."""
    A4.build(p, 1, 1, 5)
    for l in range(1, n):
        A4.build(p, 2 * l + 1, 2, 5)
        A4.emit_add(p, 1, 2, 1, 6, 5)


def program(key):
    op, args = key.split(":")
    v = [int(a) for a in args.split(",")]
    p = A4.Prog()
    if op == "G":
        n = v[0]
        p.emit(NEW, 8)
        count_orbitals(p, n)
        A4.build(p, n, 3, 5)
        A4.emit_mul(p, 4, 3, 3, 6, 9, 5)
        eq(p, 7, 1, 4, 9, 10, 8)
    elif op == "S":
        n = v[0]
        count_orbitals(p, n)
        A4.emit_add(p, 4, 1, 1, 6, 5)
    elif op == "L":
        a, d, b = v
        p.emit(NEW, 8)
        A4.build(p, a, 1, 5)
        A4.build(p, d, 2, 5)
        A4.build(p, b, 3, 5)
        if SKIP_SUM:
            p.emit(COPY, 4, 2)
        else:
            A4.emit_add(p, 4, 1, 2, 6, 5)
        eq(p, 7, 4, 3, 9, 10, 8)
    elif op == "T":
        for reg, n in zip((1, 2, 3), v):
            A4.build(p, n, reg, 5)
    p.emit(HALT)
    return p.code()


def value(key, state):
    op = key.split(":")[0]
    if op == "S":
        return A4.chain(state["relations"], state["regs"][4])
    if op in ("G", "L"):
        return state["regs"][7] != 0
    return None


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    runs = manifest["per_run"]
    jobs = [(k.replace(":", "_").replace(",", "_"), program(k)) for k in runs]
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        done = dict(zip(runs, Q.run_driver(exe, jobs)))
    checks, differ = [], []

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    observed = {}
    for key, r in done.items():
        status, executed, allocations, val, demand = runs[key]
        c = r["c"]
        got = STATUS[c["status"]]
        row = {"status": got, "entities": c["entity_count"]}
        bad = got != status
        if status == "FAILED":
            if got == "FAILED":
                row["error"] = ERROR[c["error"]]
                bad = row["error"] != "OOM" or c["entity_count"] != 32
        elif got == "HALTED":
            row.update(executed=c["executed"], allocations=c["allocations"], value=value(key, c))
            bad = c["executed"] != executed or c["allocations"] != allocations or row["value"] != val
        if not r["backends_equal"]:
            bad = True
        observed[key] = row
        if bad:
            differ.append(key)
    check("runs", len(runs), len(done))
    check("halted", len(manifest["expectation"]["halted"]), sum(1 for r in observed.values() if r["status"] == "HALTED"))
    check("out of memory at entity 32", len(manifest["expectation"]["failed"]),
          sum(1 for r in observed.values() if r.get("error") == "OOM"))
    check("backend divergences", 0, sum(0 if r["backends_equal"] else 1 for r in done.values()))
    for key in ("L:1,3,4", "L:1,8,9", "L:4,5,9"):
        check("line %s checks" % key, True, observed[key].get("value"))
    check("a wrong line is refused", False, observed["L:1,2,4"].get("value"))
    for n in (1, 2, 3):
        check("orbitals of level %d equal %d" % (n, n * n), True, observed["G:%d" % n].get("value"))
        check("states of level %d with spin number %d" % (n, 2 * n * n), 2 * n * n, observed["S:%d" % n].get("value"))
    check("level 4 is beyond the core (orbitals, with spin)", ["FAILED", "FAILED"],
          [observed["G:4"]["status"], observed["S:4"]["status"]])
    check("the three levels do not fit in one unit", "FAILED", observed["T:36,9,4"]["status"])
    check("runs that differ from the manifest in any field", [], sorted(differ))
    result = {"case": manifest["case"], "question": manifest["question"], "core_revision": rev, "checks": checks,
              "observed": observed, "all_as_predicted": all(c["ok"] for c in checks)}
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
