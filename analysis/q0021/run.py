#!/usr/bin/env python3
"""Q-0021: the orbital count by a loop that ends on the answer, on the pinned core.

    python3 analysis/q0021/run.py            writes analysis/results/q0021.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. Uses the driver of analysis/q0002 (its line buffer enlarged
in this iteration), the Prog of analysis/q0004, the bit chains of analysis/q0018 and the in-place sum of analysis/q0020, and compares
every run with analysis/q0021/manifest.json, written by predict.py and committed before this script existed. No seed. Host work: the law,
the host's n*n, the chain 2, reading the final flag.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0021.json")


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R20 = _load("q0020_run", ("analysis", "q0020", "run.py"))
B18, A4, Q = R20.B18, R20.A4, R20.Q
STATUS, ERROR = Q.STATUS, Q.ERROR
NO_CARRY = False            # set by a test: an in-place sum that drops its carry


def program(n):
    p = A4.Prog()
    p.emit(Q.NEW, B18.ONE)
    B18.bbuild(p, 1, 1)
    B18.bbuild(p, 1, 2)
    B18.bbuild(p, 2, 14)
    B18.bbuild(p, n * n, 13)
    top, body, done = p.label(), p.label(), p.label()
    p.here(top)
    B18.beq(p, 9, 1, 13)
    p.jeq(9, 0, body)
    p.jump(done)
    p.here(body)
    R20.iadd(p, 2, 14)
    R20.iadd(p, 1, 2)
    p.jump(top)
    p.here(done)
    p.emit(Q.COPY, 15, 9)
    p.emit(Q.HALT)
    return p.code()


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    R20.NO_CARRY = NO_CARRY
    runs = manifest["per_run"]
    jobs = [(k.replace(":", "_"), program(int(k.split(":")[1]))) for k in runs]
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
    top = max([int(k.split(":")[1]) for k, v in observed.items() if v["status"] == "HALTED"] or [0])
    check("runs", len(runs), len(done))
    check("halted", len(manifest["expectation"]["halted"]), sum(1 for r in observed.values() if r["status"] == "HALTED"))
    check("out of memory at entity 32", len(manifest["expectation"]["failed"]),
          sum(1 for r in observed.values() if r.get("error") == "OOM"))
    check("backend divergences", 0, sum(0 if r.get("backends_equal", True) else 1 for r in done.values()))
    check("the highest level counted by the loop", ff - 1, top)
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
