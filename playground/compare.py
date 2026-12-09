#!/usr/bin/env python3
"""Size of a description: a .rel program against baselines written for the same case.

    python playground/compare.py playground/examples/tuple

Reads NAME.rel and every NAME.*.txt beside it (python, sql, prose ...). Prints lines, whitespace tokens,
characters and, for the .rel, bytes of bytecode. Comments are not counted. This measures how long the
description is, not whether it is better: a short text that needs a library or a host to give it meaning
is not shorter in the sense that matters here (see HYPOTHESIS.md, part 2: host work is to be counted).
"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asm


def strip_rel(text):
    return "\n".join(l.split(";", 1)[0].strip() for l in text.splitlines() if l.split(";", 1)[0].strip())


def row(name, body, extra=""):
    lines = [l for l in body.splitlines() if l.strip()]
    print("%-22s %5d lines %5d tokens %6d chars %s" % (name, len(lines), len(body.split()), len(body), extra))


def main(stem):
    rel = open(stem + ".rel", encoding="utf-8").read()
    blob = asm.to_bytes(asm.assemble(rel))
    row(os.path.basename(stem) + ".rel", strip_rel(rel), "%d bytes bytecode" % len(blob))
    for p in sorted(glob.glob(stem + ".*.txt")):
        row(os.path.basename(p), open(p, encoding="utf-8").read().strip())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
