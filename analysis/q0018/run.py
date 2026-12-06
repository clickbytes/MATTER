#!/usr/bin/env python3
"""Q-0018: the hydrogen levels again, with a number stored as a chain of its bits, on the pinned core.

    python3 analysis/q0018/run.py            writes analysis/results/q0018.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. Uses the driver of analysis/q0002 and the Prog of
analysis/q0004, unchanged, and compares every run with analysis/q0018/manifest.json, written by predict.py and committed before this
script existed. No seed. The routines here are new: a build, a sum with carry and an equality on bit chains. Host work: the law, the
unit, the product n*n, writing the input chains and decoding the final chain.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0018.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


A4 = _load("q0004_run", ("analysis", "q0004", "run.py"))
Q = A4.Q
NEW, GET, SET, COPY, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.COPY, Q.JEQ, Q.HALT
STATUS, ERROR = Q.STATUS, Q.ERROR
DROP_CARRY = False          # set by a test: a sum that never carries
ALWAYS_YES = False          # set by a test: an equality that always says yes
ONE = 8                     # the register that holds the token of a one bit
CX, CY, CR, SM, CO, TL, T, BX, BY = 3, 4, 5, 6, 7, 9, 10, 11, 12


def bbuild(p, n, reg, tmp=12):
    """n as a chain of its bits, least significant first; zero is the null register."""
    top = n.bit_length() - 1
    for k in range(top, -1, -1):
        p.emit(NEW, tmp)
        if k != top:
            p.emit(SET, tmp, 0, reg)
        if (n >> k) & 1:
            p.emit(SET, tmp, 1, ONE)
        p.emit(COPY, reg, tmp)


def _link(p, dst):
    first, done = p.label(), p.label()
    p.jeq(TL, 0, first)
    p.emit(SET, TL, 0, T)
    p.jump(done)
    p.here(first)
    p.emit(COPY, dst, T)
    p.here(done)
    p.emit(COPY, TL, T)


def badd(p, dst, x, y):
    top, chk, body, fin, end, xs, ys = (p.label() for _ in range(7))
    p.emit(COPY, CX, x)
    p.emit(COPY, CY, y)
    p.emit(COPY, dst, 0)
    p.emit(COPY, TL, 0)
    p.emit(COPY, CR, 0)
    p.here(top)
    p.jeq(CX, 0, chk)
    p.jump(body)
    p.here(chk)
    p.jeq(CY, 0, fin)
    p.here(body)
    p.emit(COPY, BX, 0)
    p.jeq(CX, 0, xs)
    p.emit(GET, BX, CX, 1)
    p.emit(GET, CX, CX, 0)
    p.here(xs)
    p.emit(COPY, BY, 0)
    p.jeq(CY, 0, ys)
    p.emit(GET, BY, CY, 1)
    p.emit(GET, CY, CY, 0)
    p.here(ys)
    p.emit(COPY, SM, 0)
    p.emit(COPY, CO, 0)
    for b in (BX, BY, CR):
        skip, setone = p.label(), p.label()
        p.jeq(b, 0, skip)
        p.jeq(SM, 0, setone)
        p.emit(COPY, SM, 0)
        p.emit(COPY, CO, ONE)
        p.jump(skip)
        p.here(setone)
        p.emit(COPY, SM, ONE)
        p.here(skip)
    nb = p.label()
    p.emit(NEW, T)
    p.jeq(SM, 0, nb)
    p.emit(SET, T, 1, ONE)
    p.here(nb)
    _link(p, dst)
    if not DROP_CARRY:
        p.emit(COPY, CR, CO)
    p.jump(top)
    p.here(fin)
    p.jeq(CR, 0, end)
    p.emit(NEW, T)
    p.emit(SET, T, 1, ONE)
    _link(p, dst)
    p.here(end)


def beq(p, dst, x, y):
    top, xend, same, yes, end = (p.label() for _ in range(5))
    p.emit(COPY, dst, 0)
    if ALWAYS_YES:
        p.emit(COPY, dst, ONE)
        return
    p.emit(COPY, CX, x)
    p.emit(COPY, CY, y)
    p.here(top)
    p.jeq(CX, 0, xend)
    p.jeq(CY, 0, end)
    p.emit(GET, BX, CX, 1)
    p.emit(GET, BY, CY, 1)
    p.jeq(BX, BY, same)
    p.jump(end)
    p.here(same)
    p.emit(GET, CX, CX, 0)
    p.emit(GET, CY, CY, 0)
    p.jump(top)
    p.here(xend)
    p.jeq(CY, 0, yes)
    p.jump(end)
    p.here(yes)
    p.emit(COPY, dst, ONE)
    p.here(end)


def count(p, n):
    """Register 1 gets 1 + 3 + ... + (2n - 1) by successive sums."""
    bbuild(p, 1, 1)
    for l in range(1, n):
        bbuild(p, 2 * l + 1, 2)
        badd(p, 1, 2, 1)


def program(key):
    op, args = key.split(":")
    p = A4.Prog()
    p.emit(NEW, ONE)
    if op == "GB":
        n = int(args)
        count(p, n)
        bbuild(p, n * n, 13)
        beq(p, 15, 1, 13)
    elif op == "SB":
        n = int(args)
        count(p, n)
        badd(p, 13, 1, 1)
    elif op == "LB":
        a, d, b = (int(v) for v in args.split(","))
        bbuild(p, a, 1)
        bbuild(p, d, 2)
        bbuild(p, b, 13)
        badd(p, 1, 1, 2)
        beq(p, 15, 1, 13)
    elif op == "TB":
        bbuild(p, 36, 1)
        bbuild(p, 9, 2)
        bbuild(p, 4, 13)
        if args == "one":
            bbuild(p, 5, 14)
            badd(p, 15, 13, 14)
            beq(p, 14, 15, 2)
        elif args == "all":
            end = p.label()
            for nu, lo, hi_reg, lo_reg in ((27, 1, 2, 1), (32, 1, 13, 1), (5, 2, 13, 2)):
                bbuild(p, nu, 14)
                badd(p, 15, hi_reg, 14)
                beq(p, 14, 15, lo_reg)
                p.jeq(14, 0, end)
            p.here(end)
    p.emit(HALT)
    return p.code()


def decode(rows, e):
    n, k = 0, 0
    while e:
        if rows[e - 1][1]:
            n += 1 << k
        e, k = rows[e - 1][0], k + 1
    return n


FLAG = {"GB": 15, "LB": 15, "TB": 14}


def value(key, c):
    op = key.split(":")[0]
    if op == "SB":
        return decode(c["relations"], c["regs"][13])
    if key == "TB:levels":
        return True
    return c["regs"][FLAG[op]] != 0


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
    checks, differ, observed = [], [], {}

    def check(name, expected, got):
        checks.append({"check": name, "expected": expected, "observed": got, "ok": expected == got})

    for key, r in done.items():
        status, entities, allocations, val = runs[key]
        c = r["c"]
        got = STATUS[c["status"]]
        row = {"status": got, "entities": c["entity_count"]}
        bad = got != status
        if status == "FAILED":
            if got == "FAILED":
                row["error"] = ERROR[c["error"]]
                bad = row["error"] != "OOM" or c["entity_count"] != 32
        elif got == "HALTED":
            row.update(allocations=c["allocations"], value=value(key, c))
            bad = c["allocations"] != allocations or c["entity_count"] != entities or row["value"] != val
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
    check("the table of three levels fits in one unit", "HALTED", observed["TB:levels"]["status"])
    check("the table with one line checked fits and checks", [True, "HALTED"],
          [observed["TB:one"].get("value"), observed["TB:one"]["status"]])
    check("the table with all three lines checked does not fit", "FAILED", observed["TB:all"]["status"])
    check("the highest level whose orbitals are counted", 4, max(n for n in range(1, 7) if observed["GB:%d" % n]["status"] == "HALTED"))
    check("the highest level whose spin states are counted", 4, max(n for n in range(1, 7) if observed["SB:%d" % n]["status"] == "HALTED"))
    for key in ("LB:1,3,4", "LB:1,8,9", "LB:4,5,9", "LB:9,27,36", "LB:4,32,36"):
        check("line %s checks" % key, True, observed[key].get("value"))
    check("a wrong line is refused", False, observed["LB:1,2,4"].get("value"))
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
