"""Level 7: the limits. Where the core breaks, and what is left to the host."""
import json, os
from .common import judge, rec, legacy, checks_ok, ROOT
import asm, host, core as corelib


def n71(c):
    fill = asm.assemble("\n".join(["NEW r1"] * 33) + "\nHALT")
    forget = asm.assemble("\n".join("NEW r1\nCOPY r1 r0" for _ in range(40)) + "\nHALT")     # allocate and drop the reference, 40 times
    fits = asm.assemble("\n".join(["NEW r1"] * 32) + "\nHALT")
    runs = c.run([("fill33", fill), ("forget40", forget), ("fill32", fits)])
    s = [corelib.summary(r) for r in runs]
    agree = (s[0]["status"] == "FAILED" and s[0]["error"] == "OOM" and s[1]["status"] == "FAILED" and s[1]["error"] == "OOM"
             and s[2]["status"] == "HALTED")
    n = 100000
    for _ in range(n):
        x = object()
        x = None
    return rec("nothing is freed: allocate and forget", judge(agree, s[1]["entities"], n),
               "score = allocations that were possible (higher is better); the core allows 32 in all, a language with a collector does not run out",
               {"fill32": s[2]["status"], "fill33": [s[0]["status"], s[0]["error"]], "forget40": [s[1]["status"], s[1]["error"]], "entities_at_failure": s[1]["entities"]},
               {"allocations_done": n, "ran_out": False}, agree, host.ledger().count("encode", 3),
               "dropping every reference does not give an entity back: the 33rd NEW fails whatever the registers hold")


def n72(c):
    q22 = legacy("q0022")
    q4 = legacy("q0004")
    mul = q4["totals"]["N-mul"]
    # q0022 carries one prediction that was wrong and is recorded as such (K2b, v0.23): the node asks whether this run reproduces the saved result
    saved = json.load(open(os.path.join(ROOT, "analysis", "results", "q0022.json"), encoding="utf-8"))
    same = [(c["check"], c["observed"]) for c in q22["checks"]] == [(c["check"], c["observed"]) for c in saved["checks"]]
    agree = same and mul["wrong_value"] == 0
    return rec("products, squares and the identities of order two", judge(agree, 1, 6),
               "score = states of levels 1 to 3 (6 states) for which the identity of order two fits in 32 entities (C-0060); higher is better",
               {"states_that_fit": 1, "of": 6, "unary_products_that_fit": "%d of %d" % (mul["halted"], mul["runs"]), "legacy_q0022": dict(checks_ok(q22), reproduces_the_saved_result=same, note="one prediction of Q-0022 was wrong and is recorded (C-0060)")},
               {"states_that_fit": 6, "of": 6}, agree, host.ledger().count("law", 6),
               "a value is never wrong on the core, it is refused for want of entities; complex amplitudes are not attempted")


def n73(c, results=None):
    """What stays with the host, and how much: the ledgers of every node that ran before this one."""
    results = results or {}
    kinds = {}
    per = {}
    for k, r in results.items():
        if r.get("host"):
            per[k] = r["host"]["total"]
            for a, b in r["host"].items():
                if a != "total":
                    kinds[a] = kinds.get(a, 0) + b
    total = sum(kinds.values())
    return {"title": "what stays with the host, and how much", "outcome": "info", "rule": "no score; the sum of the ledgers of the nodes run before this one",
            "core": {"nodes_counted": len(per)}, "baseline": {"host_work_by_kind": kinds, "total": total, "largest": sorted(per.items(), key=lambda kv: -kv[1])[:3]},
            "agree": True, "host": None,
            "notes": "a count of operations the host does outside the core, a lower bound (a library call counts once). Every node writes its program, decodes its answer and compares it; "
                     "the core does the steps. Where the baseline needs no such surrounding work the comparison of length is not the whole of it"}


NODES = {"7.1": n71, "7.2": n72, "7.3": n73}
