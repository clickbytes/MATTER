"""The benchmark tasks of the language tournament, and their expected answers, computed here independently of every candidate.

    python playground/lang/tasks.py        writes tasks/<id>.json (description, given, outputs, expected) and tasks/INDEX.md

Every task comes from an open issue (FACTS.md) or is one of three technical tasks (X1 to X3). The data of a task is a set of NODES: a node has a name
and at most four named fields, each pointing to a node, to an ATOM (a node with no fields, compared by identity) or to nothing (null). The answer is
a set of named FLAGS, each true or false. A program must compute the flags from the data by reading it on the core; writing a flag as a constant is a
failure (checked in review). Counting is not asked of the core (D-0007): where an issue asks "how many", the task asks for the flags a host would count.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tasks")


def reach(nodes, start, fields):
    """Nodes reachable from START by one or more steps along FIELDS (cycles allowed)."""
    seen, stack = set(), [nodes[start].get(f) for f in fields]
    while stack:
        n = stack.pop()
        if n is None or n in seen:
            continue
        seen.add(n)
        stack += [nodes.get(n, {}).get(f) for f in fields]
    return seen


D3 = ("d0", "d1", "d2")
TASKS = []


def task(id, issue, title, ask, nodes, atoms, flags):
    used = sum(1 for n in nodes.values() if True) + len(atoms)
    assert used <= 22, (id, used)
    assert all(len(f) <= 4 for f in nodes.values()), id
    for n, f in nodes.items():
        for k, v in f.items():
            assert v is None or v in nodes or v in atoms, (id, n, k, v)
    assert len(flags) <= 12 and any(flags.values()) and not all(flags.values()), id
    TASKS.append({"id": id, "issue": issue, "title": title, "ask": ask, "atoms": atoms,
                  "nodes": {n: {k: v for k, v in f.items() if v is not None} for n, f in nodes.items()}, "expected": flags})


def dep_task(id, issue, title, what, nodes, atoms, target, askers, word):
    r = {a: reach(nodes, a, D3) for a in askers}
    task(id, issue, title,
         "%s Fields d0, d1, d2 of a node are what it rests on. For each node N of %s set the flag `%s_N` when %s is reachable from N by one or more steps "
         "along d0, d1, d2 (directly or through other nodes); leave it unset otherwise." % (what, ", ".join(askers), word, target),
         nodes, atoms, {"%s_%s" % (word, a): target in r[a] for a in askers})


# ---- #45 shared facts go stale
dep_task("T45", 45, "Shared facts go stale: flag the dependents of a changed owner",
         "An owner record F is changed. Statements refer to F or to other statements; s3 is a copy that holds no reference.",
         {"s1": {"d0": "F"}, "s2": {"d0": "s1"}, "s3": {}, "s4": {"d0": "s2", "d1": "G"}, "s5": {"d0": "G"}}, ["F", "G"], "F", ["s1", "s2", "s3", "s4", "s5"], "stale")

# ---- #46 a value depends on a convention
n46 = {"v1": {"d0": "C1", "d1": "C2"}, "v2": {"d0": "v1"}, "v3": {"d0": "v2", "d1": "v4"}, "v4": {}, "v5": {"d0": "C2"}}
r46 = {v: reach(n46, v, D3) for v in n46}
task("T46", 46, "A value depends on a convention, and what is derived from it inherits that",
     "Values rest on conventions C1, C2 or on other values (fields d0, d1, d2). For each value V of v2, v3, v4, v5 and each convention C of C1, C2 set the "
     "flag `V_on_C` when C is reachable from V by one or more steps along d0, d1, d2.",
     n46, ["C1", "C2"], {"%s_on_%s" % (v, c): c in r46[v] for v in ("v2", "v3", "v4", "v5") for c in ("C1", "C2")})

# ---- #47 searched and not found
n47 = {"c1": {}, "c2": {"search": "q2"}, "c3": {"search": "q3"}, "c4": {"search": "q4"},
       "q2": {"scope": "S1"}, "q3": {"scope": "S2", "designed": "YES"}, "q4": {"scope": "S1", "found": "YES"}, "ask": {"scope": "S2"}}


def state47(c):
    q = n47[c].get("search")
    if q is None:
        return "unknown"
    if n47[q].get("found"):
        return "found"
    return "measured_negative" if n47[q].get("designed") else "absent_in_scope"


f47 = {"c1_unknown": state47("c1") == "unknown", "c2_absent_in_scope": state47("c2") == "absent_in_scope", "c3_measured_negative": state47("c3") == "measured_negative",
       "c4_found": state47("c4") == "found", "c2_measured_negative": state47("c2") == "measured_negative", "c3_absent_in_scope": state47("c3") == "absent_in_scope",
       "c4_unknown": state47("c4") == "unknown"}
for c in ("c2", "c3"):
    f47["%s_holds_in_asked_scope" % c] = n47[n47[c]["search"]]["scope"] == n47["ask"]["scope"]
task("T47", 47, "Searched and not found is not unknown, not absent, not a measured negative",
     "A claim may have a field `search` pointing to a search record. A search record has `scope`, and may have `found` and `designed` (set to the atom YES). "
     "The state of a claim: `unknown` when it has no search; `found` when its search has `found`; `measured_negative` when its search has `designed` and no "
     "`found`; `absent_in_scope` when its search has neither. Set each flag `CLAIM_STATE` listed in the outputs when the claim is in that state. The node `ask` "
     "holds the scope a reader asks about: set `CLAIM_holds_in_asked_scope` when the scope of the claim's search is the same node as the scope of `ask`.",
     n47, ["S1", "S2", "YES"], f47)

# ---- #48 circular evidence
n48 = {"a": {"d0": "b"}, "b": {"d0": "c"}, "c": {"d0": "a"}, "e": {"d0": "f"}, "f": {}, "g": {"d0": "e", "d1": "b"}}
pairs48 = [("a", "c"), ("e", "f"), ("f", "e"), ("g", "a"), ("e", "a")]
task("T48", 48, "Circular evidence: a result offered as confirmation of a premise it assumed",
     "Claims assume other claims (fields d0, d1, d2). A pair EVIDENCE>SUPPORTED is offered as 'EVIDENCE confirms SUPPORTED'. For each pair listed in the "
     "outputs as `refuse_EVIDENCE_SUPPORTED`, set the flag when SUPPORTED is reachable from EVIDENCE by one or more steps along d0, d1, d2 (the evidence "
     "already assumed what it is said to confirm).",
     n48, [], {"refuse_%s_%s" % p: p[1] in reach(n48, p[0], D3) for p in pairs48})

# ---- #49 a value about the wrong object
n49 = {"cell": {"in": "tissue"}, "tissue": {"in": "organ"}, "organ": {}, "rock": {},
       "m1": {"on": "cell"}, "m2": {"on": "organ"}, "m3": {"on": "rock"},
       "k1": {"about": "cell", "by": "m1"}, "k2": {"about": "cell", "by": "m2"}, "k3": {"about": "cell", "by": "m3"}, "k4": {"about": "tissue", "by": "m2"}}
f49 = {}
for k in ("k1", "k2", "k3", "k4"):
    about, on = n49[k]["about"], n49[n49[k]["by"]]["on"]
    same, cont = about == on, on in reach(n49, about, ("in",))
    f49["%s_same" % k], f49["%s_containing" % k], f49["%s_mismatch" % k] = same, cont, not same and not cont
task("T49", 49, "A value is right but about the wrong object",
     "An object may be `in` a containing object. A measurement is made `on` an object. A claim is `about` an object and is supported `by` a measurement. "
     "For each claim K of k1..k4 set exactly one flag: `K_same` when the measurement was made on the object the claim is about; `K_containing` when it was "
     "made on an object that contains it (reachable from it by one or more steps along `in`); `K_mismatch` otherwise.",
     n49, [], f49)

# ---- #50 evidence counted twice
n50 = {"A": {"d0": "X"}, "B": {"d0": "A"}, "C": {"d0": "Y"}, "D": {"d0": "Z", "d1": "Y"}, "E": {}, "X": {}, "Y": {}, "Z": {}}
anc = lambda s: reach(n50, s, D3) | {s}
pairs50 = [("A", "B"), ("A", "C"), ("C", "D"), ("B", "D"), ("A", "E"), ("D", "E")]
task("T50", 50, "Evidence counted twice through a shared lineage of sources",
     "Sources are built on other sources (fields d0, d1, d2). Two sources are not independent when one is built on the other or they share an ancestor: "
     "that is, when some node is reachable from both, each source counting as reachable from itself. For each pair listed in the outputs as `shared_P_Q` "
     "set the flag when P and Q are not independent.",
     n50, [], {"shared_%s_%s" % p: bool(anc(p[0]) & anc(p[1])) for p in pairs50})

# ---- #51 two computations disagree
vals1, vals2 = ["m172", "aMS", "L2", "v7", "defA", "u1"], ["m172", "aMS", "L3", "v7", "defB", "u1"]
n51 = {}
for call, vals in (("p", vals1), ("q", vals2)):
    for i, v in enumerate(vals):
        n51["%s%d" % (call, i)] = {"value": v, "next": ("%s%d" % (call, i + 1)) if i < 5 else None}
diff = [vals1[i] != vals2[i] for i in range(6)]
f51 = {"differ_%d" % i: diff[i] for i in range(6)}
f51.update({"first_%d" % i: diff[i] and not any(diff[:i]) for i in range(6)})
task("T51", 51, "Two computations of one quantity disagree: which recorded fields differ",
     "Two recorded calls are lists of six cells each, p0..p5 and q0..q5: a cell has `value` (an atom) and `next` (the following cell). Compare the lists "
     "position by position. Set `differ_I` when the values at position I are different atoms, and `first_I` for the first position that differs only.",
     n51, sorted(set(vals1 + vals2)), f51)

# ---- #52 a stale picture of the lab
n52 = {"id7": {"taken_by": "r1"}, "id8": {}, "r1": {"superseded_by": "r2"}, "r2": {"superseded_by": "r3"}, "r3": {},
       "labD": {"forbids": "EDIT"}, "labA": {}, "plan1": {"id": "id7", "lab": "labD", "action": "EDIT"}, "plan2": {"id": "id8", "lab": "labD", "action": "PATCH"},
       "plan3": {"id": "id8", "lab": "labA", "action": "EDIT"}}
f52 = {}
for p in ("plan1", "plan2", "plan3"):
    f52["%s_id_taken" % p] = n52[n52[p]["id"]].get("taken_by") is not None
    f52["%s_breaks_rule" % p] = n52[n52[p]["lab"]].get("forbids") == n52[p]["action"]
for r in ("r1", "r2", "r3"):
    f52["%s_live" % r] = n52[r].get("superseded_by") is None
task("T52", 52, "Agents plan from a stale picture: taken identifiers, superseded records, a lab's rule",
     "An identifier may be `taken_by` a record. A record may be `superseded_by` a newer one; it is live when it is not. A lab may `forbids` an action (an "
     "atom). A plan names an `id`, a `lab` and an `action`. Set `PLAN_id_taken` when the plan's identifier is taken; `PLAN_breaks_rule` when the plan's "
     "action is the action its lab forbids; `R_live` when record R is not superseded.",
     n52, ["EDIT", "PATCH"], f52)

# ---- #54 an instrument fails
dep_task("T54", 54, "Claims keep their status after the instrument they rest on fails",
         "Two instruments, a fit FIT and a gate GATE. The gate GATE has failed. Claims rest on instruments or on other claims.",
         {"k1": {"d0": "GATE"}, "k2": {"d0": "FIT"}, "k3": {"d0": "k1", "d1": "k2"}, "k4": {"d0": "k2"}, "k5": {"d0": "k3"}, "k6": {}}, ["FIT", "GATE"],
         "GATE", ["k1", "k2", "k3", "k4", "k5", "k6"], "conditional")

# ---- #55 one word, two senses
n55 = {"c1": {"term": "EMPTY", "sense": "LITERAL"}, "c2": {"term": "EMPTY", "sense": "LITERAL", "from": "c1"}, "c3": {"term": "EMPTY", "sense": "BYMETER", "from": "c2"},
       "c4": {"term": "MASS", "sense": "POLE", "from": "c3"}, "c5": {"term": "MASS", "sense": "RUNNING", "from": "c4"}, "c6": {"term": "MASS", "sense": "RUNNING", "from": "c5"}}
f55 = {}
for c in ("c2", "c3", "c4", "c5", "c6"):
    p = n55[c]["from"]
    f55["switch_%s" % c] = n55[c]["term"] == n55[p]["term"] and n55[c]["sense"] != n55[p]["sense"]
task("T55", 55, "One word, two senses: a conclusion switches meaning between premise and result",
     "A claim uses a `term` in a `sense` (atoms) and may be inferred `from` one premise. For each claim C of c2..c6 set `switch_C` when C and its premise "
     "use the same term in different senses. A change of term is not a switch.",
     n55, ["EMPTY", "MASS", "LITERAL", "BYMETER", "POLE", "RUNNING"], f55)

# ---- #56 unknowns against independent conditions
n56 = {"u1": {}, "u2": {}, "u3": {}, "u4": {}, "e1": {"fixes": "u1"}, "e2": {"fixes": "u2"}, "e3": {"fixes": "u3", "follows_from": "e1"}, "e4": {"fixes": "u2"}}
fixed = {f["fixes"] for e, f in n56.items() if e.startswith("e") and not f.get("follows_from")}
task("T56", 56, "Pages of mathematics, a small structural statement: which unknowns are left free",
     "Conditions e1..e4 each `fixes` one unknown. A condition that `follows_from` another is not independent and fixes nothing. For each unknown U of u1..u4 "
     "set `free_U` when no independent condition fixes it. (The algebra that shows a condition follows from another is the host's; here it is given.)",
     n56, [], {"free_%s" % u: u not in fixed for u in ("u1", "u2", "u3", "u4")})

# ---- #58 systematic reviews
n58 = {"sA": {"db": "MEDLINE", "rule": "RCT", "date": "Y2024"}, "sB": {"db": "MEDLINE", "rule": "RCT", "date": "Y2024"}, "sC": {"db": "EMBASE", "rule": "RCT", "date": "Y2024"},
       "sD": {"db": "MEDLINE", "rule": "RCT", "date": "Y2020"}, "n1": {"scope": "sA"}, "n2": {"scope": "sA", "designed": "YES"},
       "r1": {"null": "n1", "asked": "sB"}, "r2": {"null": "n1", "asked": "sC"}, "r3": {"null": "n1", "asked": "sD"}, "r4": {"null": "n2", "asked": "sB"}}
f58 = {}
for r in ("r1", "r2", "r3", "r4"):
    s, a = n58[n58[n58[r]["null"]]["scope"]], n58[n58[r]["asked"]]
    f58["%s_holds" % r] = all(s[k] == a[k] for k in ("db", "rule", "date"))
for n in ("n1", "n2"):
    f58["%s_shown_absent" % n] = n58[n].get("designed") is not None
task("T58", 58, "No evidence of effect reported as evidence of no effect",
     "A scope has a database `db`, an inclusion `rule` and a `date` (atoms). A null result has the `scope` it was searched in and may be `designed` to detect "
     "the effect (the atom YES). A reading takes a `null` result and the scope it is `asked` about. Set `R_holds` when the scope of the reading's null result "
     "and the asked scope have the same db, the same rule and the same date (two scope nodes may be different nodes with equal parts). Set `N_shown_absent` "
     "when the null result N is designed.",
     n58, ["MEDLINE", "EMBASE", "RCT", "Y2024", "Y2020", "YES"], f58)

# ---- #59 a standard changes
dep_task("T59", 59, "Results that depend on a standard, and do not know when it changes",
         "The standard STD1 is replaced by a new version. Results rest on standards or on other results; r4 uses STD1 only through a derived result.",
         {"r1": {"d0": "STD1"}, "r2": {"d0": "STD2"}, "r3": {"d0": "r1", "d1": "STD2"}, "r4": {"d0": "r3"}, "r5": {"d0": "r2"}, "r6": {"d0": "r4", "d1": "r5"}},
         ["STD1", "STD2"], "STD1", ["r1", "r2", "r3", "r4", "r5", "r6"], "review")

# ---- X1 a list: is an item on it, and which is last
n_x1 = {"a%d" % i: {"next": ("a%d" % (i + 1)) if i < 6 else None} for i in range(7)}
n_x1["z"] = {}
on = reach(n_x1, "a0", ("next",)) | {"a0"}
task("X1", None, "Technical: walk a list",
     "A list a0..a6 linked by `next`; z is not on it. Starting from a0, follow `next`. Set `on_N` for each N of a3, a6, z when N is met on the walk "
     "(a0 itself counts), and `last_N` for each N of a5, a6 when N is the node whose `next` is nothing.",
     n_x1, [], {"on_a3": "a3" in on, "on_a6": "a6" in on, "on_z": "z" in on, "last_a5": False, "last_a6": True})

# ---- X2 reach with a cycle and a chain of five edges (Q-0033)
n_x2 = {"u1": {"d0": "FS1", "d1": "U"}, "u2": {"d0": "u1", "d1": "FS3"}, "u3": {"d0": "u2", "d1": "U"}, "u4": {"d0": "u3", "d1": "FS2"}, "u5": {"d0": "u4"},
        "w1": {"d0": "w2", "d1": "FS"}, "w2": {"d0": "w1", "d1": "FS1"}}
cs = ["FS", "FS1", "FS2", "FS3", "U"]
task("X2", None, "Technical: what a value rests on, through a chain of five edges and a cycle",
     "Values rest on conventions FS, FS1, FS2, FS3, U or on other values (fields d0, d1, d2); w1 and w2 rest on each other. For V of u5, w1 and each "
     "convention C set `V_on_C` when C is reachable from V by one or more steps along d0, d1, d2. The walk must end although the data holds a cycle.",
     n_x2, cs, {"%s_on_%s" % (v, c): c in reach(n_x2, v, D3) for v in ("u5", "w1") for c in cs})

# ---- X3 the third answer
n_x3 = {"p1": {"in_S": "YES", "in_S1": "NO"}, "p2": {"in_S": "BEFORE", "in_S1": "BEFORE", "in_S2": "BEFORE"}, "p3": {"in_S": "BEFORE"}, "p4": {"in_S1": "NO", "in_S2": "NO"}}
f_x3 = {}
for p, f in n_x3.items():
    vs = list(f.values())
    kind = "one_frame" if len(vs) == 1 else ("same" if len(set(vs)) == 1 else "depends")
    for k in ("depends", "same", "one_frame"):
        f_x3["%s_%s" % (p, k)] = kind == k
task("X3", None, "Technical: yes, no, or depends on the frame",
     "A pair of events has a verdict (an atom) in each frame where it is stated: fields in_S, in_S1, in_S2, some unset. For each pair P of p1..p4 set exactly "
     "one flag: `P_one_frame` when exactly one field is set; `P_same` when two or more are set and all set verdicts are the same atom; `P_depends` when two "
     "set verdicts differ.",
     n_x3, ["YES", "NO", "BEFORE"], f_x3)


def render(t):
    lines = ["# %s: %s" % (t["id"], t["title"]), "", "Issue: %s" % ("#%d" % t["issue"] if t["issue"] else "none (technical)"), "", "## What to compute", "", t["ask"], "",
             "## The data", "", "Atoms (nodes with no fields, compared by identity): %s" % (", ".join(t["atoms"]) or "none"), "", "Nodes and their fields (a field not listed is null):", ""]
    for n, f in t["nodes"].items():
        lines.append("- %s: %s" % (n, ", ".join("%s -> %s" % kv for kv in f.items()) or "(no fields)"))
    lines += ["", "## The flags to produce (the outputs)", ""] + ["- %s" % k for k in t["expected"]]
    return "\n".join(lines) + "\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    index = ["# The tasks", "", "| id | issue | title | nodes | atoms | flags |", "| --- | --- | --- | --- | --- | --- |"]
    for t in TASKS:
        with open(os.path.join(OUT, t["id"] + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(t, f, indent=1, sort_keys=True)
            f.write("\n")
        with open(os.path.join(OUT, t["id"] + ".md"), "w", encoding="utf-8", newline="\n") as f:      # what a program author is given: no expected values
            f.write(render(t))
        index.append("| %s | %s | %s | %d | %d | %d |" % (t["id"], t["issue"] or "-", t["title"], len(t["nodes"]), len(t["atoms"]), len(t["expected"])))
    with open(os.path.join(OUT, "INDEX.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(index) + "\n")
    print("wrote %d tasks; issues covered: %s" % (len(TASKS), sorted({t["issue"] for t in TASKS if t["issue"]})))


if __name__ == "__main__":
    main()
