#!/usr/bin/env python3
"""Q-0033: the twin journey through frames. Two baselines (SQLite with a recursive query; a script with a depth-first search and exact fractions),
the core with a loop and a visited mark (playground/reach.py) and two controls (the three-level reader of Q-0028; a reader of direct dependences),
on the 121 items of analysis/q0033/manifest.json, written before this file existed. Compared with the prediction; exit 1 if one differs.

Run on Linux x86-64 with gcc (WSL on Windows): the core's C and assembly backends are both run and compared. Without the core the baselines run and
nothing is written.
"""
import importlib.util
import json
import os
import platform
import shutil
import sqlite3
import sys
import tempfile
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0033.json")
sys.path.insert(0, os.path.join(ROOT, "playground"))
import asm  # noqa: E402
import reach  # noqa: E402

CONVS = ["FS", "FS1", "FS2", "FS3", "U", "INV"]
FRAMES = ["FS", "FS1", "FS2", "FS3", "U"]


def _load(name, *rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HW = _load("hw_q0033", "analysis", "lib", "hostwork.py")


def can_run_core():
    return (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64") and shutil.which("gcc") is not None
            and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))


def manifest():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------ the host's laws (exact), the same for every method (D-0007)

def coords(man):
    return {k: (F(v[0]), F(v[1])) for k, v in man["coordinates"].items()}


def interval2(c, a, b):
    return (c[b][0] - c[a][0]) ** 2 - (c[b][1] - c[a][1]) ** 2


def invariants(man, led):
    """The values verified invariant: an interval that is equal when computed from two frames; and what is derived from invariants only."""
    c = coords(man)
    led.count("law", 4)
    inv = set()
    for a, b, a1, b1, name, name1 in (("E0@S", "T@S", "E0@S1", "T@S1", "sOutS", "sOutS1"), ("T@S", "E1@S", "T@S2", "E1@S2", "sBackS", "sBackS2")):
        led.count("compare")
        if interval2(c, a, b) == interval2(c, a1, b1):
            inv |= {name, name1}
    graph = man["inheritance_graph"]
    changed = True
    while changed:
        changed = False
        for v in ("tauOut", "tauBack", "tauTotal"):
            if v not in inv and all(d in inv for d in graph[v]):
                inv.add(v)
                led.count("compare")
                changed = True
    return inv


def verdicts(man, led):
    c = coords(man)
    out = {}
    for a, b, kind in (("A", "B", "simultaneous"), ("E0", "T", "order"), ("T", "E1", "order"), ("E0", "E1", "order")):
        frames = [f for f in ("S", "S1", "S2") if "%s@%s" % (a, f) in c and "%s@%s" % (b, f) in c]
        vs = []
        for f in frames:
            led.count("law")
            ta, tb = c["%s@%s" % (a, f)][0], c["%s@%s" % (b, f)][0]
            vs.append(("yes" if ta == tb else "no") if kind == "simultaneous" else ("before" if ta < tb else "after" if ta > tb else "same-time"))
        out["%s|%s|%s" % (a, b, kind)] = (frames, vs)
    return out


# ------------------------------------------------------------ the answers to the items, from the reached sets of a method

def answer_items(man, reached_inh, reached_lin, inv_of, q2, q4, led):
    """reached_*: value -> set of frames (conventions without the marker); inv_of: value -> bool; q4: key -> answer."""
    items = man["items"]
    out = {"Q1": {}, "Q2": q2, "Q3": {}, "Q4": q4, "Q5": {}, "Q6": {}}
    for k in items["Q1"]:
        a, b = k.split("|")
        led.count("compare")
        out["Q1"][k] = "allowed" if reached_inh[a] == reached_inh[b] else "refused"
    for k in items["Q3"]:
        a, b = k.split("|")
        led.count("compare")
        out["Q3"][k] = "allowed" if (reached_inh[a] == reached_inh[b] or (inv_of[a] and inv_of[b])) else "refused"
    for v in items["Q5"]:
        out["Q5"][v] = sorted(reached_lin[v])
    for conv in items["Q6"]:
        led.count("search")
        out["Q6"][conv] = sorted(v for v in reached_lin if conv in reached_lin[v])
    return out


def score(man, got):
    right, wrong = {}, {}
    for q, ref in man["items"].items():
        r, w = 0, []
        for k, want in ref.items():
            have = got[q].get(k)
            want = want["answer"] if q == "Q4" else want
            if have == want:
                r += 1
            else:
                w.append(k)
        right[q], wrong[q] = r, w
    return right, wrong


# ------------------------------------------------------------ baseline 1: SQLite with a recursive query

RECURSIVE = """WITH RECURSIVE r(n) AS (SELECT dst FROM edge WHERE src = ? UNION SELECT e.dst FROM edge e JOIN r ON e.src = r.n)
SELECT r.n FROM r JOIN node ON node.id = r.n WHERE node.kind = 'convention'"""


def sql_method(man, inv, led):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE node(id TEXT PRIMARY KEY, kind TEXT, invariant INTEGER)")
        db.execute("CREATE TABLE edge(src TEXT, dst TEXT)")
        db.execute("CREATE TABLE verdict(pair TEXT, frame TEXT, verdict TEXT)")
        reached = {}
        for gname in ("inheritance_graph", "lineage_graph"):
            db.execute("DELETE FROM node")
            db.execute("DELETE FROM edge")
            g = man[gname]
            for c in man["conventions"]:
                db.execute("INSERT INTO node VALUES (?, 'convention', 0)", (c,))
            for v, deps in g.items():
                db.execute("INSERT INTO node VALUES (?, 'value', ?)", (v, int(v in inv)))
                led.count("encode")
                for d in deps:
                    db.execute("INSERT INTO edge VALUES (?, ?)", (v, d))
                    led.count("encode")
            reached[gname] = {}
            for v in g:
                reached[gname][v] = {r[0] for r in db.execute(RECURSIVE, (v,))}
                led.count("search")
        q4 = {}
        for key, (frames, vs) in verdicts(man, led).items():
            db.execute("DELETE FROM verdict")
            for f, v in zip(frames, vs):
                db.execute("INSERT INTO verdict VALUES (?, ?, ?)", (key, f, v))
                led.count("encode")
            distinct, n = db.execute("SELECT COUNT(DISTINCT verdict), COUNT(*) FROM verdict").fetchone()
            led.count("search")
            q4[key] = "one-frame" if n == 1 else ("same" if distinct == 1 else "depends")
        inv_of = {v: bool(db.execute("SELECT invariant FROM node WHERE id = ?", (v,)).fetchone()[0]) for v in man["inheritance_graph"]}
    finally:
        db.close()
    return reached["inheritance_graph"], reached["lineage_graph"], inv_of, q4


# ------------------------------------------------------------ baseline 2: a script with a depth-first search

def script_method(man, inv, led):
    convs = set(man["conventions"])

    def reach_of(g, v):
        seen, found, stack = set(), set(), list(g[v])
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            if n in convs:
                found.add(n)
            else:
                stack += g[n]
        led.count("search")
        return found
    ri = {v: reach_of(man["inheritance_graph"], v) for v in man["inheritance_graph"]}
    rl = {v: reach_of(man["lineage_graph"], v) for v in man["lineage_graph"]}
    led.count("encode", len(ri) + len(rl))
    q4 = {}
    for key, (frames, vs) in verdicts(man, led).items():
        led.count("search")
        q4[key] = "one-frame" if len(vs) == 1 else ("same" if len(set(vs)) == 1 else "depends")
    return ri, rl, {v: v in inv for v in ri}, q4


# ------------------------------------------------------------ the core: one program per value (and per pair), the C and the assembly backend

def core_graphs(man, inv):
    """The graphs the core is given: an invariant value has a marker among its dependences (fan-out three at most)."""
    out = {}
    for gname in ("inheritance_graph", "lineage_graph"):
        out[gname] = {v: list(deps) + (["INV"] if v in inv else []) for v, deps in man[gname].items()}
    return out


def verdict_program(vs):
    kinds = sorted(set(vs))
    reg = {k: "r%d" % (i + 1) for i, k in enumerate(kinds)}
    lines = ["NEW %s" % reg[k] for k in kinds] + ["NEW r4"] + ["SET r4 %d %s" % (i, reg[v]) for i, v in enumerate(vs)]
    lines += ["NEW r5", "NEW r6", "GET r7 r4 0", "GET r8 r4 1", "GET r9 r4 2", "JEQ r8 r0 one", "JEQ r7 r8 eq01", "JMP dep",
              "eq01: JEQ r9 r0 same", "JEQ r9 r7 same", "dep: SET r5 0 r6", "HALT", "same: SET r5 1 r6", "HALT", "one: SET r5 2 r6", "HALT"]
    return "\n".join(lines) + "\n"


def core_method(man, inv, led, kind="loop"):
    """Returns (reached_inh, reached_lin, inv_of, q4, run_facts). KIND: loop (the loop and the visited mark), depth3, direct."""
    q2 = _load("q0002_q0033", "analysis", "q0002", "run.py")
    cg = core_graphs(man, inv)
    jobs, meta = [], {}
    for gname in ("inheritance_graph", "lineage_graph"):
        for v in cg[gname]:
            if kind == "loop":
                text, res = reach.reach_program(cg[gname], CONVS, v)
            else:
                text, res = reach.unrolled_program(cg[gname], CONVS, v, 3 if kind == "depth3" else 1)
            name = "%s/%s" % (gname[:3], v)
            led.count("search", len(reach._plan(cg[gname], CONVS, v)[0]))          # the host chooses the part of the graph the program builds
            jobs.append((name, asm.assemble(text)))
            meta[name] = (text, res)
            led.count("encode", len(text.splitlines()))
    vers = verdicts(man, led)
    for key, (frames, vs) in vers.items():
        text = verdict_program(vs)
        jobs.append(("q4/" + key, asm.assemble(text)))
        meta["q4/" + key] = (text, None)
        led.count("encode", len(text.splitlines()))
    with tempfile.TemporaryDirectory() as tmp:
        exe = q2.build_driver(tmp)
        done = q2.run_driver(exe, jobs)
    reached = {"inh": {}, "lin": {}}
    inv_marks, q4, runs, readers = {}, {}, {}, set()
    for (name, ins), r in zip(jobs, done):
        c = r["c"]
        text, res = meta[name]
        if q2.STATUS[c["status"]] != "HALTED":
            runs[name] = {"status": q2.STATUS[c["status"]], "error": q2.ERROR[c["error"]]}
            continue
        state = {"regs": c["regs"], "relations": c["relations"]}
        led.count("decode")
        runs[name] = {"instructions": len(ins), "executed": c["executed"], "entities": c["entity_count"], "backends_equal": r["backends_equal"]}
        if name.startswith("q4/"):
            marks = state["relations"][state["regs"][5] - 1]
            q4[name[3:]] = ["depends", "same", "one-frame"][[i for i in range(3) if marks[i]][0]]
            continue
        got = reach.decode(state, CONVS, res)
        g, v = name.split("/", 1)
        reached[g][v] = {x for x in got if x != "INV"}
        if g == "inh":
            inv_marks[v] = "INV" in got
        if kind == "loop":
            readers.add(text[text.index("enter:"):].replace(res[0], "RES1").replace(res[1], "RES2"))
    facts = {"runs": runs, "opcodes_beyond_the_six": sum(1 for _, ins in jobs for i in ins if i[0] not in (1, 2, 3, 4, 5, 6)),
             "same_reader_text_for_every_value": len(readers) == 1 if kind == "loop" else None}
    return reached["inh"], reached["lin"], inv_marks, q4, facts


# ------------------------------------------------------------ the run and the comparison with the prediction

def run(with_core=True):
    man = manifest()
    led = {m: HW.HostLedger() for m in ("SQL-recursive", "script", "core-dfs", "core-depth3", "direct-only")}
    inv = invariants(man, led["SQL-recursive"])
    invariants(man, led["script"])
    q2 = {"sOutS|sOutS1": None, "sBackS|sBackS2": None, "T@S|T@S1": None}
    c = coords(man)
    for key in q2:
        a, b = key.split("|")
        led["SQL-recursive"].count("compare")
        q2[key] = (interval2(c, "E0@S", "T@S") == interval2(c, "E0@S1", "T@S1")) if key == "sOutS|sOutS1" else \
                  (interval2(c, "T@S", "E1@S") == interval2(c, "T@S2", "E1@S2")) if key == "sBackS|sBackS2" else (c["T@S"] == c["T@S1"])
    results, wrongs, facts = {}, {}, {}
    methods = {"SQL-recursive": lambda l: sql_method(man, inv, l), "script": lambda l: script_method(man, inv, l)}
    if with_core:
        methods["core-dfs"] = lambda l: core_method(man, inv, l, "loop")
        methods["core-depth3"] = lambda l: core_method(man, inv, l, "depth3")
        methods["direct-only"] = lambda l: core_method(man, inv, l, "direct")
    for m, fn in methods.items():
        out = fn(led[m])
        ri, rl, inv_of, q4 = out[:4]
        if len(out) == 5:
            facts[m] = out[4]
        got = answer_items(man, {v: set(s) & set(FRAMES) for v, s in ri.items()}, {v: set(s) & set(FRAMES) for v, s in rl.items()}, inv_of, q2, q4, led[m])
        results[m], wrongs[m] = score(man, got)
    return {"right": results, "wrong": wrongs, "core": facts or None, "host_work": {m: led[m].as_dict() for m in methods}, "item_count": man["item_count"]}


def compare(res, man):
    exp, checks = man["expected_right"], []

    def chk(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})
    for m, want in exp.items():
        if m in res["right"]:
            for q, n in want.items():
                chk("%s on %s: items right" % (m, q), n, res["right"][m][q])
    p = man["predicted"]
    if res["core"]:
        loop = res["core"]["core-dfs"]
        chk("no operation beyond the six", p["opcodes_beyond_the_six"], max(f["opcodes_beyond_the_six"] for f in res["core"].values()))
        runs = [r for r in loop["runs"].values()]
        chk("every program halted", True, all("instructions" in r for r in runs))
        chk("backends equal on every program", True, all(r.get("backends_equal") for r in runs))
        chk("entities per program at most", True, max(r.get("entities", 0) for r in runs) <= p["entities_per_query_program_at_most"])
        chk("instructions per program within", True, all(p["instructions_per_query_program"][0] <= r.get("instructions", 0) <= p["instructions_per_query_program"][1] for r in runs))
        chk("one reader text for every value", True, loop["same_reader_text_for_every_value"])
        total = lambda m: sum(res["host_work"][m].values()) if isinstance(res["host_work"][m], dict) and "total" not in res["host_work"][m] else res["host_work"][m]["total"]
        chk("core host work at least ten times each baseline", p["host_work_of_the_core_at_least_ten_times_each_baseline"],
            all(total("core-dfs") >= 10 * total(b) for b in ("SQL-recursive", "script")))
    for q in man["items"]:
        best = max(res["right"]["SQL-recursive"][q], res["right"]["script"][q])
        chk("verdict on %s" % q, p["verdict_on_each_question"][q], "nothing gained" if best == man["totals"][q] else "gain on %s" % q)
    return checks


def main():
    man = manifest()
    with_core = can_run_core()
    if not with_core:
        print("the core cannot run here (needs Linux x86-64 and gcc); the baselines only, and nothing is written")
    res = run(with_core)
    checks = compare(res, man)
    for c in checks:
        print(("ok  " if c["ok"] else "DIFF"), c["check"], "- expected", c["expected"], "observed", c["observed"])
    print("right per question", json.dumps(res["right"]))
    res["comparison_with_the_prediction"] = checks
    res["all_as_predicted"] = all(c["ok"] for c in checks)
    if with_core:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=1, sort_keys=True)
            f.write("\n")
        print("wrote", OUT)
    sys.exit(0 if res["all_as_predicted"] else 1)


if __name__ == "__main__":
    main()
