"""Q-0023, first branch: the audit of the 60 claims of 0.23.0 against criterion 4. Standard library only; nothing is random.

Fields (a) status, the novelty and the non-empty 'What would end it' are read from the records. The judgements (b) bears on a
part by naming a case the formulation leaves general, (c) could have come out against that part, (d) is only a limit of the
machine or of a routine, and the sort, are written below, each with its reason, fixed after the prediction of I-0024.

    python analysis/q0023/audit.py          rewrites analysis/q0023/audit.tsv and prints the counts
"""

import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audit.tsv")
OK_STATUS = {"checked", "computed", "reproduced", "derived"}

# id: (part, b, c, d, sort, reason)   part: 1 knowledge, 2 core with work counted, 3 reduction with loss, 0 none
J = {
 1: (0, 0, 0, 0, "assumption", "the core is an input"),
 2: (0, 0, 0, 0, "assumption", "the scoring rule is an input"),
 3: (2, 0, 1, 0, "control", "the tuples round-trip: a precondition of every later case, not a test of a part"),
 4: (2, 1, 1, 1, "limit", "33 entities against 32: capacity of the machine"),
 5: (2, 1, 1, 1, "limit", "the loader refuses label 4: a limit of the machine"),
 6: (1, 1, 1, 0, "sharpening", "the direct encoding collapses null and a shorter tuple (121 tuples, 81 vectors): shows what keeping states apart needs"),
 7: (1, 1, 1, 0, "sharpening", "a marker keeps null apart from missing in all 121 tuples: the part 1 distinction made on the core"),
 8: (2, 1, 1, 0, "control", "the tree holds the 31 tuples: feasibility of an encoding, no part tested"),
 9: (2, 1, 1, 1, "limit", "121 tuples do not fit: capacity"),
 10: (1, 1, 1, 0, "sharpening", "observations as cuts, all 16 subsets against enumeration: knowledge narrowed exactly"),
 11: (1, 1, 1, 0, "sharpening", "unknown is not zero, an empty set of worlds is a contradiction: two of the four states on the core"),
 12: (2, 1, 1, 1, "limit", "18 entities and 86 instructions: a cost, with no host work counted"),
 13: (2, 0, 1, 0, "control", "exact arithmetic by loops on chains: a routine"),
 14: (2, 0, 1, 0, "control", "integers and rationals unreduced: a routine"),
 15: (2, 1, 1, 1, "limit", "classroom-sized numbers: capacity"),
 16: (1, 1, 1, 0, "sharpening", "the order of observations does not matter in 66 swaps: a property of knowledge, not of a routine"),
 17: (1, 1, 1, 0, "sharpening", "a step and an observation kept apart in one description"),
 18: (1, 1, 1, 0, "sharpening", "an encoding that mixes them fails in all 33 sequences: the separation is needed, not a choice"),
 19: (0, 0, 0, 0, "literature", "a record of what established formalisms keep apart"),
 20: (0, 0, 0, 0, "literature", "a record of conditions, provenance, types, reduction"),
 21: (0, 0, 0, 0, "literature", "a record of what was not found"),
 22: (0, 0, 0, 0, "literature", "exact reduction in established methods"),
 23: (0, 0, 0, 0, "literature", "stated loss in established methods"),
 24: (0, 0, 0, 0, "literature", "a record of what was not found"),
 25: (1, 1, 1, 0, "sharpening", "21 quantity cases: dimension, kind, frame and missing frame refused"),
 26: (1, 0, 1, 0, "control", "the whole factor 3 ft per yd is supplied by the host"),
 27: (1, 0, 1, 0, "control", "the checks of Q-0006 can fail: validates C-0025"),
 28: (3, 1, 1, 0, "sharpening", "equal one-spin states, different energies: the reduction refuses one value and states the loss"),
 29: (3, 1, 1, 0, "sharpening", "no bound claimed, no loss reported when the one-spin states differ: no false loss"),
 30: (3, 0, 1, 0, "control", "the checks of Q-0008 can fail: validates C-0028 and C-0029"),
 31: (2, 1, 1, 1, "limit", "entities of a product: capacity of a routine"),
 32: (2, 1, 1, 1, "limit", "33 entities needed: capacity"),
 33: (3, 0, 0, 0, "control", "the known two-spin energies and the bound: the proof behind C-0028"),
 34: (0, 0, 0, 0, "literature", "approximate bisimulation"),
 35: (0, 0, 0, 0, "literature", "abstract interpretation"),
 36: (0, 0, 0, 0, "literature", "a record of what was not found, second pass"),
 37: (3, 1, 1, 0, "sharpening", "a partition is reported lossless exactly when it keeps the language"),
 38: (3, 1, 1, 0, "sharpening", "a merge of different behaviour states its loss as a witness"),
 39: (3, 0, 1, 0, "control", "the checks of Q-0015 can fail: validates C-0037 and C-0038"),
 40: (0, 0, 0, 0, "literature", "Mori-Zwanzig"),
 41: (0, 0, 0, 0, "literature", "renormalisation and the information bottleneck"),
 42: (0, 0, 0, 0, "literature", "a record of what was not found, third pass"),
 43: (3, 0, 0, 0, "control", "the proof behind C-0037: known mathematics"),
 44: (3, 0, 1, 0, "control", "lines and counts of hydrogen: the law and the unit are the host's, written from memory"),
 45: (2, 1, 1, 1, "limit", "table and level 4 do not fit in 32 entities"),
 46: (3, 1, 1, 0, "sharpening", "the description of hydrogen carries a law, a unit, a count and five omissions stated in the manifest"),
 47: (2, 1, 1, 1, "limit", "bit chains hold the levels in 14 entities: a routine"),
 48: (2, 1, 1, 1, "limit", "levels 5 and 6 in bit chains: capacity"),
 49: (0, 0, 0, 0, "refuted", "refuted"),
 50: (2, 1, 0, 1, "limit", "no deallocation: a count limit for unary chains"),
 51: (2, 1, 0, 1, "limit", "no deallocation: a count limit for bit chains"),
 52: (2, 1, 1, 1, "limit", "the in-place sum: a routine"),
 53: (0, 0, 0, 0, "withdrawn", "withdrawn"),
 54: (2, 1, 1, 1, "limit", "the looped count: a routine"),
 55: (2, 0, 1, 1, "repair", "the 2,000-instruction refusal was the driver's buffer"),
 56: (2, 1, 1, 1, "limit", "level 63 in 32 entities: a routine"),
 57: (2, 1, 1, 1, "limit", "the loop ending on the answer, level 45: a routine"),
 58: (2, 1, 1, 1, "limit", "a product on bit chains: a routine"),
 59: (3, 0, 1, 0, "control", "K1 and K2a check, with the formulas from memory: the host's arithmetic"),
 60: (2, 1, 1, 1, "limit", "K2b holds only for 1s: capacity"),
}


def field(text, name):
    m = re.search(r"^%s:[ \t]*(.*)$" % name, text, re.M)
    return m.group(1).strip() if m else ""


def section(text, name):
    m = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(name), text, re.M | re.S)
    return m.group(1).strip() if m else ""


def audit(root=ROOT):
    rows = []
    for n in range(1, 61):
        cid = "C-%04d" % n
        text = open(os.path.join(root, "claims", cid + ".md"), encoding="utf-8").read()
        status, novelty = field(text, "status"), field(text, "novelty")
        ends = bool(section(text, "What would end it"))
        part, b, c, d, sort, reason = J[n]
        a = status in OK_STATUS
        qualifies = a and b == 1 and c == 1 and d == 0 and ends and sort == "sharpening"
        rows.append((cid, status, novelty, part, int(a), b, c, d, int(ends), sort, int(qualifies), reason))
    return rows


def main():
    rows = audit()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("claim\tstatus\tnovelty\tpart\ta\tb\tc\td\tends\tsort\tqualifies\treason\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    q = [r for r in rows if r[10]]
    print("claims: %d" % len(rows))
    print("qualify as tested sharpenings: %d" % len(q), [r[0] for r in q])
    print("by part: %s" % dict(sorted(Counter(r[3] for r in q).items())))
    print("novelty of those that qualify: %s" % dict(Counter(r[2] for r in q)))
    print("sorts: %s" % dict(sorted(Counter(r[9] for r in rows).items())))
    print("hydrogen claims (C-0044 to C-0060) that qualify: %s" % [r[0] for r in q if int(r[0][2:]) >= 44])
    return 0


if __name__ == "__main__":
    sys.exit(main())
