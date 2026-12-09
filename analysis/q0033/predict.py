"""Q-0033: the prediction, frozen before run.py exists. Writes analysis/q0033/manifest.json. Shares no code with run.py.

A twin journey through inertial frames, c = 1, exact values (velocities 3/5, -3/5; the frame S3 only in a chain of compositions). A value is stated in a frame
(a convention) or transformed into one; what is derived from a value inherits its frames; a transformation restates a value in another frame (it rests on
the target frame and on the unit convention U, and, for lineage, on its source). Two graphs: the INHERITANCE graph (which frames a value is stated in or
derived under) and the LINEAGE graph (what a value rests on at all, the sources of a transformation included).

Six questions, 121 items in all. The reference is computed here by a fixpoint iteration (the graph may hold a cycle) and by the exact laws with Fraction.
"""

import json
import os
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))

CONVENTIONS = {
    "FS": "the frame S of the Earth", "FS1": "the frame S1 of the outbound ship (v = 3/5)", "FS2": "the frame S2 of the return (v = -3/5)",
    "FS3": "the frame S3 of the second ship (v = 5/13)", "U": "the unit convention (c = 1)",
}


def boost(t, x, v):
    g = {F(3, 5): F(5, 4), F(-3, 5): F(5, 4)}[v]        # the Lorentz factor 1 / sqrt(1 - v^2), exact for these two velocities
    return (g * (t - v * x), g * (x - v * t))


# events in S (t, x): the departure, the turn, the return, a pair simultaneous in S
EVENTS = {"E0": (F(0), F(0)), "T": (F(10), F(6)), "E1": (F(20), F(0)), "A": (F(2), F(0)), "B": (F(2), F(5))}
STATED_S = ["E0", "T", "E1", "A", "B"]
TO_S1 = ["E0", "T", "A", "B"]
TO_S2 = ["T", "E1"]


def coords():
    out = {}
    for e in STATED_S:
        out["%s@S" % e] = EVENTS[e]
    for e in TO_S1:
        out["%s@S1" % e] = boost(*EVENTS[e], F(3, 5))
    for e in TO_S2:
        out["%s@S2" % e] = boost(*EVENTS[e], F(-3, 5))
    return out


def interval2(a, b):
    return (b[0] - a[0]) ** 2 - (b[1] - a[1]) ** 2


def isqrt_exact(n):
    r = int(n)
    while r * r > n:
        r -= 1
    assert r * r == n, n
    return r


# the two graphs: node -> its dependencies (conventions and values)
def graphs():
    inh, lin = {}, {}
    for e in STATED_S:
        inh["%s@S" % e] = ["FS"]
        lin["%s@S" % e] = ["FS"]
    for e in TO_S1:
        inh["%s@S1" % e] = ["FS1", "U"]
        lin["%s@S1" % e] = ["%s@S" % e, "FS1", "U"]
    for e in TO_S2:
        inh["%s@S2" % e] = ["FS2", "U"]
        lin["%s@S2" % e] = ["%s@S" % e, "FS2", "U"]
    derived = {"sOutS": ["E0@S", "T@S"], "sOutS1": ["E0@S1", "T@S1"], "sBackS": ["T@S", "E1@S"], "sBackS2": ["T@S2", "E1@S2"],
               "tauOut": ["sOutS1"], "tauBack": ["sBackS2"], "tauTotal": ["tauOut", "tauBack"], "tauEarth": ["E0@S", "E1@S"],
               # a chain of compositions of velocity, deeper than three, and a pair that rest on each other
               "u1": ["FS1", "U"], "u2": ["u1", "FS3"], "u3": ["u2", "U"], "u4": ["u3", "FS2"], "u5": ["u4"],
               "w1": ["w2", "FS"], "w2": ["w1", "FS1"]}
    inh.update(derived)
    lin.update(derived)
    return inh, lin


def reference(graph):
    """For each value, the conventions it rests on, by fixpoint iteration (a cycle is allowed)."""
    reached = {v: set() for v in graph}
    changed = True
    while changed:
        changed = False
        for v, deps in graph.items():
            new = set(reached[v])
            for d in deps:
                new |= {d} if d in CONVENTIONS else reached[d]
            if new != reached[v]:
                reached[v], changed = new, True
    return reached


def within(graph, v, k):
    """The conventions at the end of a path of at most k edges from v (a model of a reader that reads k levels)."""
    frontier, found = [v], set()
    for _ in range(k):
        frontier = [d for n in frontier if n in graph for d in graph[n]]
        found |= {d for d in frontier if d in CONVENTIONS}
    return found


def main():
    inh, lin = graphs()
    r_inh, r_lin = reference(inh), reference(lin)
    c = coords()
    s2 = {"sOutS": interval2(c["E0@S"], c["T@S"]), "sOutS1": interval2(c["E0@S1"], c["T@S1"]),
          "sBackS": interval2(c["T@S"], c["E1@S"]), "sBackS2": interval2(c["T@S2"], c["E1@S2"])}
    tau = {"out": isqrt_exact(s2["sOutS"]), "back": isqrt_exact(s2["sBackS"]), "earth": int(c["E1@S"][0] - c["E0@S"][0])}
    tau["total"] = tau["out"] + tau["back"]

    # Q1: for each of the 55 pairs of events, may the coordinates be compared? only if the sets of frames they rest on are equal
    events = [n for n in inh if "@" in n]
    q1 = {"%s|%s" % p: ("allowed" if r_inh[p[0]] == r_inh[p[1]] else "refused") for p in combinations(events, 2)}
    # Q2: the interval of a leg from two frames is equal (an invariant, checked by the host's exact law); a pair of events is not
    q2 = {"sOutS|sOutS1": s2["sOutS"] == s2["sOutS1"], "sBackS|sBackS2": s2["sBackS"] == s2["sBackS2"], "T@S|T@S1": c["T@S"] == c["T@S1"]}
    verified = {v for v in ("sOutS", "sOutS1", "sBackS", "sBackS2")}
    invariant = set(verified)
    changed = True
    while changed:                                     # derived only from invariants is invariant
        changed = False
        for v, deps in inh.items():
            if v in ("tauOut", "tauBack", "tauTotal") and v not in invariant and all(d in invariant for d in deps):
                invariant.add(v)
                changed = True
    # Q3: may two quantities be added or compared? when they rest on the same frames, or both are invariant
    operands = ["sOutS", "sOutS1", "sBackS", "sBackS2", "tauOut", "tauBack", "tauEarth", "T@S1"]
    q3 = {"%s|%s" % p: ("allowed" if (r_inh[p[0]] == r_inh[p[1]] or (p[0] in invariant and p[1] in invariant)) else "refused")
          for p in combinations(operands, 2)}
    # Q4: the verdict on a pair in each frame where both events are stated; the answer is depends / same / one-frame
    def stated_in(e):
        return [f for f in ("S", "S1", "S2") if "%s@%s" % (e, f) in c]

    def verdict(a, b, f, kind):
        ta, tb = c["%s@%s" % (a, f)][0], c["%s@%s" % (b, f)][0]
        return ("yes" if ta == tb else "no") if kind == "simultaneous" else ("before" if ta < tb else "after" if ta > tb else "same-time")
    q4 = {}
    for a, b, kind in (("A", "B", "simultaneous"), ("E0", "T", "order"), ("T", "E1", "order"), ("E0", "E1", "order")):
        frames = [f for f in stated_in(a) if f in stated_in(b)]
        vs = [verdict(a, b, f, kind) for f in frames]
        q4["%s|%s|%s" % (a, b, kind)] = {"frames": frames, "verdicts": vs, "answer": "one-frame" if len(frames) == 1 else ("same" if len(set(vs)) == 1 else "depends")}
    # Q5: the conventions each value rests on (lineage), and Q6: the values to recompute when a convention is switched
    q5 = {v: sorted(s) for v, s in r_lin.items()}
    q6 = {k: sorted(v for v, s in r_lin.items() if k in s) for k in CONVENTIONS}

    items = {"Q1": q1, "Q2": q2, "Q3": q3, "Q4": q4, "Q5": q5, "Q6": q6}

    # what each method is expected to get right, by a model of its semantics (not by running it)
    def model_right(reach_fn_inh, reach_fn_lin):
        ri, rl = {v: reach_fn_inh(v) for v in inh}, {v: reach_fn_lin(v) for v in lin}
        ok = {"Q1": sum(("allowed" if ri[a] == ri[b] else "refused") == q1["%s|%s" % (a, b)] for a, b in (k.split("|") for k in q1)),
              "Q2": len(q2), "Q4": len(q4),
              "Q3": sum(("allowed" if (ri[a] == ri[b] or (a in invariant and b in invariant)) else "refused") == q3["%s|%s" % (a, b)] for a, b in (k.split("|") for k in q3)),
              "Q5": sum(sorted(rl[v]) == q5[v] for v in lin),
              "Q6": sum(sorted(v for v in lin if k in rl[v]) == q6[k] for k in CONVENTIONS)}
        return ok
    expected = {
        "SQL-recursive": model_right(lambda v: r_inh[v], lambda v: r_lin[v]),
        "script": model_right(lambda v: r_inh[v], lambda v: r_lin[v]),
        "core-dfs": model_right(lambda v: r_inh[v], lambda v: r_lin[v]),
        "core-depth3": model_right(lambda v: within(inh, v, 3), lambda v: within(lin, v, 3)),
        "direct-only": model_right(lambda v: within(inh, v, 1), lambda v: within(lin, v, 1)),
    }
    totals = {q: len(items[q]) for q in items}
    manifest = {
        "question": "Q-0033", "conventions": CONVENTIONS, "inheritance_graph": inh, "lineage_graph": lin,
        "coordinates": {k: [str(x) for x in v] for k, v in c.items()}, "intervals_squared": {k: str(v) for k, v in s2.items()}, "proper_time": tau,
        "invariant": sorted(invariant), "items": items, "totals": totals, "item_count": sum(totals.values()),
        "expected_right": expected,
        "conventions_needed": {
            "SQL-recursive": ["layout of the node and edge tables", "the kind of a node (convention or value)", "a column for the invariant mark"],
            "script": ["layout of the dict of dependencies", "the kind of a node (a set of the conventions)", "a set for the invariant mark"],
            "core": ["the layout of the node (labels 0 to 2 are dependencies)", "the kind of a node (a convention is an entity compared by identity)", "an invariant mark as a relation",
                     "atoms for the verdicts yes, no, before", "label 3 as the parent and visited mark of the loop"],
        },
        "rule": "By the rule of I-0027, nothing is gained on a question if a baseline answers every item of it right with no more conventions than the core needed. A gain on a question needs a baseline that answers fewer items right, or that needs a convention the core does not.",
        "predicted": {
            "all_baselines_right": True, "core_dfs_right": True, "core_dfs_handles_the_cycle": True,
            "core_depth3_fails_where": "an item whose shortest path to a convention is more than three edges: the chain u1 to u5 and the values that rest on it (the model gives 21 of 26 on Q5 and 0 of 5 on Q6, all else right)",
            "verdict_on_each_question": {q: "nothing gained" for q in items},
            "conventions": {"SQL-recursive": 3, "script": 3, "core": 5},
            "opcodes_beyond_the_six": 0,
            "entities_per_query_program_at_most": 32,
            "instructions_per_query_program": [40, 900],
            "host_work_of_the_core_at_least_ten_times_each_baseline": True,
        },
        "would_show_the_prediction_wrong": "a baseline that misses an item the core gets; the core's loop failing on the cycle or on the chain; an operation beyond the six; a query program above 32 entities; a convention in the baselines that the core does not need",
    }
    path = os.path.join(HERE, "manifest.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote %s: %d items; expected right %s" % (path, manifest["item_count"], {m: sum(v.values()) for m, v in expected.items()}))


if __name__ == "__main__":
    main()
