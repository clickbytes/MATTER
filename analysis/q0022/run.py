#!/usr/bin/env python3
"""Q-0022: a product on bit chains and the Kramers relations of hydrogen, on the pinned core.

    python3 analysis/q0022/run.py            writes analysis/results/q0022.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. Uses the driver of analysis/q0002, the Prog of
analysis/q0004, the bit chains of analysis/q0018 and the in-place sum of analysis/q0020, and compares every run with
analysis/q0022/manifest.json, written by predict.py and committed before this script existed. No seed. Host work: the formulas for <r> and
<r^2> (from memory, not compared with a source), the shapes of the programs, writing the input chains, reading the flag or the product.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0022.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R20 = _load("q0020_run", ("analysis", "q0020", "run.py"))
B18, A4, Q = R20.B18, R20.A4, R20.Q
NEW, GET, SET, COPY = Q.NEW, Q.GET, Q.SET, Q.COPY
STATUS, ERROR = Q.STATUS, Q.ERROR
NO_SHIFT = False            # set by a test: a product that never shifts the chain it adds
PERTURB = 0                 # set by a test: the host's A is wrong by this much, so a relation that holds must be refused


def bmul(p, x, y, dst, sh, xc):
    """dst := x * y. dst starts as one entity without a bit; the chain of y is shared and shifted by one new entity per bit of x."""
    top, skip, end = p.label(), p.label(), p.label()
    p.emit(NEW, dst)
    p.emit(COPY, sh, y)
    p.emit(COPY, xc, x)
    p.here(top)
    p.jeq(xc, 0, end)
    p.emit(GET, 9, xc, 1)
    p.jeq(9, 0, skip)
    R20.iadd(p, dst, sh)
    p.here(skip)
    p.emit(GET, xc, xc, 0)
    p.jeq(xc, 0, end)
    if not NO_SHIFT:
        p.emit(NEW, 10)
        p.emit(SET, 10, 0, sh)
        p.emit(COPY, sh, 10)
    p.jump(top)
    p.here(end)


def shl(p, dst, src, k):
    p.emit(COPY, dst, src)
    for _ in range(k):
        p.emit(NEW, 10)
        p.emit(SET, 10, 0, dst)
        p.emit(COPY, dst, 10)


def state(n, l):
    p, q = n * n, l * (l + 1)
    return p, q, 3 * p - q + PERTURB, 5 * p + 1 - 3 * q


def program(key):
    kind, args = key.split(":")
    v = [int(a) for a in args.split(",")]
    pr = A4.Prog()
    pr.emit(NEW, B18.ONE)
    if kind == "M":
        B18.bbuild(pr, v[0], 1)
        B18.bbuild(pr, v[1], 2)
        bmul(pr, 1, 2, 13, 14, 15)
    else:
        p, q, A, s = state(*v)
        S = p * s
        if kind == "K1":
            B18.bbuild(pr, A, 1)
            B18.bbuild(pr, q, 2)
            B18.badd(pr, 13, 1, 2)
            B18.bbuild(pr, 3 * p, 14)
            B18.beq(pr, 15, 13, 14)
        elif kind == "K2a":
            B18.bbuild(pr, p, 1)
            B18.bbuild(pr, s, 2)
            bmul(pr, 1, 2, 13, 14, 15)
            B18.bbuild(pr, S, 1)
            B18.beq(pr, 15, 13, 1)
        elif kind == "K2b":
            B18.bbuild(pr, 3, 1)
            B18.bbuild(pr, s, 2)
            bmul(pr, 1, 2, 13, 14, 15)
            if q:
                B18.bbuild(pr, q, 1)
                shl(pr, 2, 1, 2)
                B18.badd(pr, 13, 13, 2)
            B18.bbuild(pr, 5, 1)
            B18.bbuild(pr, A, 2)
            bmul(pr, 1, 2, 14, 15, 1)
            B18.bbuild(pr, 3, 1)
            B18.badd(pr, 14, 14, 1)
            B18.beq(pr, 15, 13, 14)
    pr.emit(Q.HALT)
    return pr.code()


def value(key, c):
    if key.startswith("M"):
        return R20.B18.decode(c["relations"], c["regs"][13])
    return c["regs"][15] != 0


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
            bad = c["allocations"] != allocations or c["entity_count"] != entities or value(key, c) != val
        if got == "HALTED":
            row.update(allocations=c["allocations"], value=value(key, c))
        if not r.get("backends_equal", True):
            bad = True
        observed[key] = row
        if bad:
            differ.append(key)
    check("runs", len(runs), len(done))
    check("halted", len(manifest["expectation"]["halted"]), sum(1 for r in observed.values() if r["status"] == "HALTED"))
    check("out of memory at entity 32", len(manifest["expectation"]["failed"]),
          sum(1 for r in observed.values() if r.get("error") == "OOM"))
    check("backend divergences", 0, sum(0 if r.get("backends_equal", True) else 1 for r in done.values()))
    check("K1 and K2a hold for the six states", True,
          all(observed["%s:%s" % (k, st)].get("value") is True for k in ("K1", "K2a") for st in ("1,0", "2,0", "2,1", "3,0", "3,1", "3,2")))
    check("K2b does not fit for any state", True,
          all(observed["K2b:%s" % st]["status"] == "FAILED" for st in ("1,0", "2,0", "2,1", "3,0", "3,1", "3,2")))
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
