"""Q-0024: the prediction, frozen before run.py exists. Writes analysis/q0024/manifest.json. Shares no code with run.py.

Three cases already done on the core, each done again by a method that exists, with what each makes explicit measured:
  A  the states of knowledge of CTX-C (Q-0005): five situations, four methods; measure = pairs of situations whose native outputs are equal;
  B  the 21 quantity cases of Q-0006: one naive method of units; measure = cases whose outcome differs from the manifest of Q-0006;
  C  the reductions of a six-state automaton (Q-0015): standard partition checking with a shortest distinguishing word.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

A_SITUATIONS = {
    "unknown": "field q of a body of which nothing is known (CTX-C, no observation): reference UNKNOWN:-1,0,1",
    "exact_zero": "field q after the observation q = 0: reference EXACT:0",
    "contradiction": "field q after v = 2, E = 4, m = 1 (E = m v^2 / 2 makes the first two give m = 2): reference CONTRADICTION",
    "inapplicable": "field p (pressure), not defined for one particle: reference INAPPLICABLE",
    "absent": "field r, which no statement mentions: reference ABSENT",
}

A_METHODS = {
    "SQL-record": "sqlite3; one row body(m, v, q, E, p), all NULL; an observation is UPDATE body SET col = value; no law applied; the answer is SELECT col FROM body; field r has no column",
    "PY-dict": "a dict {'m': None, 'v': None, 'q': None, 'E': None, 'p': None}; an observation assigns the key; no law applied; the answer is d[field]; field r has no key",
    "SQL-worlds": "sqlite3; a table worlds(m, v, q, E, p) of the 18 worlds with E = m v^2 / 2 computed by the host and p NULL; an observation is a WHERE condition; the answer is SELECT DISTINCT col; field r has no column",
    "PY-worlds": "a list of the 18 worlds as dicts with E computed by the host and p None; an observation is a filter; the answer is the set of values of the field; field r has no key",
}

A_PREDICTED_OUTPUTS = {
    "SQL-record": {"unknown": "[None]", "exact_zero": "[0]", "contradiction": "[None]", "inapplicable": "[None]", "absent": "ERR:OperationalError"},
    "PY-dict": {"unknown": "None", "exact_zero": "0", "contradiction": "None", "inapplicable": "None", "absent": "ERR:KeyError"},
    "SQL-worlds": {"unknown": "[-1,0,1]", "exact_zero": "[0]", "contradiction": "[]", "inapplicable": "[None]", "absent": "ERR:OperationalError"},
    "PY-worlds": {"unknown": "[-1,0,1]", "exact_zero": "[0]", "contradiction": "[]", "inapplicable": "[None]", "absent": "ERR:KeyError"},
}
A_PREDICTED_COLLAPSED_PAIRS = {"SQL-record": 3, "PY-dict": 3, "SQL-worlds": 0, "PY-worlds": 0}
A_PREDICTED_COLLAPSED_WHICH = ["contradiction~inapplicable", "contradiction~unknown", "inapplicable~unknown"]
A_CONVENTIONS = {
    "SQL-record": "to separate the contradiction: apply the law and compare (1); to separate the inapplicable from the unknown: a sentinel or a flag (1); total 2",
    "PY-dict": "the same two: apply the law and compare (1); a sentinel for the inapplicable (1); total 2",
    "SQL-worlds": "three, all made by the case author: the law as a computed column E, a column p that is always NULL for the inapplicable, no column for the absent",
    "PY-worlds": "three, all made by the case author: the law as a computed key E, a key p that is always None for the inapplicable, no key for the absent",
}

B_METHOD = ("a minimal units layer that a developer writes, not a named library: a quantity is (value as Fraction, dimension, unit); one yard is three feet; "
            "the dimension of an absolute temperature and of a temperature difference is the same (TEMP); a sum or an equality of different dimensions is refused as DIM; "
            "a sum is compared as a quantity in the base unit; a division is any division, the dimension being the quotient; division by zero is refused as ZERO; "
            "frames are not tracked. A match is the same refusal code or the same quantity in the base unit. A units library such as pint is not run: it is not in the standard library.")
B_PREDICTED_MISMATCHES = ["add absolute + absolute", "add other frames", "add frame missing in one", "add frame missing in both",
                          "eq frame missing", "div time / length", "div length / length"]
B_PREDICTED_MATCHES = 14
B_PREDICTED_BY_CODE = {"KIND": [1, 1], "FRAME": [1, 1], "MISSING_FRAME": [3, 3], "DIM": [2, 4], "ZERO": [0, 1]}   # [mismatched, cases]
B_CONVENTIONS = 3   # a frame field with the missing frame refused; the kind of a temperature; a division restricted to length over time

C_METHOD = ("the standard check of a partition of a deterministic automaton: a congruence (the blocks agree on acceptance and send each letter into one block) "
            "and, for a block that is not language-equivalent, the first pair of the block with different languages and the shortest word that separates them (breadth-first search over pairs)")
C_PREDICTED = {
    "identity": {"lossless": True, "pair": None, "word": None},
    "minimal": {"lossless": True, "pair": None, "word": None},
    "start with its successors": {"lossless": False, "pair": [0, 1], "word": "a"},
    "accepting with the sink": {"lossless": False, "pair": [3, 5], "word": ""},
    "one successor to the sink": {"lossless": False, "pair": [1, 5], "word": "a"},
}

RULE = {
    "A": "nothing is gained on A if some baseline collapses no pair of the five situations",
    "B": "nothing is gained on B if the baseline reaches the 21 outcomes with the conventions the case itself needed; the core's 21 of 21 needed the same three rules (frame, kind, division) supplied by the host",
    "C": "nothing is gained on C if the baseline gives the five verdicts and a witness that carries the same information as the core's pair and reason",
    "verdict": "criterion 4, second branch: met for the baselined cases if nothing is gained on each of them; it says nothing of the cases not baselined (the order of observations, the tuples, the two spins, the hydrogen)",
}


def main():
    manifest = {
        "format": "matter-case-manifest/1", "case": "baselines of CTX-C, CTX-D and the automaton control", "question": "Q-0024",
        "frozen": "2026-12-07, before run.py was written",
        "A": {"situations": A_SITUATIONS, "methods": A_METHODS, "predicted_outputs": A_PREDICTED_OUTPUTS,
              "predicted_collapsed_pairs": A_PREDICTED_COLLAPSED_PAIRS, "predicted_collapsed_which": A_PREDICTED_COLLAPSED_WHICH,
              "conventions": A_CONVENTIONS, "core": "0 collapsed pairs by the reference classification of Q-0005 (C-0010, C-0011), read from the saved result; not re-run"},
        "B": {"method": B_METHOD, "cases": "the 21 of analysis/q0006/manifest.json", "predicted_matches": B_PREDICTED_MATCHES,
              "predicted_mismatches": B_PREDICTED_MISMATCHES, "predicted_by_code": B_PREDICTED_BY_CODE, "conventions_to_reach_21": B_CONVENTIONS,
              "core": "21 of 21 (C-0025), read from the saved result; not re-run"},
        "C": {"method": C_METHOD, "automaton": "analysis/q0015/manifest.json", "predicted": C_PREDICTED,
              "core": "5 of 5 verdicts, the pair and the reason, and no shortest word (it was computed by the host, C-0038)"},
        "decision_rule": RULE,
        "not_tested": ["a units library (pint) was not run", "the cases not baselined", "the part 2 question of cost: the core's 32 entities against the baselines' unbounded memory is not a distinction of knowledge"],
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote manifest.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
