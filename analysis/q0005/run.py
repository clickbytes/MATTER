#!/usr/bin/env python3
"""Q-0005: the four states of knowledge on the 18 worlds of CTX-C, on the pinned core.

    python3 analysis/q0005/run.py            writes analysis/results/q0005.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. It uses the driver and the helpers of
analysis/q0002, unchanged, and reads every expected value from analysis/q0005/manifest.json, committed before this script
was run. No seed. Host operations: building the program bytes, writing the energy table as linking SETs, starting the
driver, reading the final table and classifying; every cut, and the decision of E=4, is done by the core.
"""

import importlib.util
import itertools
import json
import os
import subprocess
import sys
import tempfile
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0005.json")


def _load_q0002():
    spec = importlib.util.spec_from_file_location("q0002_run", os.path.join(ROOT, "analysis", "q0002", "run.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


Q = _load_q0002()
NEW, GET, SET, JEQ, HALT = Q.NEW, Q.GET, Q.SET, Q.JEQ, Q.HALT
STATUS, ERROR = Q.STATUS, Q.ERROR

MASSES, SPEEDS, CHARGES = (1, 2), (0, 1, 2), (-1, 0, 1)
WORLDS = [(m, v, q) for m in MASSES for v in SPEEDS for q in CHARGES]
ORDER = ["v=2", "E=4", "q=0", "m=1"]
QUERIES = ["m", "v", "q", "E", "p", "r"]


def energy(m, v):
    return F(m * v * v, 2)


PREDICATE = {"v=2": lambda w: w[1] == 2, "E=4": lambda w: energy(w[0], w[1]) == 4,
             "q=0": lambda w: w[2] == 0, "m=1": lambda w: w[0] == 1}
ENERGY_SYMBOLS = [F(1, 2), F(2), F(1), F(4), F(0)]            # entities 13..17
NODES = [(m, v) for m in MASSES for v in SPEEDS]               # speed nodes, entities 4..9, registers r4..r9


# ---- the encoding ----------------------------------------------------------------------------------------

def build():
    ins = [(NEW, 1), (NEW, 2), (NEW, 3), (SET, 1, 0, 2), (SET, 1, 1, 3)]
    for i, (m, v) in enumerate(NODES):
        ins += [(NEW, 4 + i), (SET, 2 + MASSES.index(m), v, 4 + i)]
    ins += [(NEW, 10), (NEW, 11), (NEW, 12)]
    for i in range(len(NODES)):
        ins += [(SET, 4 + i, label, 10 + label) for label in range(3)]
    for e in ENERGY_SYMBOLS:
        reg = 14 if e == 4 else 13
        ins.append((NEW, reg))
        ins += [(SET, 4 + i, 3, reg) for i, (m, v) in enumerate(NODES) if energy(m, v) == e]
    ins += [(NEW, 13), (SET, 1, 2, 13)]
    return ins


def observe(name, start):
    """The program of one observation; start is the index of its first instruction (for the JEQ targets)."""
    if name == "v=2":
        return [(SET, 2 + k, v, 0) for k in range(2) for v in (0, 1)]
    if name == "m=1":
        return [(SET, 1, 1, 0)]
    if name == "q=0":
        return [(SET, 4 + i, label, 0) for i in range(len(NODES)) for label in (0, 2)]
    if name == "E=4":
        ins = []
        for i, (m, v) in enumerate(NODES):
            at = start + len(ins)
            ins += [(GET, 13, 4 + i, 3), (JEQ, 13, 14, at + 3), (SET, 2 + MASSES.index(m), v, 0)]
        return ins
    raise ValueError(name)


def program(applied):
    ins = build()
    for name in applied:
        ins += observe(name, len(ins))
    return ins + [(HALT,)]


# ---- reading and the reference ---------------------------------------------------------------------------

def text(x):
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def describe(values):
    values = sorted(set(values))
    if not values:
        return "CONTRADICTION"
    shown = ",".join(text(F(x)) for x in values)
    return ("EXACT:" if len(values) == 1 else "UNKNOWN:") + shown


def classify(worlds, inapplicable, absent):
    """worlds are (m, v, q, E) tuples. The six queries as text."""
    out = {"m": describe([w[0] for w in worlds]), "v": describe([w[1] for w in worlds]),
           "q": describe([w[2] for w in worlds]), "E": describe([w[3] for w in worlds])}
    out["p"] = "INAPPLICABLE" if inapplicable else "UNKNOWN"
    out["r"] = "ABSENT" if absent else "UNKNOWN"
    return out


def reference(applied):
    """Direct enumeration. It shares no function with the reading above: its own formatting of the six queries."""
    kept = [w for w in WORLDS if all(PREDICATE[o](w) for o in applied)]

    def say(values):
        values = sorted(set(values))
        if len(values) == 0:
            return "CONTRADICTION"
        body = ",".join(str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)
                        for x in map(F, values))
        return ("EXACT:" if len(values) == 1 else "UNKNOWN:") + body
    return kept, {"m": say(w[0] for w in kept), "v": say(w[1] for w in kept), "q": say(w[2] for w in kept),
                  "E": say(energy(w[0], w[1]) for w in kept), "p": "INAPPLICABLE", "r": "ABSENT"}


def read(rows):
    """The worlds of a final relation table, by following the non-null labels from entity 1."""
    mass, charge, symbol = {2: 1, 3: 2}, {10: -1, 11: 0, 12: 1}, dict(zip(range(13, 18), ENERGY_SYMBOLS))
    worlds = []
    for ml in (0, 1):
        node = rows[0][ml]
        if not node:
            continue
        for v in SPEEDS:
            speed = rows[node - 1][v]
            if not speed:
                continue
            for ql in range(3):
                c = rows[speed - 1][ql]
                if c:
                    worlds.append((mass[node], v, charge[c], symbol[rows[speed - 1][3]]))
    return sorted(worlds), classify(worlds, rows[0][2] == 18, rows[0][3] == 0)


# ---- the run ---------------------------------------------------------------------------------------------

def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != manifest["core"]["revision"]:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, manifest["core"]["revision"]))
    exp = manifest["expected"]
    checks = []

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    perms = list(itertools.permutations(ORDER))
    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)
        jobs = [("p%02d_%d" % (n, k), program(perm[:k])) for n, perm in enumerate(perms) for k in range(5)]
        jobs += [("s%s" % "".join("1" if o in sub else "0" for o in ORDER), program([o for o in ORDER if o in sub]))
                 for r in range(5) for sub in itertools.combinations(ORDER, r)]
        runs = {j[0]: r for j, r in zip(jobs, Q.run_driver(exe, jobs))}

    # 1. canonical prefixes
    for k, want in enumerate(exp["canonical_prefixes"]):
        s = runs["p00_%d" % k]["c"]
        worlds, got = read(s["relations"])
        check("prefix %d: status" % k, "HALTED", STATUS[s["status"]])
        check("prefix %d: worlds" % k, want["worlds"], len(worlds))
        for qn in QUERIES:
            check("prefix %d: %s" % (k, qn), want[qn], got[qn])
    # 2. subsets
    counts = {key: len(read(runs["s" + key]["c"]["relations"])[0]) for key in exp["subsets_world_count"]["counts"]}
    check("subsets: remaining worlds of all 16", exp["subsets_world_count"]["counts"], counts)
    # 3. all orders, all prefixes
    mism = div = 0
    finals = set()
    for n, perm in enumerate(perms):
        for k in range(5):
            r = runs["p%02d_%d" % (n, k)]
            worlds, got = read(r["c"]["relations"])
            ref_worlds, ref = reference(perm[:k])
            if got != ref or worlds != sorted((m, v, q, energy(m, v)) for m, v, q in ref_worlds):
                mism += 1
            div += 0 if r["backends_equal"] else 1
            if k == 4:
                finals.add(json.dumps(r["c"]["relations"]))
    e = exp["permutations"]
    check("orders: states checked", e["states"], len(perms) * 5)
    check("orders: classification mismatches against the enumeration", e["classification_mismatches"], mism)
    check("orders: distinct final tables over the 24 orders", e["distinct_final_tables_over_24_orders"], len(finals))
    check("orders: backend divergences", e["backend_divergences"], div)
    # 4. unknown is not zero
    got2 = read(runs["p00_2"]["c"]["relations"])[1]
    u = exp["unknown_is_not_zero"]
    check("unknown is not zero: q after v=2 and E=4", u["q"], got2["q"])
    check("unknown is not zero: q is not exact zero", True, got2["q"] != u["not"])
    # 5. cost of the whole run, and its parts
    s = runs["p00_4"]["c"]
    fr = exp["full_run"]
    for k in ("status", "error"):
        check("full run: %s" % k, fr[k], (STATUS if k == "status" else ERROR)[s[k]])
    for k in ("entity_count", "executed", "allocations", "relation_writes", "searches"):
        check("full run: %s" % k, fr[k], s[k])
    parts = {"build": len(build())}
    at = parts["build"]
    for o in ORDER:
        parts[o] = len(observe(o, at))
        at += parts[o]
    parts["halt"] = 1
    # The manifest's per-part numbers are instructions *executed*: E=4 has 18 instructions and the JEQ jumps over the SET
    # of the one node whose energy is 4, so 17 are executed. The length of the program is reported as well.
    parts["E=4"] -= sum(1 for m, v in NODES if energy(m, v) == 4)
    check("instructions executed by the parts", exp["per_part_instructions"], parts)
    check("length of the program of E=4, not executed but written", 18, len(observe("E=4", 0)))
    # 6. inapplicable and absent never move
    moved = sum(1 for r in runs.values() if read(r["c"]["relations"])[1]["p"] != "INAPPLICABLE"
                or read(r["c"]["relations"])[1]["r"] != "ABSENT")
    check("inapplicable and absent unchanged in every run", 0, moved)

    result = {"case": manifest["case"], "question": manifest["question"], "core_revision": rev, "checks": checks,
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
