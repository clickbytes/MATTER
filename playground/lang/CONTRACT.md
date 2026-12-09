# The contract every candidate language meets

A candidate is a directory `playground/lang/candidates/<name>/` with:

- `compiler.py`, a module with one function and one exception:

  ```python
  class LangError(Exception): ...          # a refusal; the message names the line of the source and the reason

  def compile(source: str) -> dict:        # never touches the core; pure text to text
      return {
          "rel": "...",                    # a program in the assembly of playground/asm.py (the six operations, its macros allowed)
          "outputs": {"name": [reg, label]},   # how an answer is read from the final state: register number 0..15 and a label 0..3,
                                               # or label None to read the register itself. A flag is SET when the value read is not null.
          "report": "...",                 # the expansion, for a person: which source line gave which instructions (nothing hidden)
      }
  ```

  Optional, for a computation of more than 32 entities in all: `"chunks": [{"rel": ..., "keep": [reg, ...]}, ...]` in place of `"rel"`;
  the harness runs them in order with `playground/chunks.py: compact(state, keep)` between them, and `outputs` is read after the last.

- `SYNTAX.md`: the whole language on one page (at most 120 lines), with one complete worked example. A program is written from this page alone.
- `test_compiler.py`: its own unit tests (`python -m unittest` from the candidate directory), including one refusal.

## Rules (the gate; a candidate that breaks one is out)

1. The output uses only NEW, GET, SET, COPY, JEQ, HALT (and the macros of `asm.py`, which expand to them). The core in `vendor/NOVA` is not touched.
2. No arithmetic and no number in the core but a chain of entities (D-0007). A count that a program needs is a chain or is left to the host.
3. Nothing made for one domain in the compiler (D-0009): words such as "frame" or "radiocarbon" belong in a program or a vocabulary, not in `compiler.py`.
4. A program that cannot fit (registers, labels above 3, more than 32 entities known at compile time) is refused with `LangError`, never compiled wrong.
5. `compile` is deterministic and uses only the Python standard library and `playground/asm.py`.
6. Null is register r0; a read from null gives null; SET into null fails in the core. A candidate must not rely on anything else.

## What a task is

`playground/lang/tasks/<id>.json`: `description` (what to compute, in words), `given` (the data: nodes, edges, atoms), `outputs` (the names of the flags
and what each means) and `expected` (name -> true/false), computed by `reference.py` independently of every candidate. A program for a task is one source
file; the harness compiles it, runs it on the core's C backend, reads the flags and compares them with `expected`.
