# The rule of the tournament, fixed before any candidate compiler exists

Candidates: **K0** (hand-written assembly, the control), **K1** (names and schemas), **K2** (K1 with structured control and in-place macros),
**K3** (declarative: data, a vocabulary and queries), **K4** (a Python library of generators). Sixteen tasks (`tasks/`), thirteen from open issues.

For each candidate and task there are two programs: `programs/<task>.<ext>`, written by a small model (Haiku) in one attempt from `SYNTAX.md` and the
task page alone, and `expert/<task>.<ext>`, written by a mid-tier model that did not write the compiler. A program **passes** when it compiles, halts
on the core and every flag equals `expected`. A program that sets a flag as a constant without reading the data fails (review).

## The gate (criterion 4). A candidate that fails any line is out and is reported as out.

- every compiled program uses only the six operations (`opcodes_beyond_the_six` = 0 over all its programs); `vendor/NOVA` is unchanged;
- no arithmetic or number in the core but a chain (D-0007); nothing made for one domain in `compiler.py` (D-0009), checked by reading it;
- a program that cannot fit is refused with `LangError` (its own test shows one refusal); no program compiles to a wrong answer silently in review;
- `compile` gives a `report` of the expansion; the host's work is counted (lines of assembly emitted = `encode`, compaction = `search`).

## The four scored criteria. In each, candidates are ranked (1 is best; equal values share the better rank); a criterion's rank is the rank of the sum of its sub-ranks.

1. **Syntax.** (a) total tokens of the expert programs over the tasks every surviving candidate's expert passes (lower is better; `runner.tokens`);
   (b) tasks the Haiku program passes, of 16 (higher is better).
2. **Performance.** Over the same common tasks, expert programs: (a) instructions executed in all (lower); (b) instructions in the programs in all (lower).
   Wall time of a native run is reported and does not rank: it varies between runs.
3. **Use and scaling.** (a) tasks the expert program passes, of 16 (higher); (b) the largest n that passes in the two scale families (higher, summed):
   `reach` (a chain of n values, the last resting on a convention C, a second convention D unused; flags `first_on_C` true and `first_on_D` false) and
   `list` (two lists of n cells equal but at position n-2; flags `differ` true at that position, asked as `differ_last2`, and `differ_0` false), for n in
   4, 8, 16, 24, 40, 80, 160, the program given by the candidate's `expert/scale.py: source(family, n)`; above about 28 a single run cannot hold the data
   and only a candidate that cuts the work into chunks passes.
4. (the gate, above)
5. **Issues.** (a) issues, of 13, whose task the expert program passes (higher); (b) issues whose task the Haiku program passes (higher).

**The winner** is the surviving candidate with the lowest sum of the four ranks; a tie is broken by criterion 5, then 1. Every raw number is reported,
also where the winner loses. The result chooses a path for tooling; whether the language is part of the hypothesis's "form" is the author's decision.

## What this cannot show

The tasks are written by the project from its own issues, most are reachability over a small graph, and a syntax does not solve an issue: the count
is of tasks expressed and computed right, at what cost. One Haiku attempt per task is a noisy measure. A language that fits these tasks may fit others badly.
