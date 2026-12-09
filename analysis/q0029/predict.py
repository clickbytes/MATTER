"""Q-0029: the prediction, frozen before run.py exists. Writes analysis/q0029/manifest.json. Shares no code with run.py.

Evidence counted twice through a shared lineage of sources. The case is taken from NICEIL (clickbytes/NICEIL at 855b681): its master document
(section 12.2: parameters learned on one edition of the atomic-mass evaluation are not independent of that edition; different theoretical tables may
share fit data, so an ensemble comparison is not an independent replication) and its source audit of 2026-12-05 (FRDM2012 fitted ten constants to 2,149
masses of AME2003; HFB-24 fitted to 2,353 masses of AME2012; the FRDM residual column is AME2020 minus FRDM2012; separation energies recomputed from
AME2026 and compared with the AME2026 reaction tables are one edition, not an independent validator; E02 scores a fixed demonstration model on AME2026).

A ROOT is a body of input that nothing else in the case produces: the measurements first evaluated in an edition (M03, M12, M20, M26), the demonstration
coefficients of NICEIL (DEMO, not fitted in that package; their own fit history is not recorded) and CODATA 2022 (the mass unit). An edition of the
evaluation rests on the previous edition and on the measurements new to it (an assumption of the case: an edition carries the earlier input forward).
Two sources counted together as agreeing are counted twice when they rest on a common root; the shared roots are the answer.

Three questions, 84 items. Q1: for each of the 66 pairs of the 12 sources, the sorted list of shared roots (empty: independent as far as recorded).
Q3: for each source, the roots it rests on. Q4: for each root, the sources to re-examine if it is withdrawn. The reference is computed here by a
transitive closure (Warshall), not by a search.
"""

import json
import os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))

ROOTS = {
    "M03": "the measurements evaluated in AME2003",
    "M12": "the measurements new to AME2012",
    "M20": "the measurements new to AME2020",
    "M26": "the measurements new to AME2026",
    "DEMO": "the demonstration coefficients of NICEIL's E00 (15.75, 17.8, 0.711, 23.7, 12.0 MeV); not fitted in the package, fit history not recorded",
    "CODATA": "CODATA 2022 (u c^2 = 931.49410372 MeV)",
}

SOURCES = {
    "AME2003": ["M03"],
    "AME2012": ["AME2003", "M12"],
    "AME2020": ["AME2012", "M20"],
    "AME2026": ["AME2020", "M26"],
    "FRDM2012": ["AME2003"],
    "HFB24": ["AME2012"],
    "FRDMresid": ["AME2020", "FRDM2012"],
    "S1n_own": ["AME2026"],
    "S1n_rct2": ["AME2026"],
    "E00": ["DEMO"],
    "E02": ["E00", "AME2026"],
    "B_own": ["AME2026", "CODATA"],
}

WHERE = {
    "AME2003": "NICEIL research/audits/I003_R01_R02_source_audit_2026-12-05.md (mass.mas03, SHA-256 33405560...)",
    "AME2012": "the same audit (mass.mas12, SHA-256 81e887c7...)",
    "AME2020": "the same audit (mass_1.mas20, present locally, not used); NICEIL_MASTER_RESEARCH.md section 12.2",
    "AME2026": "NICEIL_DATA_CATALOG.md (mass.mas26) and the same audit",
    "FRDM2012": "the same audit: ten constants fitted to 2,149 masses of AME2003",
    "HFB24": "the same audit: fitted to 2,353 masses of AME2012 (Z, N >= 8)",
    "FRDMresid": "the same audit: the resid column is AME2020 minus FRDM2012; 'cannot serve as a result independent of AME2020'",
    "S1n_own": "the same audit: S1n recomputed from AME2026 mass excesses (ME of n and H from the same records)",
    "S1n_rct2": "the same audit: rct2.mas26, AME2026 Part II; 'the same edition of AME, not an independent experimental validator'",
    "E00": "NICEIL_MASTER_RESEARCH.md section 5: the demonstration coefficients, 'not fitted in this package'",
    "E02": "NICEIL research/README.md: E02 scores a fixed demonstration model on the evaluated AME2026 table",
    "B_own": "the same audit: binding energies from AME2026 masses with u c^2 of CODATA 2022",
}

NAMED = {
    "FRDM2012|HFB24": "an ensemble of two mass models (section 12.2: not an independent replication)",
    "AME2020|FRDMresid": "the FRDM residual as a test of AME2020",
    "S1n_own|S1n_rct2": "the formula gate S1n: own against published",
    "AME2026|E02": "E02's score on AME2026",
    "AME2026|HFB24": "HFB-24 against AME2026 at the frozen test nuclides",
    "E00|FRDM2012": "the demonstration model against FRDM2012",
}


def closure():
    """Warshall over all nodes: reach[x] is the set of nodes reachable from x."""
    nodes = list(ROOTS) + list(SOURCES)
    reach = {x: set(SOURCES.get(x, [])) for x in nodes}
    for k in nodes:
        for i in nodes:
            if k in reach[i]:
                reach[i] |= reach[k]
    return {s: sorted(r for r in reach[s] if r in ROOTS) for s in SOURCES}


def within(s, depth):
    """A reader that follows at most DEPTH edges: the controls."""
    found, front = set(), {s}
    for _ in range(depth):
        nxt = set()
        for n in front:
            for d in SOURCES.get(n, []):
                if d in ROOTS:
                    found.add(d)
                else:
                    nxt.add(d)
        front = nxt
    return sorted(found)


def items_from(rests):
    q1 = {"%s|%s" % (a, b): sorted(set(rests[a]) & set(rests[b])) for a, b in combinations(sorted(SOURCES), 2)}
    q3 = {s: rests[s] for s in sorted(SOURCES)}
    q4 = {r: sorted(s for s in SOURCES if r in rests[s]) for r in ROOTS}
    return {"Q1": q1, "Q3": q3, "Q4": q4}


def main():
    ref = closure()
    items = items_from(ref)

    def right(rests):
        got = items_from(rests)
        return {q: sum(got[q][k] == items[q][k] for k in items[q]) for q in items}
    expected = {
        "SQL-recursive": right(ref), "datalog": right(ref), "core-dfs": right(ref),
        "core-depth3": right({s: within(s, 3) for s in SOURCES}),
        "direct-only": right({s: within(s, 1) for s in SOURCES}),
    }
    totals = {q: len(items[q]) for q in items}
    named = {k: {"what": v, "shared_roots": items["Q1"][k]} for k, v in NAMED.items()}
    manifest = {
        "question": "Q-0029", "niceil_commit": "855b681e4534351634962480db4592c4d51eea2a",
        "roots": ROOTS, "sources": SOURCES, "where_in_niceil": WHERE, "named_agreements": named,
        "items": items, "totals": totals, "item_count": sum(totals.values()),
        "counted_twice_pairs": sum(1 for v in items["Q1"].values() if v),
        "expected_right": expected,
        "conventions_needed": {
            "SQL-recursive": ["the layout of the node and edge tables", "the kind of a node (root or source)"],
            "datalog": ["the facts dep/2 and root/1", "the kind of a node (root/1)"],
            "core": ["the layout of the node (labels 0 to 2 are what it rests on)", "a root is an entity in a register compared by identity",
                     "label 3 as the parent and visited mark of the loop"],
        },
        "rule": "By the rule of I-0027, nothing is gained on a question if a baseline answers every item of it right with no more conventions than the core needed. A gain on a question needs a baseline that answers fewer items right, or that needs a convention the core does not.",
        "predicted": {
            "all_baselines_right": True, "core_dfs_right": True,
            "verdict_on_each_question": {q: "nothing gained" for q in items},
            "conventions": {"SQL-recursive": 2, "datalog": 2, "core": 3},
            "opcodes_beyond_the_six": 0,
            "entities_per_query_program_at_most": 32,
            "instructions_per_query_program": [40, 150],
            "host_work_of_the_core_at_least_ten_times_each_baseline": True,
            "the_named_agreements_counted_twice": 5,
        },
        "would_show_the_prediction_wrong": "a baseline that misses a double count the core finds; the core's loop missing a root at depth five (S1n_own to M03); an operation beyond the six; a query program above 32 entities; a convention in the baselines that the core does not need",
    }
    path = os.path.join(HERE, "manifest.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote %s: %d items, %d pairs counted twice; expected right %s" % (path, manifest["item_count"], manifest["counted_twice_pairs"],
                                                                            {m: sum(v.values()) for m, v in expected.items()}))


if __name__ == "__main__":
    main()
