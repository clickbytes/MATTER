#!/usr/bin/env python3
"""Q-0002 / CTX-B: ordered tuples of arity 0..4 on the pinned core, read back from its final state.

    python3 analysis/q0002/run.py            writes analysis/results/q0002.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. The driver is compiled in a
temporary directory from the core's own sources; nothing under vendor/ is written. Every expected value is read
from analysis/q0002/manifest.json, which was committed before this script was run. No seed: nothing is random.

Host operations, all listed in the output under "host_operations": building the bytes of each program, starting
the driver, reading the final state, decoding it. Nothing is done to the state between the first instruction and
the last: the driver runs the core to a stop.
"""

import itertools
import json
import os
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "analysis", "q0002")
NATIVE = os.path.join(ROOT, "vendor", "NOVA", "native")
OUT = os.path.join(ROOT, "analysis", "results", "q0002.json")

NEW, GET, SET, COPY, JEQ, HALT = 1, 2, 3, 4, 5, 6
STATUS = {0: "RUNNING", 1: "HALTED", 2: "EXHAUSTED", 3: "FAILED"}
ERROR = {0: "none", 1: "BUDGET", 2: "OOM", 3: "NULL_SOURCE", 4: "BAD_ENTITY", 5: "BAD_OPCODE"}
NAMES = {1: "A", 2: "B"}          # identity assignment of the encoding: A is entity 1, B is entity 2


def program_bytes(instructions):
    head = b"REL1" + struct.pack("<HHHHII", 1, 20, 16, 0, len(instructions), 0)
    return head + b"".join(struct.pack("<IIII", *(list(i) + [0] * (4 - len(i)))) for i in instructions)


def tuple_instructions(tup, allocate_identities=True):
    """The program of the encoding: r1 = A, r2 = B, r3 = the tuple entity; argument i is written to label i."""
    reg = {"A": 1, "B": 2}
    ins = [(NEW, 1), (NEW, 2), (NEW, 3)]
    ins += [(SET, 3, i, reg[x]) for i, x in enumerate(tup)]
    return ins + [(HALT,)]


def residency_instructions(tuples):
    reg = {"A": 1, "B": 2}
    ins = [(NEW, 1), (NEW, 2)]
    for tup in tuples:
        ins.append((NEW, 3))
        ins += [(SET, 3, i, reg[x]) for i, x in enumerate(tup)]
    return ins + [(HALT,)]


def build_driver(tmp):
    exe = os.path.join(tmp, "tuple_driver")
    cmd = ["gcc", "-O2", "-std=c17", "-Wall", "-Wextra", "-Werror", "-I", NATIVE, "-o", exe,
           os.path.join(HERE, "tuple_driver.c"), os.path.join(NATIVE, "rel_vm.c"), os.path.join(NATIVE, "rel_vm.S")]
    subprocess.run(cmd, check=True)
    return exe


def run_driver(exe, programs):
    text = "".join("%s %s\n" % (name, program_bytes(ins).hex()) for name, ins in programs)
    done = subprocess.run([exe], input=text, capture_output=True, text=True, check=True)
    return [json.loads(line) for line in done.stdout.splitlines()]


def decode(relations_of_tuple_entity):
    """Read a tuple back from the labels of its entity: arguments up to the first unset label."""
    out = []
    for target in relations_of_tuple_entity:
        if target == 0:
            break
        out.append(NAMES[target])
    return out


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    pinned = manifest["core"]["revision"]
    rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if rev != pinned:
        sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, pinned))

    # The domain, by direct enumeration; this is the reference and shares no code with the encoder.
    tuples = [list(t) for k in range(5) for t in itertools.product("AB", repeat=k)]
    assert len(tuples) == manifest["domain"]["tuples_total"]

    checks = []

    def check(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    with tempfile.TemporaryDirectory() as tmp:
        exe = build_driver(tmp)

        # 1. Independent runs: one fresh core per tuple.
        runs = run_driver(exe, [("t%02d" % i, tuple_instructions(t)) for i, t in enumerate(tuples)])
        failures, vectors, totals = [], set(), dict(executed=0, allocations=0, relation_writes=0, searches=0)
        divergences = 0
        for t, r in zip(tuples, runs):
            s = r["c"]
            tuple_labels = s["relations"][2] if len(s["relations"]) > 2 else None
            # The reference's final relation table, from the identity assignment A=1, B=2, T=3 and the rule.
            want = [[0, 0, 0, 0], [0, 0, 0, 0], [{"A": 1, "B": 2}[x] for x in t] + [0] * (4 - len(t))]
            if not r["backends_equal"]:
                divergences += 1
            if (STATUS[s["status"]] != "HALTED" or s["relations"] != want or tuple_labels is None
                    or decode(tuple_labels) != t):
                failures.append({"tuple": t, "state": s})
            vectors.add(tuple(tuple_labels or ()))
            for k in totals:
                totals[k] += s[k]
        ind = manifest["expected"]["independent_runs"]
        check("independent: runs that halt without error and equal the reference", len(tuples), len(tuples) - len(failures))
        check("independent: round-trip failures", ind["round_trip_failures"], len(failures))
        check("independent: distinct encodings", ind["distinct_encodings"], len(vectors))
        check("independent: backend divergences (C against assembly)", ind["backend_divergences"], divergences)
        for k in ("executed", "allocations", "relation_writes", "searches"):
            check("independent: %s in total" % k, ind[k + "_total"], totals[k])

        # 2. Residency: A, B and all 31 tuples in one run.
        res = run_driver(exe, [("residency", residency_instructions(tuples))])[0]
        s = res["c"]
        rows = s["relations"]
        complete = 0
        for i, t in enumerate(tuples):
            idx = 2 + i
            if idx < len(rows) and rows[idx] == [{"A": 1, "B": 2}[x] for x in t] + [0] * (4 - len(t)):
                complete += 1
        first_missing = tuples[complete] if complete < len(tuples) else None
        er = manifest["expected"]["residency"]
        check("residency: status", er["status"], STATUS[s["status"]])
        check("residency: error", er["error"], ERROR[s["error"]])
        check("residency: entity count at failure", er["entity_count_at_failure"], s["entity_count"])
        check("residency: tuples completely written", er["tuples_completely_written"], complete)
        check("residency: first tuple not allocated", er["first_tuple_not_allocated"], first_missing)
        check("residency: backends equal", True, res["backends_equal"])

        # 3. Over-arity: a write to label 4 is refused by the core's own loader.
        over = run_driver(exe, [("arity5", [(NEW, 1), (NEW, 2), (NEW, 3), (SET, 3, 4, 1), (HALT,)])])[0]
        eo = manifest["expected"]["over_arity"]
        check("over-arity: loader refuses", eo["loader_refuses"], not over["loaded"])
        check("over-arity: field", eo["field"], over.get("field"))
        check("over-arity: reason", eo["reason"], over.get("reason"))
        check("over-arity: run started", eo["run_started"], over["loaded"])

    # 4. The null probe: counted on the encoding's label vectors; no run of the core.
    probe = []
    for k in range(5):
        probe += list(itertools.product(["A", "B", "null"], repeat=k))
    code = {"null": 0, "A": 1, "B": 2}
    by_vector = {}
    for t in probe:
        vec = tuple([code[x] for x in t] + [0] * (4 - len(t)))
        by_vector.setdefault(vec, []).append(list(t))
    shared = [ts for ts in by_vector.values() if len(ts) > 1]
    smallest = min((sorted(ts, key=lambda x: (len(x), x))[:2] for ts in shared), key=lambda p: (len(p[1]), p[1], len(p[0])))
    en = manifest["expected"]["null_probe"]
    check("null probe: tuples", en["tuples"], len(probe))
    check("null probe: distinct label vectors", en["distinct_label_vectors"], len(by_vector))
    check("null probe: tuples sharing a vector with another", en["tuples_sharing_a_vector_with_another"],
          sum(len(ts) for ts in shared))
    check("null probe: vectors shared by more than one tuple", en["vectors_shared_by_more_than_one_tuple"], len(shared))
    check("null probe: smallest collision", en["smallest_collision"], smallest)

    result = {
        "case": manifest["case"], "question": manifest["question"], "core_revision": rev,
        "checks": checks, "all_as_predicted": all(c["ok"] for c in checks),
        "host_operations": {
            "programs_built": len(tuples) + 3, "driver_invocations": 3, "final_states_read": len(tuples) + 2,
            "tuples_decoded": len(tuples),
            "between_first_and_last_instruction": "none: the driver runs the core to a stop",
        },
        "independent_run_totals": totals,
        "smallest_counterexample": failures[0] if failures else None,
    }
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
