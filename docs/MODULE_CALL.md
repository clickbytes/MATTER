# The record of a module call (D-0007)

A draft of the fields that a call to a module outside the core leaves on the core. Not yet used by any analysis; the first iteration that calls a module fixes it.

| Field | Meaning |
|---|---|
| module | the program called, by path |
| script hash | sha256 of the program's content at the call |
| plan hash | the frozen plan or manifest the call belongs to, if any |
| inputs | each input with its value, unit and source |
| outputs | each output with its value, unit and error |
| cache key | sha256 of (script hash, inputs, plan hash); a cached output is reused only under the same key |
| date | the date of the call |
| host work | the counts of `analysis/lib/hostwork.py` for the call |

Why a hash and not a path alone: claim 12 of FORMULA-OF-LIFE lost the results file of a run because the working copy changed branch while it ran (`reviews/2026-12-09-lab-cases.md`, kind 7).
