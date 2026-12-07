"""Q-0024: the cases done on the core, done again by methods that exist. Standard library only; nothing is random; no core is run.

The core's side is read from the saved results of Q-0005, Q-0006 and Q-0015. Every output is compared with the manifest written by predict.py.

    python analysis/q0024/run.py       writes analysis/results/q0024.json; exit 1 if any output differs from the prediction
"""

import importlib.util
import itertools
import json
import os
import sqlite3
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0024.json")
COALESCE_NULL = False       # set by a test: an SQL record that reads NULL as zero, so that the unknown and the exact zero must collapse
NO_ACCEPT = False           # set by a test: a partition check that never compares acceptance


def _ledger():
    spec = importlib.util.spec_from_file_location("hostwork", os.path.join(ROOT, "analysis", "lib", "hostwork.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.HostLedger()


def _read(*rel):
    with open(os.path.join(ROOT, *rel), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- case A: the states of knowledge

WORLDS = [{"m": m, "v": v, "q": q, "E": m * v * v / 2, "p": None} for m in (1, 2) for v in (0, 1, 2) for q in (-1, 0, 1)]
SITUATIONS = {
    "unknown": ("q", {}),
    "exact_zero": ("q", {"q": 0}),
    "contradiction": ("q", {"v": 2, "E": 4, "m": 1}),
    "inapplicable": ("p", {}),
    "absent": ("r", {}),
}


def canon(values):
    return "[" + ",".join(sorted(repr(v) for v in values)) + "]"


def sql_record(field, obs, led):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE body (m, v, q, E, p)")
    db.execute("INSERT INTO body VALUES (NULL, NULL, NULL, NULL, NULL)")
    led.count("encode")
    for col, val in obs.items():
        db.execute("UPDATE body SET %s = ?" % col, (val,))
        led.count("encode")
    select = "COALESCE(%s, 0)" % field if COALESCE_NULL and field == "q" else field
    try:
        return canon([r[0] for r in db.execute("SELECT %s FROM body" % select)])
    except sqlite3.OperationalError:
        return "ERR:OperationalError"
    finally:
        db.close()


def py_dict(field, obs, led):
    d = {"m": None, "v": None, "q": None, "E": None, "p": None}
    led.count("encode")
    for col, val in obs.items():
        d[col] = val
        led.count("encode")
    try:
        return repr(d[field])
    except KeyError:
        return "ERR:KeyError"


def sql_worlds(field, obs, led):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE worlds (m, v, q, E, p)")
    for w in WORLDS:
        db.execute("INSERT INTO worlds VALUES (?, ?, ?, ?, ?)", (w["m"], w["v"], w["q"], w["E"], w["p"]))
        led.count("encode")
        led.count("law")
    where = " AND ".join("%s = %s" % (c, v) for c, v in sorted(obs.items())) or "1"
    try:
        return canon([r[0] for r in db.execute("SELECT DISTINCT %s FROM worlds WHERE %s" % (field, where))])
    except sqlite3.OperationalError:
        return "ERR:OperationalError"
    finally:
        db.close()


def py_worlds(field, obs, led):
    ws = [dict(w) for w in WORLDS]
    led.count("encode", len(ws))
    led.count("law", len(ws))
    for col, val in obs.items():
        ws = [w for w in ws if w[col] == val]
        led.count("search")
    try:
        return canon({w[field] for w in ws} if ws else set()) if field in WORLDS[0] else "ERR:KeyError"
    except KeyError:
        return "ERR:KeyError"


A_METHODS = {"SQL-record": sql_record, "PY-dict": py_dict, "SQL-worlds": sql_worlds, "PY-worlds": py_worlds}


def case_a():
    out, collapsed, which, host = {}, {}, {}, {}
    for name, fn in A_METHODS.items():
        led = _ledger()
        out[name] = {sit: fn(field, obs, led) for sit, (field, obs) in SITUATIONS.items()}
        pairs = [(a, b) for a, b in itertools.combinations(sorted(SITUATIONS), 2) if out[name][a] == out[name][b]]
        collapsed[name] = len(pairs)
        which[name] = ["%s~%s" % p for p in pairs]
        host[name] = led.as_dict()
    saved = _read("analysis", "results", "q0005.json")
    cls = {c["check"]: c["observed"] for c in saved["checks"]}
    core = {"unknown": cls["prefix 0: q"], "exact_zero": cls["prefix 3: q"], "contradiction": cls["prefix 4: q"],
            "inapplicable": cls["prefix 0: p"], "absent": cls["prefix 0: r"]}
    core_collapsed = len([1 for a, b in itertools.combinations(sorted(core), 2) if core[a] == core[b]])
    return {"outputs": out, "collapsed_pairs": collapsed, "collapsed_which": which, "host_work": host,
            "core_classes": core, "core_collapsed_pairs": core_collapsed,
            "core_note": "the situations of the core are the prefixes of the canonical order v=2, E=4, q=0, m=1 (prefix 3 for the exact zero, 4 for the contradiction), not the exact observation sets above; the classes are the same"}


# ---------------------------------------------------------------- case B: the 21 quantity cases

FACTOR = {"YD": 3, "FT": 1, "U": 1}
DIM = {"LEN": "LEN", "TIME": "TIME", "TABS": "TEMP", "TDIF": "TEMP", "SPEED": "SPEED"}


def base(q):
    return F(q["v"]) * FACTOR[q["u"]]


def units_layer(case):
    a, b = case["a"], case["b"]
    op = case["op"]
    if op in ("add", "eq"):
        if DIM[a["d"]] != DIM[b["d"]]:
            return ("refused", "DIM")
        return ("value", base(a) + base(b)) if op == "add" else ("bool", base(a) == base(b))
    if b["v"] == 0:
        return ("refused", "ZERO")
    return ("value", base(a) / base(b))


def matches(case, got):
    exp = case["expected"]
    if "refused" in exp:
        return got == ("refused", exp["refused"])
    if "bool" in exp:
        return got == ("bool", exp["bool"])
    if "ratio" in exp:
        return got == ("value", F(exp["ratio"][0], exp["ratio"][1]))
    return got[0] == "value" and got[1] == F(exp["value"]) * FACTOR[exp["unit"]]


def case_b():
    cases = _read("analysis", "q0006", "manifest.json")["cases"]
    rows, mism, by_code = {}, [], {}
    for name, case in cases.items():
        got = units_layer(case)
        ok = matches(case, got)
        rows[name] = {"got": [got[0], str(got[1])], "ok": ok}
        code = case["expected"].get("refused")
        if code:
            by_code.setdefault(code, [0, 0])
            by_code[code][1] += 1
            by_code[code][0] += 0 if ok else 1
        if not ok:
            mism.append(name)
    saved = _read("analysis", "results", "q0006.json")
    cls = {c["check"]: c for c in saved["checks"]}
    core_ok = cls["cases run"]["observed"] == 21 and cls["cases whose outcome differs from the manifest"]["observed"] == []
    return {"cases": rows, "matches": len(cases) - len(mism), "mismatches": mism, "by_code": by_code,
            "core_21_of_21": core_ok, "limit": "the layer is a minimal one written for this case, not a named library; pint was not run"}


# ---------------------------------------------------------------- case C: the reductions of an automaton

def lang_word(delta, accepting, p, q):
    """The shortest word on which the states p and q differ in acceptance, or None; breadth-first over pairs."""
    seen, frontier = {(p, q)}, [((p, q), "")]
    while frontier:
        nxt = []
        for (x, y), w in frontier:
            if not NO_ACCEPT and ((x in accepting) != (y in accepting)):
                return w
            for i, letter in enumerate("ab"):
                pair = (delta[str(x)][i], delta[str(y)][i])
                if pair not in seen:
                    seen.add(pair)
                    nxt.append((pair, w + letter))
        frontier = nxt
    return None


def case_c():
    m = _read("analysis", "q0015", "manifest.json")
    delta, accepting = m["automaton"]["delta"], set(m["automaton"]["accepting"])
    result = {}
    saved = _read("analysis", "results", "q0015.json")["outcomes"]
    for name, cand in m["candidates"].items():
        blocks = {}
        for s, b in enumerate(cand["block_of_state"]):
            blocks.setdefault(b, []).append(s)
        bad = None
        for _, members in sorted(blocks.items(), key=lambda kv: kv[1][0]):
            for p, q in itertools.combinations(members, 2):
                w = lang_word(delta, accepting, p, q)
                if w is not None and bad is None:
                    bad = {"pair": [p, q], "word": w}
        core = saved[name]
        breaks = core["first_violation"]["breaks"] if core["first_violation"] else None
        carries = None
        if bad is not None and breaks is not None:
            carries = (bad["word"] == "" and breaks == "acceptance") or (bad["word"] != "" and breaks == "letter " + bad["word"][0])
        result[name] = {"lossless": bad is None, "pair": bad["pair"] if bad else None, "word": bad["word"] if bad else None,
                        "core_lossless": core["reported_lossless"], "core_pair": core["first_violation"]["pair"] if core["first_violation"] else None,
                        "core_breaks": breaks, "baseline_word_carries_the_core_reason": carries}
    return result


# ---------------------------------------------------------------- the comparison with the prediction

def compare(res, man):
    checks = []

    def chk(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    A, B, C = res["A"], res["B"], res["C"]
    for method, pred in man["A"]["predicted_outputs"].items():
        chk("A %s: native outputs" % method, pred, A["outputs"][method])
        chk("A %s: collapsed pairs" % method, man["A"]["predicted_collapsed_pairs"][method], A["collapsed_pairs"][method])
    for method in ("SQL-record", "PY-dict"):
        chk("A %s: which pairs" % method, man["A"]["predicted_collapsed_which"], A["collapsed_which"][method])
    chk("A core: collapsed pairs", 0, A["core_collapsed_pairs"])
    chk("B matches", man["B"]["predicted_matches"], B["matches"])
    chk("B mismatches", sorted(man["B"]["predicted_mismatches"]), sorted(B["mismatches"]))
    chk("B mismatches by refusal code", man["B"]["predicted_by_code"], B["by_code"])
    chk("B core: 21 of 21", True, B["core_21_of_21"])
    for name, pred in man["C"]["predicted"].items():
        c = C[name]
        chk("C %s: verdict, pair and word" % name, pred, {"lossless": c["lossless"], "pair": c["pair"], "word": c["word"]})
        chk("C %s: verdict and pair as the core's" % name, [c["core_lossless"], c["core_pair"]], [c["lossless"], c["pair"]])
        if not c["lossless"]:
            chk("C %s: the word carries the core's reason" % name, True, c["baseline_word_carries_the_core_reason"])
    return checks


def run():
    res = {"A": case_a(), "B": case_b(), "C": case_c()}
    man = _read("analysis", "q0024", "manifest.json")
    checks = compare(res, man)
    return {"case": "baselines of CTX-C, CTX-D and the automaton control", "question": "Q-0024", "A": res["A"], "B": res["B"], "C": res["C"],
            "checks": checks, "all_as_predicted": all(c["ok"] for c in checks), "core_runs": 0}


def main():
    result = run()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    for c in result["checks"]:
        print("%s   %s: expected %s, observed %s" % ("ok " if c["ok"] else "DIFF", c["check"], c["expected"], c["observed"]))
    print("as predicted: %s" % result["all_as_predicted"])
    return 0 if result["all_as_predicted"] else 1


if __name__ == "__main__":
    sys.exit(main())
