#!/usr/bin/env python3
"""Q-0006: quantities with a dimension, a unit and a frame, on the pinned core.

    python3 analysis/q0006/run.py            writes analysis/results/q0006.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. It uses the driver of analysis/q0002 and the routines of
analysis/q0004, unchanged, and compares each of the 21 cases with analysis/q0006/manifest.json, written by predict.py and committed
before this script was run. No seed. Host operations: writing the world model (the symbols and the rules as labels) and the two inputs,
starting the driver, and reading the outcome. Every check, conversion, sum, comparison and refusal is done by the core.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0006.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A4 = _load("q0004_run", ("analysis", "q0004", "run.py"))
Q = A4.Q
NEW, GET, SET, COPY, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.COPY, Q.JEQ, Q.HALT
STATUS = Q.STATUS
SKIP_DIMENSION_CHECK = False        # set by a test, to see that the check can fail
DEFAULT_MISSING_FRAME = False       # set by a test, to see that the check can fail

DIMS = ["LEN", "TIME", "TABS", "TDIF", "SPEED"]
PARTNER = {"LEN": "LEN", "TIME": "TIME", "TDIF": "TDIF", "TABS": "TDIF"}
REASON = {frozenset([0]): "DIM", frozenset([1]): "KIND", frozenset([2]): "FRAME", frozenset([3]): "MISSING_FRAME",
          frozenset([0, 1]): "ZERO"}
CODES = {"DIM": [0], "KIND": [1], "FRAME": [2], "MISSING_FRAME": [3], "ZERO": [0, 1]}


class Builder:
    def __init__(self):
        self.p, self.ent, self.names = A4.Prog(), 0, {}

    def new(self, reg, name=None):
        self.p.emit(NEW, reg)
        self.ent += 1
        if name:
            self.names[self.ent] = name

    def chain(self, n, reg, tmp):
        self.p.emit(COPY, reg, 0)
        if n:
            self.new(reg)
            for _ in range(n - 1):
                self.new(tmp)
                self.p.emit(SET, tmp, 0, reg)
                self.p.emit(COPY, reg, tmp)


def program(case):
    op, a, b = case["op"], case["a"], case["b"]
    b_ = Builder()
    p = b_.p
    if op == "eq":
        b_.new(15, "TOKEN")
    dims = {a["d"], b["d"]}
    if "TABS" in dims:
        dims.add("TDIF")
    if op == "div":
        dims |= {"LEN", "TIME", "SPEED"}
    dreg = {}
    for d in DIMS:
        if d in dims:
            dreg[d] = 4 + len(dreg)
            b_.new(dreg[d], d)
    units = {x for x in (a["u"], b["u"])}
    if "YD" in units:
        units.add("FT")
    ureg = {}
    for u in ("FT", "YD", "U"):
        if u in units:
            ureg[u] = 9 + len(ureg)
            b_.new(ureg[u], u)
    freg = {}
    for f in ("F1", "F2"):
        if f in (a["f"], b["f"]):
            freg[f] = 12 + len(freg)
            b_.new(freg[f], f)
    for d, r in dreg.items():
        if d != "SPEED":
            p.emit(SET, r, 0, dreg[PARTNER[d]])
            p.emit(SET, r, 1, r)
    if "LEN" in dreg and "TIME" in dreg and "SPEED" in dreg:
        p.emit(SET, dreg["LEN"], 2, dreg["TIME"])
        p.emit(SET, dreg["LEN"], 3, dreg["SPEED"])
    if "YD" in ureg:
        p.emit(SET, ureg["YD"], 0, ureg["FT"])
        b_.chain(3, 14, 1)
        p.emit(SET, ureg["YD"], 1, 14)
    for qreg, q in ((2, a), (3, b)):
        b_.chain(q["v"], 14, 1)
        b_.new(qreg)
        if q["v"]:
            p.emit(SET, qreg, 0, 14)
        p.emit(SET, qreg, 1, dreg[q["d"]])
        p.emit(SET, qreg, 2, ureg[q["u"]])
        if q["f"]:
            p.emit(SET, qreg, 3, freg[q["f"]])

    L = {k: p.label() for k in ("MISSING", "FRAME", "FOK", "DIM", "KIND", "ZERO", "DOK", "RULE1", "RULE2", "SAME", "SAMEU",
                                "CONV1", "CONV2", "COMMON")}
    p.emit(GET, 8, 2, 3)
    p.emit(GET, 9, 3, 3)
    if not DEFAULT_MISSING_FRAME:
        p.jeq(8, 0, L["MISSING"])
        p.jeq(9, 0, L["MISSING"])
    p.jeq(8, 9, L["FOK"])
    p.jump(L["FRAME"])
    p.here(L["FOK"])
    p.emit(GET, 4, 2, 1)
    p.emit(GET, 5, 3, 1)
    if op == "div":
        p.emit(GET, 12, 4, 2)
        p.jeq(12, 0, L["DIM"])
        p.jeq(12, 5, L["DOK"])
        p.jump(L["DIM"])
        p.here(L["DOK"])
        p.emit(GET, 11, 3, 0)
        p.jeq(11, 0, L["ZERO"])
        p.emit(GET, 10, 2, 0)
        p.emit(NEW, 12)
        p.emit(SET, 12, 0, 10)
        p.emit(SET, 12, 1, 11)
        p.emit(NEW, 1)
        p.emit(SET, 1, 0, 12)
        p.emit(GET, 13, 4, 3)
        p.emit(SET, 1, 1, 13)
        p.emit(SET, 1, 3, 8)
        p.emit(HALT)
    else:
        if SKIP_DIMENSION_CHECK:
            p.jump(L["DOK"])
        elif op == "eq":
            p.jeq(4, 5, L["DOK"])
            p.jump(L["DIM"])
        else:
            p.jeq(4, 5, L["SAME"])
            p.emit(GET, 12, 4, 0)
            p.jeq(12, 5, L["RULE1"])
            p.emit(GET, 12, 5, 0)
            p.jeq(12, 4, L["RULE2"])
            p.jump(L["DIM"])
            p.here(L["SAME"])
            p.emit(GET, 12, 4, 0)
            p.jeq(12, 4, L["RULE1"])
            p.jump(L["KIND"])
            p.here(L["RULE2"])
            p.emit(GET, 4, 5, 1)
            p.jump(L["DOK"])
            p.here(L["RULE1"])
            p.emit(GET, 4, 4, 1)
        p.here(L["DOK"])
        p.emit(GET, 6, 2, 2)
        p.emit(GET, 7, 3, 2)
        p.jeq(6, 7, L["SAMEU"])
        p.emit(GET, 12, 6, 0)
        p.jeq(12, 7, L["CONV1"])
        p.emit(GET, 12, 7, 0)
        p.jeq(12, 6, L["CONV2"])
        p.jump(L["DIM"])
        p.here(L["CONV1"])
        p.emit(GET, 10, 2, 0)
        p.emit(GET, 11, 6, 1)
        A4.emit_mul(p, 12, 10, 11, 13, 14, 1)
        p.emit(COPY, 10, 12)
        p.emit(GET, 11, 3, 0)
        p.emit(COPY, 6, 7)
        p.jump(L["COMMON"])
        p.here(L["CONV2"])
        p.emit(GET, 11, 3, 0)
        p.emit(GET, 10, 7, 1)
        A4.emit_mul(p, 12, 11, 10, 13, 14, 1)
        p.emit(COPY, 11, 12)
        p.emit(GET, 10, 2, 0)
        p.jump(L["COMMON"])
        p.here(L["SAMEU"])
        p.emit(GET, 10, 2, 0)
        p.emit(GET, 11, 3, 0)
        p.here(L["COMMON"])
        if op == "add":
            A4.emit_add(p, 12, 10, 11, 13, 14)
            p.emit(NEW, 1)
            p.emit(SET, 1, 0, 12)
            p.emit(SET, 1, 1, 4)
            p.emit(SET, 1, 2, 6)
            p.emit(SET, 1, 3, 8)
        else:
            A4.emit_eq(p, 12, 10, 11, 13, 14, 15)
            p.emit(COPY, 1, 12)
        p.emit(HALT)
    for reason in ("MISSING", "FRAME", "DIM", "KIND", "ZERO"):
        p.here(L[reason])
        p.emit(NEW, 1)
        for k in CODES["MISSING_FRAME" if reason == "MISSING" else reason]:
            p.emit(SET, 1, k, 1)
        p.emit(HALT)
    return p.code(), b_.names


def outcome(op, state, names):
    e, rows = state["regs"][1], state["relations"]
    if e == 0:
        return {"bool": False}
    row = rows[e - 1]
    selfset = frozenset(k for k in range(4) if row[k] == e)
    if selfset:
        return {"refused": REASON[selfset]}
    if op == "eq":
        return {"bool": True}
    if op == "div":
        pair = rows[row[0] - 1]
        return {"ratio": [A4.chain(rows, pair[0]), A4.chain(rows, pair[1])], "dim": names[row[1]], "frame": names.get(row[3])}
    return {"value": A4.chain(rows, row[0]), "dim": names[row[1]], "unit": names[row[2]], "frame": names.get(row[3])}


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    cases = manifest["cases"]
    built = {k: program(c) for k, c in cases.items()}
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        runs = dict(zip(cases, Q.run_driver(exe, [("c%02d" % i, built[k][0]) for i, k in enumerate(cases)])))
    checks, got = [], {}

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    not_halted = [k for k, r in runs.items() if STATUS[r["c"]["status"]] != "HALTED"]
    for k, c in cases.items():
        r = runs[k]["c"]
        got[k] = outcome(c["op"], r, built[k][1]) if STATUS[r["status"]] == "HALTED" else {"status": STATUS[r["status"]]}
    check("cases run", 21, len(runs))
    check("cases that halted", [], not_halted)
    check("backend divergences", 0, sum(0 if r["backends_equal"] else 1 for r in runs.values()))
    check("cases whose outcome differs from the manifest", [], [k for k, c in cases.items() if got[k] != c["expected"]])
    refused = [k for k, c in cases.items() if "refused" in c["expected"]]
    check("cases that the manifest refuses and the core computed", [], [k for k in refused if "refused" not in got[k]])
    check("cases that the manifest computes and the core refused", [],
          [k for k, c in cases.items() if "refused" not in c["expected"] and "refused" in got[k]])
    check("refusals by reason", {r: sum(1 for k in refused if cases[k]["expected"]["refused"] == r) for r in
                                 ("DIM", "KIND", "FRAME", "MISSING_FRAME", "ZERO")},
          {r: sum(1 for k in refused if got[k].get("refused") == r) for r in ("DIM", "KIND", "FRAME", "MISSING_FRAME", "ZERO")})
    result = {"case": manifest["case"], "question": manifest["question"], "core_revision": rev, "checks": checks,
              "outcomes": got, "entities": {k: runs[k]["c"]["entity_count"] for k in cases},
              "instructions_executed_not_compared": {k: runs[k]["c"]["executed"] for k in cases},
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
