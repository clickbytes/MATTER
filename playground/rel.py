#!/usr/bin/env python3
"""Check and run a .rel program on the pinned core.

    python playground/rel.py FILE.rel            assemble, validate, run, print the final state
    python playground/rel.py FILE.rel --check    only assemble and validate (works on any OS, no core)
    python playground/rel.py FILE.rel --tree     also draw the final table as a tree (--mermaid for a graph)
    python playground/rel.py FILE.rel --bench N  run N copies in one driver process and report wall time

Running needs Linux x86-64 and gcc; on Windows the script calls itself through WSL.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import asm, core, view


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    path, flags = argv[1], [f for f in argv[2:] if f != "--no-header"]
    try:
        ins = asm.assemble(open(path, encoding="utf-8").read())
    except asm.AsmError as e:
        sys.exit("%s: %s" % (path, e))
    blob = asm.to_bytes(ins)
    if "--no-header" not in argv:
        print("%s: %d instructions, %d bytes of bytecode, syntax ok" % (path, len(ins), len(blob)))
    if "--check" in flags:
        return
    if os.name == "nt":
        rel = os.path.relpath(os.path.abspath(path), ROOT).replace("\\", "/")
        sys.exit(subprocess.run(["wsl", "-d", "Ubuntu-24.04", "--cd", ROOT, "-e", "python3", "playground/rel.py", rel] + flags + ["--no-header"]).returncode)
    copies = int(flags[flags.index("--bench") + 1]) if "--bench" in flags else 1
    with core.Core() as c:
        runs = c.run([("p%d" % i, blob) for i in range(copies)])
        secs = c.seconds
    r = runs[0]
    if not r["loaded"]:
        sys.exit("refused by the core's loader at instruction %d, field %s: %s" % (r["instruction"], r["field"], r["reason"]))
    s = r["c"]
    print("status %s, error %s, backends equal: %s" % (core.STATUS[s["status"]], core.ERROR[s["error"]], r["backends_equal"]))
    print("executed %d, entities %d, allocations %d, searches %d, relation writes %d" % (
        s["executed"], s["entity_count"], s["allocations"], s["searches"], s["relation_writes"]))
    print("registers", s["regs"])
    rows = s["relations"][:s["entity_count"]]
    for i, row in enumerate(rows):
        if any(row):
            print("entity %d: labels 0..3 -> %s" % (i + 1, row))
    if "--tree" in flags:
        print(view.text(rows))
    if "--mermaid" in flags:
        print(view.mermaid(rows))
    if copies > 1:
        print("bench: %d runs in %.4f s (%.1f us per run, includes both backends)" % (copies, secs, secs / copies * 1e6))


if __name__ == "__main__":
    main(sys.argv)
