#!/usr/bin/env python3
"""Run every candidate's programs on the core and write results.json (the raw numbers of the tournament). See RULE.md.

    python playground/lang/harness.py [--only k2,k3]
"""
import importlib.util, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import chunks, runner  # noqa: E402

SIZES = (4, 8, 16, 24, 40, 80, 160)
SCALE_EXPECTED = {"reach": {"first_on_C": True, "first_on_D": False}, "list": {"differ_last2": True, "differ_0": False}}


def tasks():
    out = {}
    for f in sorted(os.listdir(os.path.join(HERE, "tasks"))):
        if f.endswith(".json"):
            with open(os.path.join(HERE, "tasks", f), encoding="utf-8") as fh:
                t = json.load(fh)
            out[t["id"]] = t
    return out


def one(comp, source, expected, core, comment):
    rec = {"tokens": runner.tokens(source, comment), "lines": runner.lines(source, comment)}
    t0 = time.perf_counter()
    try:
        compiled = comp.compile(source)
    except comp.LangError as e:
        return dict(rec, outcome="refused", detail=str(e)[:200])
    except Exception as e:                                   # a crash of the compiler is a failure of the candidate, not a refusal
        return dict(rec, outcome="compiler_crash", detail="%s: %s" % (type(e).__name__, str(e)[:200]))
    rec["compile_ms"] = round((time.perf_counter() - t0) * 1e3, 2)
    try:
        run = runner.run(compiled, core)
    except Exception as e:
        return dict(rec, outcome="bad_output", detail="%s: %s" % (type(e).__name__, str(e)[:200]))
    rec.update({k: v for k, v in run.items() if k != "flags"})
    rec["has_report"] = bool(compiled.get("report"))
    if run["flags"] is None:
        return dict(rec, outcome="not_halted", detail=run["error"])
    missing = [k for k in expected if k not in run["flags"]]
    wrong = [k for k in expected if k in run["flags"] and run["flags"][k] != expected[k]]
    rec["outcome"] = "pass" if not missing and not wrong else "wrong"
    if missing or wrong:
        rec["detail"] = "missing %s; wrong %s" % (missing, wrong)
    return rec


def candidate(name, all_tasks, core):
    d = os.path.join(HERE, "candidates", name)
    with open(os.path.join(d, "meta.json")) as f:
        meta = json.load(f)
    comp = runner.load_compiler(name)
    res = {"meta": meta, "syntax_lines": sum(1 for _ in open(os.path.join(d, "SYNTAX.md"), encoding="utf-8")), "programs": {}, "expert": {}, "scale": {}}
    for kind in ("programs", "expert"):
        for tid, t in all_tasks.items():
            path = os.path.join(d, kind, tid + meta["ext"])
            if not os.path.exists(path):
                res[kind][tid] = {"outcome": "missing"}
                continue
            with open(path, encoding="utf-8") as f:
                res[kind][tid] = one(comp, f.read(), t["expected"], core, meta["comment"])
    sp = os.path.join(d, "expert", "scale.py")
    if os.path.exists(sp):
        spec = importlib.util.spec_from_file_location("scale_" + name, sp)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        for fam, exp in SCALE_EXPECTED.items():
            res["scale"][fam] = {}
            for n in SIZES:
                try:
                    src = m.source(fam, n)
                except Exception as e:
                    res["scale"][fam][str(n)] = {"outcome": "no_source", "detail": str(e)[:120]}
                    continue
                res["scale"][fam][str(n)] = one(comp, src, exp, core, meta["comment"])
            passed = [n for n in SIZES if res["scale"][fam][str(n)]["outcome"] == "pass"]
            res["scale"][fam]["largest_n"] = max(passed) if passed else 0
    return res


def main(argv):
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    all_tasks = tasks()
    names = sorted(n for n in os.listdir(os.path.join(HERE, "candidates")) if os.path.exists(os.path.join(HERE, "candidates", n, "meta.json")))
    out_path = os.path.join(HERE, "results.json")
    results = json.load(open(out_path)) if only and os.path.exists(out_path) else {}
    with chunks.Chunks() as core:
        for n in names:
            if only and n not in only:
                continue
            results[n] = candidate(n, all_tasks, core)
            r = results[n]
            print("%s: haiku pass %d, expert pass %d of %d; scale %s" % (n, sum(v["outcome"] == "pass" for v in r["programs"].values()),
                  sum(v["outcome"] == "pass" for v in r["expert"].values()), len(all_tasks), {f: v.get("largest_n") for f, v in r["scale"].items()}))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv)
