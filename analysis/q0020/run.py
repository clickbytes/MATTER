#!/usr/bin/env python3
"""Q-0020: the orbital counts with a sum done in place, on the pinned core.

    python3 analysis/q0020/run.py            writes analysis/results/q0020.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. Uses the driver of analysis/q0002, the Prog of
analysis/q0004 and the build and equality of analysis/q0018, unchanged, and compares every run with analysis/q0020/manifest.json,
written by predict.py and committed before this script existed. No seed. Host work: the law, the host's n*n, the bits of each addend
written as instructions, reading the final flag.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0020.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


B18 = _load("q0018_run", ("analysis", "q0018", "run.py"))
A4 = B18.A4
Q = B18.Q
NEW, GET, SET, COPY = Q.NEW, Q.GET, Q.SET, Q.COPY
STATUS, ERROR = Q.STATUS, Q.ERROR
ONE, CX, CY, CR, SM, CO, TL, T, BX, BY = B18.ONE, B18.CX, B18.CY, B18.CR, B18.SM, B18.CO, B18.TL, B18.T, B18.BX, B18.BY
STALE_BITS = False          # set by a test: a rewrite that never clears a bit that should now be zero
NO_CARRY = False            # set by a test: an in-place sum that drops its carry
EXTRA_LEVELS = (16, 24)
IP3_LEVELS = (8, 16, 17)     # a looped sum, added after the first run: its demand formula is written here, before its first run


def iadd(p, x, y):
    """x := x + y, on the chain x itself: bits are rewritten, an entity is appended only to grow it."""
    top, chk, body, fin, end, xs, ys, fresh, clr, adv, cont, nb = (p.label() for _ in range(12))
    p.emit(COPY, CX, x)
    p.emit(COPY, CY, y)
    p.emit(COPY, CR, 0)
    p.emit(COPY, TL, 0)
    p.here(top)
    p.jeq(CX, 0, chk)
    p.jump(body)
    p.here(chk)
    p.jeq(CY, 0, fin)
    p.here(body)
    p.emit(COPY, BX, 0)
    p.jeq(CX, 0, xs)
    p.emit(GET, BX, CX, 1)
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
    p.jeq(CX, 0, fresh)
    p.jeq(SM, 0, clr)
    p.emit(SET, CX, 1, ONE)
    p.jump(adv)
    p.here(clr)
    p.emit(SET, CX, 1, 0)
    p.here(adv)
    p.emit(COPY, TL, CX)
    p.emit(GET, CX, CX, 0)
    p.jump(cont)
    p.here(fresh)
    p.emit(NEW, T)
    p.jeq(SM, 0, nb)
    p.emit(SET, T, 1, ONE)
    p.here(nb)
    p.emit(SET, TL, 0, T)
    p.emit(COPY, TL, T)
    p.here(cont)
    if not NO_CARRY:
        p.emit(COPY, CR, CO)
    p.jump(top)
    p.here(fin)
    p.jeq(CR, 0, end)
    p.emit(NEW, T)
    p.emit(SET, T, 1, ONE)
    p.emit(SET, TL, 0, T)
    p.here(end)


def setchain(p, reg, value, have):
    """Rewrite the chain in reg, which has `have` entities, to hold value; entities are appended only past the old length."""
    for k in range(value.bit_length()):
        bit = (value >> k) & 1
        if k < have:
            if k == 0:
                p.emit(COPY, CX, reg)
            else:
                p.emit(GET, CX, CX, 0)
            if bit:
                p.emit(SET, CX, 1, ONE)
            elif not STALE_BITS:
                p.emit(SET, CX, 1, 0)
        else:
            p.emit(NEW, T)
            if bit:
                p.emit(SET, T, 1, ONE)
            if k == 0:
                p.emit(COPY, reg, T)
            else:
                p.emit(SET, TL, 0, T)
            p.emit(COPY, TL, T)
            continue
        p.emit(COPY, TL, CX)


def ip3(n):
    """1 token + acc b(n^2) + the addend chain b(2n-1) + the chain `two` (2) + the target 2n-1 + the host's n^2."""
    b = lambda m: m.bit_length()
    return 1 + b(n * n) + b(2 * n - 1) + 2 + b(2 * n - 1) + b(n * n)


def program(key):
    op, n = key.split(":")
    n = int(n)
    p = A4.Prog()
    p.emit(NEW, ONE)
    if op == "IP3":
        B18.bbuild(p, 1, 1)
        B18.bbuild(p, 1, 2)
        B18.bbuild(p, 2, 14)
        B18.bbuild(p, 2 * n - 1, 15)
        top, body, done = p.label(), p.label(), p.label()
        p.here(top)
        B18.beq(p, 9, 2, 15)
        p.jeq(9, 0, body)
        p.jump(done)
        p.here(body)
        iadd(p, 2, 14)
        iadd(p, 1, 2)
        p.jump(top)
        p.here(done)
        B18.bbuild(p, n * n, 13)
        B18.beq(p, 15, 1, 13)
        p.emit(Q.HALT)
        return p.code()
    B18.bbuild(p, 1, 1)
    have = 0
    for l in range(1, n):
        if op == "IP1":
            B18.bbuild(p, 2 * l + 1, 2)
        else:
            setchain(p, 2, 2 * l + 1, have)
            have = (2 * l + 1).bit_length()
        iadd(p, 1, 2)
    B18.bbuild(p, n * n, 13)
    B18.beq(p, 15, 1, 13)
    p.emit(Q.HALT)
    return p.code()


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    runs = dict(manifest["per_run"])
    inman = lambda k: k in manifest["per_run"]
    predict = _load("q0020_predict", ("analysis", "q0020", "predict.py"))
    for n in EXTRA_LEVELS:        # added AFTER the first run showed that the core refuses programs of about 4,100 instructions: not in the manifest
        for op, f in (("IP1", predict.ip1), ("IP2", predict.ip2)):
            d = f(n)
            runs["%s:%d" % (op, n)] = ["FAILED", None, d, None] if d > 32 else ["HALTED", d, d, True]
    for n in IP3_LEVELS:
        d = ip3(n)
        runs["IP3:%d" % n] = ["FAILED", None, d, None] if d > 32 else ["HALTED", d, d, True]
    jobs = [(k.replace(":", "_"), program(k)) for k in runs]
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        done = dict(zip(runs, Q.run_driver(exe, jobs)))
    checks, differ, observed = [], [], {}

    def check(name, expected, got):
        checks.append({"check": name, "expected": expected, "observed": got, "ok": expected == got})

    for key, r in done.items():
        status, entities, allocations, val = runs[key]
        if "c" not in r:
            observed[key] = {"status": "NOT LOADED", "reason": r.get("reason")}
            differ.append(key)
            continue
        c = r["c"]
        got = STATUS[c["status"]]
        row = {"status": got, "entities": c["entity_count"]}
        bad = got != status
        if status == "FAILED":
            if got == "FAILED":
                row["error"] = ERROR[c["error"]]
                bad = row["error"] != "OOM" or c["entity_count"] != 32
        elif got == "HALTED":
            row.update(allocations=c["allocations"], value=c["regs"][15] != 0)
            bad = c["allocations"] != allocations or c["entity_count"] != entities or row["value"] != val
        if not r.get("backends_equal", True):
            bad = True
        observed[key] = row
        if bad:
            differ.append(key)
    ff = manifest["first_failing_level"]
    top = lambda op: max(int(k.split(":")[1]) for k, v in observed.items() if k.startswith(op) and v["status"] == "HALTED")
    check("runs after the first run, added by the author of the run, that differ", [],
          sorted(k for k in differ if not inman(k)))
    check("runs of the manifest", len(manifest["per_run"]), sum(1 for k in done if inman(k)))
    check("runs of the manifest that halted", len(manifest["expectation"]["halted"]),
          sum(1 for k, r in observed.items() if inman(k) and r["status"] == "HALTED"))
    check("runs of the manifest out of memory at entity 32", len(manifest["expectation"]["failed"]),
          sum(1 for k, r in observed.items() if inman(k) and r.get("error") == "OOM"))
    check("runs the core did not load", [], sorted(k for k, r in observed.items() if r["status"] == "NOT LOADED"))
    check("backend divergences", 0, sum(0 if r.get("backends_equal", True) else 1 for r in done.values()))
    check("IP1: the highest level counted", ff["IP1"] - 1, top("IP1"))
    check("IP2: the highest level counted", ff["IP2"] - 1, top("IP2"))
    check("runs of the manifest that differ in any field", [], sorted(k for k in differ if inman(k)))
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
