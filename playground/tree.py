#!/usr/bin/env python3
"""Run the tree of the playground, from the easy nodes to the hard ones, and print one table.

    python playground/tree.py                 every node (needs Linux x86-64 and gcc; on Windows it calls itself through WSL)
    python playground/tree.py --only 3.4,6.1  chosen nodes
    python playground/tree.py --list          the nodes and their expected outcome, without running anything

Each node says what it measured, with what rule the outcome was decided, what the baseline gave, and what the host did (the ledger of
analysis/lib/hostwork.py). The predictions were written and locked before the first run (predictions.json, predict.py). The result goes to
playground/results/tree.json. Nothing here is a claim record and nothing is written outside playground/.
"""
import json, os, subprocess, sys, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
LEVELS = ["n0", "n1", "n2", "n3", "n4", "n5", "n6", "n7"]


def registry():
    import importlib
    nodes = {}
    for m in LEVELS:
        nodes.update(importlib.import_module("nodes." + m).NODES)
    return dict(sorted(nodes.items(), key=lambda kv: [int(x) for x in kv[0].split(".")]))


def main(argv):
    import predict
    pred = json.load(open(os.path.join(HERE, "predictions.json")))["nodes"]
    nodes = registry()
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else list(nodes)
    if "--list" in argv:
        for k in nodes:
            print("%-4s expects %-16s %s" % (k, pred.get(k, {}).get("expect", "-"), pred.get(k, {}).get("why", "")))
        return 0
    if os.name == "nt":
        return subprocess.run(["wsl", "-d", "Ubuntu-24.04", "--cd", ROOT, "-e", "python3", "playground/tree.py"] + argv[1:]).returncode
    import core
    results = {}
    with core.Core() as c:
        for k in only:
            try:
                results[k] = nodes[k](c, results) if nodes[k].__code__.co_argcount > 1 else nodes[k](c)
            except Exception as e:           # a node that fails is reported, not hidden
                results[k] = {"title": nodes[k].__doc__ or k, "outcome": "error", "agree": False, "host": None,
                              "notes": "".join(traceback.format_exception_only(type(e), e)).strip()}
                traceback.print_exc()
    print("predictions: %s\n" % predict.status())
    print("%-4s %-16s %-16s %-3s %-5s %s" % ("node", "outcome", "predicted", "ok", "host", "what"))
    wrong = 0
    for k, r in results.items():
        exp = pred.get(k, {}).get("expect")
        ok = "-" if exp is None or r["outcome"] in ("info", "error") else ("yes" if exp == r["outcome"] else "NO")
        wrong += ok == "NO"
        h = r["host"]["total"] if r.get("host") else "-"
        print("%-4s %-16s %-16s %-3s %-5s %s" % (k, r["outcome"], exp or "-", ok, h, r["title"][:80]))
    print("\npredictions wrong: %d of %d" % (wrong, sum(1 for r in results.values() if r["outcome"] not in ("info", "error"))))
    tally = {}
    for r in results.values():
        tally[r["outcome"]] = tally.get(r["outcome"], 0) + 1
    print("outcomes:", ", ".join("%s %d" % kv for kv in sorted(tally.items())))
    host_rows = {k: r["host"] for k, r in results.items() if r.get("host")}
    if host_rows:
        print("\nhost work by node (operations of the host, not of the core; 7.3):")
        for k, h in host_rows.items():
            print("  %-4s %s" % (k, ", ".join("%s %d" % (a, b) for a, b in h.items() if b)))
        print("  all  total %d" % sum(h["total"] for h in host_rows.values()))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "tree.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"predictions": predict.status(), "nodes": results, "core_seconds": c.seconds}, f, indent=1, sort_keys=True)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
