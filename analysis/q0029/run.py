#!/usr/bin/env python3
"""Q-0029: evidence counted twice through a shared lineage of sources (NICEIL). Two baselines (SQLite with a recursive query; a Datalog-style
fixpoint in plain Python), the core with the loop reader (playground/reach.py) and two controls (the reader of three levels; direct dependences),
on the 84 items of analysis/q0029/manifest.json, written before this file existed. Compared with the prediction; exit 1 if one differs.

Run on Linux x86-64 with gcc (WSL on Windows) for the core; without it the baselines run and nothing is written.
"""
import importlib.util
import json
import os
import platform
import shutil
import sqlite3
import sys
import tempfile
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0029.json")
sys.path.insert(0, os.path.join(ROOT, "playground"))
import asm  # noqa: E402
import reach  # noqa: E402


def _load(name, *rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HW = _load("hw_q0029", "analysis", "lib", "hostwork.py")


def can_run_core():
    return (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64") and shutil.which("gcc") is not None
            and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))


def manifest():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def answer_items(man, rests, led):
    """rests: source -> set of roots. The host's part, the same for every method."""
    out = {"Q1": {}, "Q3": {}, "Q4": {}}
    for k in man["items"]["Q1"]:
        a, b = k.split("|")
        led.count("compare")
        out["Q1"][k] = sorted(rests[a] & rests[b])
    for s in man["items"]["Q3"]:
        out["Q3"][s] = sorted(rests[s])
    for r in man["items"]["Q4"]:
        led.count("search")
        out["Q4"][r] = sorted(s for s in rests if r in rests[s])
    return out


def score(man, got):
    right, wrong = {}, {}
    for q, ref in man["items"].items():
        w = [k for k, want in ref.items() if got[q].get(k) != want]
        right[q], wrong[q] = len(ref) - len(w), w
    return right, wrong


# ------------------------------------------------------------ baseline 1: SQLite with a recursive query

RECURSIVE = """WITH RECURSIVE r(n) AS (SELECT dst FROM edge WHERE src = ? UNION SELECT e.dst FROM edge e JOIN r ON e.src = r.n)
SELECT r.n FROM r JOIN node ON node.id = r.n WHERE node.kind = 'root'"""
RECURSE = True


def sql_method(man, led):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE node(id TEXT PRIMARY KEY, kind TEXT)")
        db.execute("CREATE TABLE edge(src TEXT, dst TEXT)")
        for r in man["roots"]:
            db.execute("INSERT INTO node VALUES (?, 'root')", (r,))
            led.count("encode")
        for s, deps in man["sources"].items():
            db.execute("INSERT INTO node VALUES (?, 'source')", (s,))
            led.count("encode")
            for d in deps:
                db.execute("INSERT INTO edge VALUES (?, ?)", (s, d))
                led.count("encode")
        q = RECURSIVE if RECURSE else "SELECT e.dst FROM edge e JOIN node ON node.id = e.dst WHERE e.src = ? AND node.kind = 'root'"
        rests = {}
        for s in man["sources"]:
            rests[s] = {row[0] for row in db.execute(q, (s,))}
            led.count("search")
    finally:
        db.close()
    return rests


# ------------------------------------------------------------ baseline 2: a Datalog-style fixpoint (semi-naive), plain Python

def datalog_method(man, led):
    dep = {(s, d) for s, deps in man["sources"].items() for d in deps}
    root = set(man["roots"])
    led.count("encode", len(dep) + len(root))
    rests = {(x, r) for (x, r) in dep if r in root}          # rests(X,R) :- dep(X,R), root(R).
    delta = set(rests)
    while delta:                                              # rests(X,R) :- dep(X,Y), rests(Y,R).
        led.count("search")
        new = {(x, r) for (x, y) in dep for (y2, r) in delta if y == y2} - rests
        rests |= new
        delta = new
    out = {s: set() for s in man["sources"]}
    for x, r in rests:
        out[x].add(r)
    return out


# ------------------------------------------------------------ the core: one program per source, both backends

def core_method(man, led, kind="loop"):
    q2 = _load("q0002_q0029", "analysis", "q0002", "run.py")
    convs = list(man["roots"])
    graph = dict(man["sources"])
    for r in convs:
        graph.setdefault(r, [])
    jobs, meta = [], {}
    for s in man["sources"]:
        if kind == "loop":
            text, res = reach.reach_program(graph, convs, s)
        else:
            text, res = reach.unrolled_program(graph, convs, s, 3 if kind == "depth3" else 1)
        led.count("search", len(reach._plan(graph, convs, s)[0]))
        jobs.append((s, asm.assemble(text)))
        meta[s] = res
        led.count("encode", len(text.splitlines()))
    with tempfile.TemporaryDirectory() as tmp:
        exe = q2.build_driver(tmp)
        done = q2.run_driver(exe, jobs)
    rests, runs = {}, {}
    for (s, ins), r in zip(jobs, done):
        c = r["c"]
        if q2.STATUS[c["status"]] != "HALTED":
            runs[s] = {"status": q2.STATUS[c["status"]], "error": q2.ERROR[c["error"]]}
            rests[s] = set()
            continue
        led.count("decode")
        runs[s] = {"instructions": len(ins), "executed": c["executed"], "entities": c["entity_count"], "backends_equal": r["backends_equal"]}
        rests[s] = set(reach.decode({"regs": c["regs"], "relations": c["relations"]}, convs, meta[s]))
    facts = {"runs": runs, "opcodes_beyond_the_six": sum(1 for _, ins in jobs for i in ins if i[0] not in (1, 2, 3, 4, 5, 6))}
    return rests, facts


# ------------------------------------------------------------ the run and the comparison with the prediction

def run(with_core=True):
    man = manifest()
    names = ["SQL-recursive", "datalog"] + (["core-dfs", "core-depth3", "direct-only"] if with_core else [])
    led = {m: HW.HostLedger() for m in names}
    methods = {"SQL-recursive": lambda l: (sql_method(man, l), None), "datalog": lambda l: (datalog_method(man, l), None)}
    if with_core:
        methods["core-dfs"] = lambda l: core_method(man, l, "loop")
        methods["core-depth3"] = lambda l: core_method(man, l, "depth3")
        methods["direct-only"] = lambda l: core_method(man, l, "direct")
    right, wrong, facts = {}, {}, {}
    for m, fn in methods.items():
        rests, f = fn(led[m])
        if f:
            facts[m] = f
        right[m], wrong[m] = score(man, answer_items(man, rests, led[m]))
    return {"right": right, "wrong": wrong, "core": facts or None, "host_work": {m: led[m].as_dict() for m in methods}, "item_count": man["item_count"]}


def compare(res, man):
    checks = []

    def chk(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})
    for m, want in man["expected_right"].items():
        if m in res["right"]:
            for q, n in want.items():
                chk("%s on %s: items right" % (m, q), n, res["right"][m][q])
    p = man["predicted"]
    named = sum(1 for v in man["named_agreements"].values() if v["shared_roots"])
    chk("named agreements counted twice", p["the_named_agreements_counted_twice"], named)
    if res["core"]:
        runs = list(res["core"]["core-dfs"]["runs"].values())
        chk("no operation beyond the six", p["opcodes_beyond_the_six"], max(f["opcodes_beyond_the_six"] for f in res["core"].values()))
        chk("every program halted", True, all("instructions" in r for r in runs))
        chk("backends equal on every program", True, all(r.get("backends_equal") for r in runs))
        chk("entities per program at most", True, max(r.get("entities", 0) for r in runs) <= p["entities_per_query_program_at_most"])
        lo, hi = p["instructions_per_query_program"]
        chk("instructions per program within", True, all(lo <= r.get("instructions", 0) <= hi for r in runs))
        tot = {m: res["host_work"][m]["total"] for m in res["host_work"]}
        chk("core host work at least ten times each baseline", p["host_work_of_the_core_at_least_ten_times_each_baseline"],
            all(tot["core-dfs"] >= 10 * tot[b] for b in ("SQL-recursive", "datalog")))
    for q in man["items"]:
        best = max(res["right"]["SQL-recursive"][q], res["right"]["datalog"][q])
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
