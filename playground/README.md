# Playground

A small place to write programs for the six-instruction core, check their syntax, run them on the pinned core, and set them against
the same thing done by a plain method. It is tooling: no claim record, no version number, nothing here is a result of the programme
until a record says so. The assembler and the generators are host work and are not hidden in the numbers (`nodes/*` count them).

| file | what it does |
| --- | --- |
| `asm.py` | assembler and validator: `NEW GET SET COPY JEQ HALT`, labels, comments, macros `CHAIN` and `JMP`; errors with the line |
| `rel.py` | `python playground/rel.py FILE.rel [--check] [--tree] [--mermaid] [--bench N]` |
| `relc.py` | `python playground/relc.py FILE.rel [-o OUT] [--measure N]` or `--all DIR`: compiles a .rel to a stand-alone executable (.exe on Windows) that holds the bytecode and the core's C backend and runs natively, with no WSL; `OUT --json`, `OUT --bench N`. Needs gcc or clang. The assembly backend is Linux only and is not in it |
| `chunks.py` | `Chunks().run(program, state)` and `compact(state, keep=[registers])`: a run that starts from a given state, and a host step that keeps only what the kept registers reach and renumbers it. The core has no deallocation and 32 entities; this is how a computation of more than 32 entities in all is cut into chunks (counted as host work, kind `search`). Saving a state does not by itself give more room: it is the `compact` between chunks that does. Needs gcc or clang |
| `core.py`, `view.py`, `host.py` | the driver of the pinned core, a tree drawing of the final table, the host-work ledger |
| `gen.py` | programs too long to write by hand: closed-world step, parity of three bits, GHZ pair |
| `predict.py` | `lock` writes the date and hash of `predictions.json`; the runner says whether it changed after |
| `tree.py` | runs the tree of nodes 0.1 to 7.2 and prints one table; `--list`, `--only 3.4,6.1` |
| `report.py` | writes `TREE.md` from `results/tree.json` |
| `compare.py` | sizes of a `.rel` against baselines written beside it |

Running a program or the tree needs Linux x86-64 and gcc; on Windows the scripts call themselves through WSL (`Ubuntu-24.04`).
`--check` and `tests/test_playground.py` need nothing but Python.

**Order of work for a new node:** write its expected outcome in a new predictions file and lock it, then write the node, then run it.
A wrong prediction stays in the file and is reported in `TREE.md`.

## The language tournament

`lang/` holds a comparison of five ways to write programs for the core (hand-written assembly as the control, and four languages that compile to it), on sixteen tasks taken from the open issues, by a rule locked before any candidate existed. Start with [`lang/REPORT.md`](lang/REPORT.md) and [`lang/REVIEW.md`](lang/REVIEW.md); the rule is [`lang/RULE.md`](lang/RULE.md). `python playground/lang/harness.py` then `python playground/lang/score.py` reproduce the numbers; `tests/test_lang.py` checks them. Tooling: no claim rests on it.
