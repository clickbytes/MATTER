# The review of the tournament, and what the result does and does not support

An independent reviewer (a model that wrote none of it, read-only) recomputed the score, fuzzed the compilers against its own oracles, mutated the data
inside sampled programs, and read the rule against the result. This file records its findings and the coordinator's reading. Nothing scored was changed
after the review: the rule, the tasks and the counter are those locked before any candidate existed (`LOCK.json`), and the defects found are listed, not repaired.

## What was found sound

- Every number of `results.json` and the ranks of `score.py` reproduce; `score.py` implements `RULE.md` (ties, sub-ranks, the tie-break).
- No compiler computes an answer on the host; no word made for one domain in any `compiler.py`; no operation beyond the six in any of 155 compiled programs;
  every expansion report states the true count of instructions.
- No program compiled silently to a wrong answer in random testing (K3: 250 reach and 250 meet graphs and 400 mixed programs; K2: 156 reach and 150 runs of
  a lineage macro; K4: 223 reach and 150 nested; K1: 288 programs), a refusal being counted as honest.

## The table before the gate was applied to the control

With K0 scored like the others (its numbers: 3,930 tokens, 16 small-model passes, 2,339 executed, 1,042 instructions, scale 24 + 8, 13 and 13 issues):

| candidate | 1 syntax | 2 performance | 3 use and scaling | 5 issues | sum |
| --- | --- | --- | --- | --- | --- |
| k3 | 1 | 3 | 2 | 1 | 7 |
| k0 | 3 | 1 | 2 | 1 | 7 |
| k1 | 5 | 2 | 2 | 1 | 10 |
| k2 | 2 | 4 | 2 | 2 | 10 |
| k4 | 4 | 3 | 1 | 3 | 11 |

## Findings

1. **The order of K0 and K3 is not robust (critical).** Under the locked rule they tie at a rank sum of 7 and K3 wins by the tie-break. The locked token
   counter splits punctuation (`==` is two tokens, `a.b` three) and drops K0's output directives as comments; with a count of words or of characters K0 wins
   6 to 7. Leaving out criterion 1 puts K0 first, leaving out criterion 2 puts K3 first.
2. **The K0 expert programs are fitted to the data (should fix).** They scan only the fields the task's data uses; an edge added on a new field is missed
   (three mutations gave wrong flags). The K0 programs written by the small model scan every field and cost about twice as much to run. With those costs K3
   leads 6 to 7. The experts of K1, K2, K3 and K4 followed added edges, with one honest refusal (K4, T50) and one silent miss in a small-model program (K4, X2).
3. **K0 does not meet the contract as written (should fix).** It has no tests of its own and refuses nothing that cannot fit. By the rule it is out;
   it is the control and not a path, so this changes the table and not the choice. `gate.json` records it and `REPORT.md` is computed with it.
4. **K2 can wipe a data field (should fix).** A reach whose mark label is a data field clears that field; the syntax page warns, the compiler does not refuse.
5. **K4's n = 160 is weaker than it looks (should fix in the reading).** In the reach family the core decides in every chunk. In the list family the host
   places the differing cell in the last chunk and pads the others, so most cells cannot change a flag: chunking works, and the test of it is generous.
6. **K4 cannot enforce that a flag comes from a read** (review only). None of its expert programs abuses this.
7. Nine of sixteen tasks are reachability or walks, which a built-in reach favours. Every expert passes 16 of 16 and 13 of 13 issues, so criteria 3 and 5
   discriminate only through the scale test and the small model's passes. One attempt by a small model per task is a noisy measure and left no transcript.

## The coordinator's prediction against the result

Wrong on the main point: I predicted K2 first; it is third or fourth. Wrong on the small model: I predicted about 4 passes of 16 in assembly; it passed 16.
Wrong on K3: I predicted 12 to 14 tasks expressible; it expressed 16. Right: K3 shortest, K0 cheapest to run, only a candidate with chunks passes n above 24.

## What the evidence supports

- **Shortest to write: K3**, by a wide margin under every counter tried (1,921 tokens against 3,121 for the next language).
- **Cheapest to run: hand-written assembly**, by about a factor of two; with general programs the factor is smaller.
- **Only K4 goes past 32 entities**, because only it cuts work into chunks; nothing about that is special to Python.
- **Names and schemas alone (K1) do not pay**: longer than assembly and no faster.
- **It does not support "K3 beats K0".** It supports: a declarative front end for what is written by people, the assembly kept as the target and as the
  baseline of cost, and chunking as a feature to carry over. Whether a language belongs to the hypothesis's "form" is the author's decision.

## Follow-ups (not done here)

Refuse in K2 a mark label that is a data field; give K0 its tests and a refusal by count of NEW; a list family whose differing position is not placed by the
host; a token counter fixed in advance per language family; chunks for K3; K3's queries compiled to sweeps as cheap as the hand-written ones.
