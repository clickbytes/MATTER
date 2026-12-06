#!/usr/bin/env python3
"""Q-0004: exact naturals, integers and positive rationals on the pinned core.

    python3 analysis/q0004/run.py            writes analysis/results/q0004.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. It uses the driver and the helpers of
analysis/q0002, unchanged, and compares every one of the runs with analysis/q0004/manifest.json, written by predict.py and
committed before this script was run. No seed. Host operations: writing the input numbers (3n - 2 instructions each,
counted in the totals but they are the host's input encoding), starting the driver, and reading the final table. Every sum,
product and comparison is done by the core.
"""

import importlib.util
import itertools
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0004.json")


def _load_q0002():
    spec = importlib.util.spec_from_file_location("q0002_run", os.path.join(ROOT, "analysis", "q0002", "run.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


Q = _load_q0002()
NEW, GET, SET, COPY, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.COPY, Q.JEQ, Q.HALT
STATUS, ERROR = Q.STATUS, Q.ERROR


class Prog:
    """A list of instructions with labels for the jumps, resolved to absolute instruction numbers when asked for."""

    def __init__(self):
        self.ins, self.labels, self.n = [], {}, 0

    def emit(self, *ins):
        self.ins.append(ins)

    def label(self):
        self.n += 1
        return "L%d" % self.n

    def here(self, name):
        self.labels[name] = len(self.ins)

    def jump(self, name):
        self.ins.append((JEQ, 0, 0, name))

    def jeq(self, a, b, name):
        self.ins.append((JEQ, a, b, name))

    def code(self):
        return [tuple(self.labels[x] if isinstance(x, str) else x for x in i) for i in self.ins]


def build(p, n, reg, tmp):
    """Write a natural n as a chain of n entities in reg; zero is the null the register already holds."""
    if n:
        p.emit(NEW, reg)
    for _ in range(n - 1):
        p.emit(NEW, tmp)
        p.emit(SET, tmp, 0, reg)
        p.emit(COPY, reg, tmp)


def emit_add(p, dst, x, y, c, t):
    top, end = p.label(), p.label()
    p.emit(COPY, dst, y)
    p.emit(COPY, c, x)
    p.here(top)
    p.jeq(c, 0, end)
    p.emit(NEW, t)
    p.emit(SET, t, 0, dst)
    p.emit(COPY, dst, t)
    p.emit(GET, c, c, 0)
    p.jump(top)
    p.here(end)


def emit_mul(p, dst, x, y, ca, cb, t):
    outer, inner, nxt, end = p.label(), p.label(), p.label(), p.label()
    p.emit(COPY, dst, 0)
    p.emit(COPY, ca, x)
    p.here(outer)
    p.jeq(ca, 0, end)
    p.emit(COPY, cb, y)
    p.here(inner)
    p.jeq(cb, 0, nxt)
    p.emit(NEW, t)
    p.emit(SET, t, 0, dst)
    p.emit(COPY, dst, t)
    p.emit(GET, cb, cb, 0)
    p.jump(inner)
    p.here(nxt)
    p.emit(GET, ca, ca, 0)
    p.jump(outer)
    p.here(end)


def emit_eq(p, dst, x, y, cx, cy, tok):
    top, xend, yes, end = p.label(), p.label(), p.label(), p.label()
    p.emit(COPY, dst, 0)
    p.emit(COPY, cx, x)
    p.emit(COPY, cy, y)
    p.here(top)
    p.jeq(cx, 0, xend)
    p.jeq(cy, 0, end)
    p.emit(GET, cx, cx, 0)
    p.emit(GET, cy, cy, 0)
    p.jump(top)
    p.here(xend)
    p.jeq(cy, 0, yes)
    p.jump(end)
    p.here(yes)
    p.emit(COPY, dst, tok)
    p.here(end)


def emit_le(p, dst, x, y, cx, cy, tok):
    top, yes, end = p.label(), p.label(), p.label()
    p.emit(COPY, dst, 0)
    p.emit(COPY, cx, x)
    p.emit(COPY, cy, y)
    p.here(top)
    p.jeq(cx, 0, yes)
    p.jeq(cy, 0, end)
    p.emit(GET, cx, cx, 0)
    p.emit(GET, cy, cy, 0)
    p.jump(top)
    p.here(yes)
    p.emit(COPY, dst, tok)
    p.here(end)


def pair(p, first, second, reg):
    p.emit(NEW, reg)
    p.emit(SET, reg, 0, first)
    p.emit(SET, reg, 1, second)


def load_four(p, a, b, c, d):
    """Two pairs in r1 and r2, then their four parts read back from them into r3..r6."""
    for n, reg in zip((a, b, c, d), (3, 4, 5, 6)):
        build(p, n, reg, 15)
    pair(p, 3, 4, 1)
    pair(p, 5, 6, 2)
    for reg, (src, label) in zip((3, 4, 5, 6), ((1, 0), (1, 1), (2, 0), (2, 1))):
        p.emit(GET, reg, src, label)


def program(op, args):
    p = Prog()
    kind = op[0]
    if kind == "N":
        x, y = args
        if op in ("N-eq", "N-le"):
            p.emit(NEW, 8)
        build(p, x, 1, 5)
        build(p, y, 2, 5)
        if op == "N-add":
            emit_add(p, 3, 1, 2, 4, 5)
        elif op == "N-mul":
            emit_mul(p, 3, 1, 2, 4, 6, 5)
        elif op == "N-eq":
            emit_eq(p, 3, 1, 2, 4, 6, 8)
        else:
            emit_le(p, 3, 1, 2, 4, 6, 8)
    else:
        a, b, c, d = args                    # integers: (a - b), (c - d); rationals: a/b and c/d
        eq = op.endswith("eq")
        if eq:
            p.emit(NEW, 14)
        load_four(p, a, b, c, d)
        if op == "Z-add":
            emit_add(p, 7, 3, 5, 11, 12)
            emit_add(p, 8, 4, 6, 11, 12)
            pair(p, 7, 8, 9)
        elif op == "Z-mul":
            emit_mul(p, 7, 3, 5, 11, 12, 13)
            emit_mul(p, 8, 4, 6, 11, 12, 13)
            emit_add(p, 9, 7, 8, 11, 13)
            emit_mul(p, 7, 3, 6, 11, 12, 13)
            emit_mul(p, 8, 4, 5, 11, 12, 13)
            emit_add(p, 10, 7, 8, 11, 13)
            pair(p, 9, 10, 14)
        elif op == "Z-eq":
            emit_add(p, 7, 3, 6, 11, 12)
            emit_add(p, 8, 5, 4, 11, 12)
            emit_eq(p, 9, 7, 8, 11, 12, 14)
        elif op == "Q-add":
            emit_mul(p, 7, 3, 6, 11, 12, 13)
            emit_mul(p, 8, 5, 4, 11, 12, 13)
            emit_add(p, 9, 7, 8, 11, 13)
            emit_mul(p, 10, 4, 6, 11, 12, 13)
            pair(p, 9, 10, 14)
        elif op == "Q-mul":
            emit_mul(p, 7, 3, 5, 11, 12, 13)
            emit_mul(p, 8, 4, 6, 11, 12, 13)
            pair(p, 7, 8, 14)
        elif op == "Q-eq":
            emit_mul(p, 7, 3, 6, 11, 12, 13)
            emit_mul(p, 8, 5, 4, 11, 12, 13)
            emit_eq(p, 9, 7, 8, 11, 12, 14)
    p.emit(HALT)
    return p.code()


RESULT_REG = {"N-add": 3, "N-mul": 3, "N-eq": 3, "N-le": 3, "Z-add": 9, "Z-mul": 14, "Z-eq": 9,
              "Q-add": 14, "Q-mul": 14, "Q-eq": 9}


def chain(rows, e):
    n = 0
    while e:
        n, e = n + 1, rows[e - 1][0]
    return n


def value(op, state):
    reg = state["regs"][RESULT_REG[op]]
    rows = state["relations"]
    if op in ("N-add", "N-mul"):
        return chain(rows, reg)
    if op.endswith("eq") or op == "N-le":
        return reg != 0
    p, n = chain(rows, rows[reg - 1][0]), chain(rows, rows[reg - 1][1])
    return p - n if op.startswith("Z") else [p, n]


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    runs = manifest["per_run"]
    jobs = []
    for key in runs:
        op, args = key.split(":")
        jobs.append((key, program(op, [int(a) for a in args.split(",")])))
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        done = dict(zip([j[0] for j in jobs], Q.run_driver(exe, jobs)))

    ops = sorted({k.split(":")[0] for k in runs})
    checks, differ = [], {}

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    totals = {op: {"runs": 0, "halted": 0, "oom": 0, "executed": 0, "wrong_value": 0, "other_failure": 0, "backend_divergences": 0}
              for op in ops}
    for key, r in done.items():
        op = key.split(":")[0]
        status, executed, allocations, val, demand = runs[key]
        c, t = r["c"], totals[op]
        t["runs"] += 1
        t["backend_divergences"] += 0 if r["backends_equal"] else 1
        got = STATUS[c["status"]]
        bad = got != status
        if status == "FAILED":
            if got == "FAILED" and (ERROR[c["error"]] != "OOM" or c["entity_count"] != 32):
                bad, t["other_failure"] = True, t["other_failure"] + 1
            t["oom"] += got == "FAILED"
        elif got == "HALTED":
            t["halted"] += 1
            t["executed"] += c["executed"]
            if c["executed"] != executed or c["allocations"] != allocations:
                bad = True
            if value(op, c) != val:
                bad, t["wrong_value"] = True, t["wrong_value"] + 1
        if bad:
            differ.setdefault(op, []).append(key)
    for op in ops:
        s, t = manifest["summary"][op], totals[op]
        check("%s: runs" % op, s["runs"], t["runs"])
        check("%s: halted" % op, s["halted"], t["halted"])
        check("%s: out of memory at entity 32" % op, s["oom"], t["oom"])
        check("%s: instructions executed by the halted runs" % op, s["executed_in_total_of_halted"], t["executed"])
        check("%s: halted runs with a wrong value" % op, 0, t["wrong_value"])
        check("%s: backend divergences" % op, 0, t["backend_divergences"])
        check("%s: runs that differ from the manifest in any field" % op, [], sorted(differ.get(op, []))[:5])

    for key in ("N-mul:4,5", "N-mul:4,6", "N-add:11,10", "N-add:11,11", "Z-mul:3,0,1,3", "Q-add:1,2,1,3", "Q-add:1,3,2,3"):
        want, c = runs[key], done[key]["c"]
        check("probe %s: status" % key, want[0], STATUS[c["status"]])
        if want[0] == "HALTED":
            check("probe %s: value" % key, want[3], value(key.split(":")[0], c))

    result = {"case": manifest["case"], "question": manifest["question"], "core_revision": rev, "checks": checks,
              "totals": totals, "runs_in_all": len(done), "all_as_predicted": all(c["ok"] for c in checks)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    for c in checks:
        print("%-4s %s: expected %s, observed %s" % ("ok" if c["ok"] else "DIFF", c["check"], c["expected"], c["observed"]))
    print("runs:", len(done), "as predicted:", result["all_as_predicted"])
    return 0 if result["all_as_predicted"] else 1


if __name__ == "__main__":
    sys.exit(main())
