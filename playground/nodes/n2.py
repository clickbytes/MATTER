"""Level 2: states of knowledge. Unknown, absent, inapplicable, contradictory; worlds cut by observations; the closed-world step."""
import itertools
from .common import judge, rec, legacy, load, checks_ok
import asm, gen, host
import core as corelib


def _obs(res):
    return {c["check"]: c["observed"] for c in res["checks"]}


def n21(c):
    q5 = legacy("q0005")
    base = load("q0024").case_a()
    cls = _obs(q5)
    core = {"unknown": cls["prefix 0: q"], "exact_zero": cls["prefix 3: q"], "contradiction": cls["prefix 4: q"],
            "inapplicable": cls["prefix 0: p"], "absent": cls["prefix 0: r"]}
    core_collapsed = sum(1 for a, b in itertools.combinations(sorted(core), 2) if core[a] == core[b])
    best = min(base["collapsed_pairs"].values())
    return rec("five situations kept apart: unknown, exact zero, contradiction, inapplicable, absent", judge(q5["all_as_predicted"], core_collapsed, best, False),
               "score = pairs of the 5 situations (10 pairs) that the method gives the same answer (lower is better); against the best baseline",
               {"collapsed_pairs": core_collapsed, "classes": core, "legacy": checks_ok(q5)},
               {"collapsed_pairs": base["collapsed_pairs"], "host_work": base["host_work"]}, q5["all_as_predicted"],
               host.ledger().count("search", 5), "SQL with NULL and a dict collapse 3 pairs; a table of worlds collapses none, as the core")


WORLDS = [(m, v, q) for m in (1, 2) for v in (0, 1, 2) for q in (-1, 0, 1)]


def n22(c):
    q5 = legacy("q0005")
    o = _obs(q5)
    core_counts = [o["prefix %d: worlds" % k] for k in range(5)]
    steps = [("v", 2), ("E", 4), ("q", 0), ("m", 1)]
    ws, base_counts, tests = list(WORLDS), [len(WORLDS)], 0
    for name, val in steps:
        keep = []
        for m, v, q in ws:
            tests += 1
            if {"v": v, "q": q, "m": m, "E": m * v * v / 2}[name] == val:
                keep.append((m, v, q))
        ws = keep
        base_counts.append(len(ws))
    core_ops = o["full run: executed"]
    agree = core_counts == base_counts
    return rec("18 worlds cut by four observations: 18, 6, 3, 1, 0", judge(agree, core_ops, tests, False),
               "score = operations (lower is better). The units differ: instructions of the core against element tests of a list; the node does not claim they are equal",
               {"worlds_after": core_counts, "instructions_executed": core_ops, "entities": o["full run: entity_count"], "legacy": checks_ok(q5)},
               {"worlds_after": base_counts, "element_tests": tests}, agree, host.ledger().count("search", 4).count("compare", 5))


def n23(c):
    q5 = legacy("q0005")
    o = _obs(q5)
    core = o["prefix 4: q"]
    agree = core == "CONTRADICTION" and o["prefix 4: worlds"] == 0
    return rec("no world is left: contradiction, not zero", judge(agree, 1, 1), "both name the empty set of worlds a contradiction",
               {"class": core, "worlds": o["prefix 4: worlds"]}, {"class": "CONTRADICTION", "worlds": 0}, agree, host.ledger().count("compare", 1))


def _remaining(r):
    rows = r["c"]["relations"]
    return sum(1 for w in (1, 2, 3) if not rows[w][3])        # entities 2, 3, 4 are the worlds; label 3 is the mark of exclusion


def _models(constraints):
    """Models over the atoms (a, b) that satisfy 'a or b' and the extra literals."""
    return [m for m in itertools.product((False, True), repeat=2) if (m[0] or m[1]) and all(m[i] == v for i, v in constraints)]


def n24(c):
    progs = [(k, asm.assemble(gen.closed_world(k))) for k in ("simultaneous", "sequential")]
    runs = c.run(progs)
    core = {k: _remaining(r) for (k, _), r in zip(progs, runs)}
    # reference: Reiter's closed world assumption on the original database; and the same closing done one atom at a time
    db = _models([])
    unknown = [i for i in (0, 1) if len({m[i] for m in db}) == 2]
    base = {"simultaneous": len(_models([(i, False) for i in unknown]))}
    left, closed = db, []
    for i in (0, 1):
        if len({m[i] for m in left}) == 2:
            closed.append((i, False))
            left = [m for m in left if m[i] is False]
    base["sequential"] = len(left)
    agree = core == base and all(r["c"]["status"] == 1 for r in runs)
    return rec("closed-world step on 'P(a) or P(b)' (Reiter, example 5.1): simultaneous and sequential", judge(agree, 2, 2),
               "score = distinct answers found for the two orders of closing (2 = the order matters, shown); both must give the same worlds",
               {"worlds_left": core, "instructions": {k: corelib.summary(r)["executed"] for (k, _), r in zip(progs, runs)}},
               {"worlds_left": base}, agree, host.ledger().count("encode", 2).count("decode", 2).count("compare", 2),
               "closing all unknown atoms at once leaves no world (a contradiction); closing one by one leaves one. The order matters, in the form and in the logic alike")


NODES = {"2.1": n21, "2.2": n22, "2.3": n23, "2.4": n24}
