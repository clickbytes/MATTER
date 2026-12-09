"""Level 9: the twin journey through frames (Q-0033, I-0032). The nodes read the saved result analysis/results/q0033.json, so they need no core and run on
any OS; the run itself needs Linux x86-64 and gcc (python3 analysis/q0033/run.py)."""
import json
import os
from .common import judge, rec, ROOT
import host

SAVED = os.path.join(ROOT, "analysis", "results", "q0033.json")
MANIFEST = os.path.join(ROOT, "analysis", "q0033", "manifest.json")


def _load():
    with open(SAVED, encoding="utf-8") as f:
        res = json.load(f)
    with open(MANIFEST, encoding="utf-8") as f:
        man = json.load(f)
    return res, man


def _question(q, title, what):
    def node(c):
        res, man = _load()
        total = man["totals"][q]
        core = res["right"]["core-dfs"][q]
        base = max(res["right"]["SQL-recursive"][q], res["right"]["script"][q])
        agree = core == total and base == total
        return rec(title, judge(agree, core, base), "score = items of %s answered right (higher is better); the baseline is the better of SQLite and the script" % q,
                   {"items_right": core, "of": total, "depth3_reader": res["right"]["core-depth3"][q], "direct_only": res["right"]["direct-only"][q]},
                   {"items_right": base, "of": total}, agree, host.ledger().count("compare", 3), what)
    return node


def n97(c):
    res, man = _load()
    core, sql, script = (res["host_work"][m]["total"] for m in ("core-dfs", "SQL-recursive", "script"))
    led = host.ledger().count("compare", 3)
    return rec("host work over the 121 items: operations the host performs", judge(True, core, min(sql, script), higher_is_better=False),
               "score = host operations in all (lower is better); the unit differs (lines of generated program against statements)",
               {"host_operations": core, "of_which_encode": res["host_work"]["core-dfs"]["encode"]}, {"SQL": sql, "script": script}, True, led,
               "the core's case is written by a generator; the baselines' by a query. The count is a lower bound")


def n98(c):
    res, man = _load()
    loop = [r["instructions"] for k, r in res["core"]["core-dfs"]["runs"].items() if not k.startswith("q4/")]
    unrolled = [r["instructions"] for k, r in res["core"]["core-depth3"]["runs"].items() if not k.startswith("q4/")]
    return {"title": "the loop with a visited mark against the unrolled reader of Q-0028 (the core against itself)", "outcome": "info",
            "rule": "no score; a comparison of two readers on the same 52 values",
            "core": {"loop_instructions": [min(loop), max(loop)], "unrolled_instructions": [min(unrolled), max(unrolled)],
                     "loop_right": sum(res["right"]["core-dfs"].values()), "unrolled_right": sum(res["right"]["core-depth3"].values()), "of": man["item_count"]},
            "baseline": None, "agree": True, "host": host.ledger().count("compare").as_dict(),
            "notes": "the loop answers all items, cycles and chains of five edges included; the unrolled reader of three levels misses what lies further, and is longer"}


NODES = {"9.1": _question("Q1", "Q1: the 55 pairs of event coordinates, comparable or refused", "sets of frames compared"),
         "9.2": _question("Q2", "Q2: three invariance checks (an interval equal from two frames)", "exact numerics are host law in every method"),
         "9.3": _question("Q3", "Q3: the 28 pairs of quantities that may be added", "equal frames, or both invariant"),
         "9.4": _question("Q4", "Q4: yes, no or depends on the frame, for four pairs of events", "verdicts compared"),
         "9.5": _question("Q5", "Q5: what each of 26 values rests on (a chain of five edges and a cycle)", "the loop with a visited mark"),
         "9.6": _question("Q6", "Q6: the values to recompute when a convention is switched", "reach by convention"),
         "9.7": n97, "9.8": n98}
