#!/usr/bin/env python3
"""Q-0012: two encodings of tuples with an explicit null on the pinned core.

    python3 analysis/q0012/run.py            writes analysis/results/q0012.json and prints the checks

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision. It uses the driver and the helpers
of analysis/q0002, unchanged, and reads every expected value from analysis/q0012/manifest.json, which was
committed before this script was run. No seed. Host operations: building the program bytes, starting the driver,
reading the final state, decoding it; the lookups of the tree are done by the core and the host reads one register.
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
OUT = os.path.join(ROOT, "analysis", "results", "q0012.json")


def _load_q0002():
    spec = importlib.util.spec_from_file_location("q0002_run", os.path.join(ROOT, "analysis", "q0002", "run.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


Q = _load_q0002()
NEW, GET, SET, HALT = Q.NEW, Q.GET, Q.SET, Q.HALT
STATUS, ERROR = Q.STATUS, Q.ERROR

SYMBOLS = "ABN"
MARK = {"A": 1, "B": 2, "N": 3}       # marker encoding: identity or marker entity written to a label
NAME = {1: "A", 2: "B", 3: "N"}
LABEL = {"A": 0, "B": 1, "N": 2}      # tree encoding: the label of the child for appending a symbol


def tuples(alphabet, longest):
    return [list(t) for k in range(longest + 1) for t in itertools.product(alphabet, repeat=k)]


def preorder(alphabet, longest):
    out = []

    def rec(t):
        out.append(t)
        if len(t) < longest:
            for a in alphabet:
                rec(t + [a])
    rec([])
    return out


# ---- the marker encoding -------------------------------------------------------------------------------

def marker_instructions(tup):
    ins = [(NEW, 1), (NEW, 2), (NEW, 3), (NEW, 4)]
    ins += [(SET, 4, i, {"A": 1, "B": 2, "N": 3}[x]) for i, x in enumerate(tup)]
    return ins + [(HALT,)]


def marker_residency_instructions(tups):
    ins = [(NEW, 1), (NEW, 2), (NEW, 3)]
    for tup in tups:
        ins.append((NEW, 4))
        ins += [(SET, 4, i, {"A": 1, "B": 2, "N": 3}[x]) for i, x in enumerate(tup)]
    return ins + [(HALT,)]


def marker_labels(tup):
    return [MARK[x] for x in tup] + [0] * (4 - len(tup))


def marker_decode(labels):
    out = []
    for target in labels:
        if target == 0:
            break
        out.append(NAME[target])
    return out


# ---- the tree encoding ---------------------------------------------------------------------------------

def tree_build(order):
    """order is a prefix-closed set of tuples in preorder, root first. The register of depth d is r(d+1)."""
    ins = [(NEW, 1)]
    for t in order[1:]:
        d = len(t)
        ins += [(NEW, d + 1), (SET, d, LABEL[t[-1]], d + 1)]
    return ins


def tree_expected_table(order):
    node = {tuple(t): i + 1 for i, t in enumerate(order)}
    rows = []
    for t in order:
        row = [0, 0, 0, 0]
        for a in SYMBOLS:
            child = tuple(t) + (a,)
            if child in node:
                row[LABEL[a]] = node[child]
        rows.append(row)
    return node, rows


def tree_decode(rows):
    """Every tuple reachable from entity 1 by following labels; the host's reading of the final state."""
    found, stack = [], [(1, [])]
    while stack:
        e, path = stack.pop()
        found.append(path)
        for a, label in LABEL.items():
            child = rows[e - 1][label]
            if child:
                stack.append((child, path + [a]))
    return found


def tree_lookup(order, tup):
    ins = tree_build(order)
    for d, x in enumerate(tup):
        ins.append((GET, d + 2, d + 1, LABEL[x]))
    return ins + [(HALT,)]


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

    t121, t31, p13, p31, p121 = tuples("ABN", 4), tuples("AB", 4), preorder("ABN", 2), preorder("AB", 4), preorder("ABN", 4)

    with tempfile.TemporaryDirectory() as tmp:
        exe = Q.build_driver(tmp)

        # 1. Marker encoding, one run per tuple.
        e = exp["marker_independent_121"]
        runs = Q.run_driver(exe, [("m%03d" % i, marker_instructions(t)) for i, t in enumerate(t121)])
        bad, vectors, tot, div = 0, set(), dict(executed=0, allocations=0, relation_writes=0, searches=0), 0
        for t, r in zip(t121, runs):
            s = r["c"]
            want = [[0] * 4, [0] * 4, [0] * 4, marker_labels(t)]
            if STATUS[s["status"]] != "HALTED" or s["relations"] != want or marker_decode(s["relations"][3]) != t:
                bad += 1
            div += 0 if r["backends_equal"] else 1
            vectors.add(tuple(s["relations"][3]))
            for k in tot:
                tot[k] += s[k]
        check("marker: round-trip failures", e["round_trip_failures"], bad)
        check("marker: distinct encodings", e["distinct_encodings"], len(vectors))
        check("marker: backend divergences", e["backend_divergences"], div)
        for k in tot:
            check("marker: %s in total" % k, e[k + "_total"], tot[k])

        # 2. Marker encoding, all 31 tuples without null held at once.
        e = exp["marker_residency_31"]
        s = Q.run_driver(exe, [("mres", marker_residency_instructions(t31))])[0]
        rows, c = s["c"]["relations"], 0
        for i, t in enumerate(t31):
            if 3 + i < len(rows) and rows[3 + i] == marker_labels(t):
                c += 1
        check("marker residency: status", e["status"], STATUS[s["c"]["status"]])
        check("marker residency: error", e["error"], ERROR[s["c"]["error"]])
        check("marker residency: entity count at failure", e["entity_count_at_failure"], s["c"]["entity_count"])
        check("marker residency: tuples completely written", e["tuples_completely_written"], c)
        check("marker residency: first tuple not allocated", e["first_tuple_not_allocated"], t31[c] if c < len(t31) else None)

        # 3 and 4. The tree: all 31, and the 13 with null, each built, decoded and looked up on the core.
        for key, order in (("trie_31", p31), ("trie_13_with_null", p13)):
            e = exp[key]
            node, table = tree_expected_table(order)
            s = Q.run_driver(exe, [(key, tree_build(order) + [(HALT,)])])[0]
            c = s["c"]
            check("%s: status" % key, e["status"], STATUS[c["status"]])
            check("%s: error" % key, e["error"], ERROR[c["error"]])
            check("%s: final relation table equals the reference" % key, True, c["relations"] == table)
            for k in ("entity_count", "executed", "allocations", "relation_writes", "searches"):
                check("%s: %s" % (key, k), e[k], c[k])
            decoded = tree_decode(c["relations"])
            check("%s: distinct nodes" % key, e["distinct_nodes"], len({tuple(t) for t in decoded}))
            check("%s: decoded set equals the domain" % key, e["decoded_set_equals_domain"],
                  sorted(map(tuple, decoded)) == sorted(map(tuple, order)))
            if "backend_divergences" in e:
                check("%s: backend divergences" % key, e["backend_divergences"], 0 if s["backends_equal"] else 1)
            looks = Q.run_driver(exe, [("l%03d" % i, tree_lookup(order, t)) for i, t in enumerate(order)])
            wrong = sum(1 for t, r in zip(order, looks) if r["c"]["regs"][len(t) + 1] != node[tuple(t)] or not r["backends_equal"])
            lk = e["lookups"]
            check("%s: lookups run on the core" % key, lk["runs"], len(looks))
            check("%s: lookups that find the wrong node" % key, lk["wrong"], wrong)
            if "executed_total" in lk:
                check("%s: lookup instructions in total" % key, lk["executed_total"], sum(r["c"]["executed"] for r in looks))
                check("%s: lookup searches in total" % key, lk["searches_total"], sum(r["c"]["searches"] for r in looks))

        # 5. The tree for all 121: it does not fit.
        e = exp["trie_121_with_null"]
        s = Q.run_driver(exe, [("t121", tree_build(p121) + [(HALT,)])])[0]["c"]
        check("trie 121: status", e["status"], STATUS[s["status"]])
        check("trie 121: error", e["error"], ERROR[s["error"]])
        check("trie 121: entity count at failure", e["entity_count_at_failure"], s["entity_count"])
        check("trie 121: tuples completely written", e["tuples_completely_written"], s["entity_count"])
        check("trie 121: first tuple not allocated", e["first_tuple_not_allocated"], p121[s["entity_count"]])

    # 6. The count encoding is counted, not run.
    e = exp["count_encoding"]
    check("count encoding: tuples of arity 0 to 3 over A, B, N", e["tuples_arity_0_to_3_over_A_B_N"], len(tuples("ABN", 3)))
    check("count encoding: arity 4 expressible", e["arity_4_expressible"], False)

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
