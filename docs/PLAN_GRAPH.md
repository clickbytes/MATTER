# Plan graph after the review of 2026-12-07

Hand-written, not generated. `docs/PLAN.md` is the generated graph of the questions; this file is the plan of work that came out of
the second full review (2026-12-07): phases, their steps, the branches each result opens, and who decides. A step marked
**author** waits for the author; every other step can be done under D-0005. A step marked **version** changes what a reader is
given and is an iteration with its own version; a step marked **tooling** takes no number.

## The review, in short

What stands: 23 iterations, 60 claims (38 checked, 6 derived, 1 refuted, 1 withdrawn), the four states of knowledge kept apart on the
core (C-0010, C-0011), quantities with dimension, unit and frame (C-0025 to C-0027), a step kept apart from an observation (C-0016 to
C-0018), two controls of part 3 that state their loss (C-0028 to C-0030, C-0037 to C-0039), and the finding that the capacity limits
were the routines' and not the core's (C-0049 refuted, C-0052 to C-0057).

What is missing or stale:

1. **Criterion 4 (emptiness) was never assessed**, though it was due "after three further iterations".
2. **No baseline.** No case was also done in SQL with NULL, in a units library or in plain Python, so nothing says what the form adds.
3. **No definition adopted.** `docs/SEMANTICS.md` already defines a fact as a reified tuple (predicate, arguments, context, evidence),
   but it is "proposed, not implemented": every case invented its own encoding (tuples, marker, tree, cuts, sign blocks, unary and bit
   chains). Parts 1 and 2 speak of one form; there is none.
4. **Part 1 is tested in part.** Provenance, conditions, a closed-world declaration, uncertainty and intervals, and the recomputation
   of a derived fact when an assumption is withdrawn (all required by SEMANTICS) were never run on the core.
5. **Host work is described, not counted**, although part 2 says it is "shown and counted".
6. **Part 3 has no case across scales.** Both controls reduce within one system. CTX-G of the benchmark protocol (GHZ phase pair,
   three-body parity: equal marginals, different joint states) was never run, nor CTX-A.
7. **The hydrogen thread (0.18 to 0.23) became arithmetic engineering**; its formulas are from memory with no source record.
8. **Every source is secondary**; whether the T-0006 texts are openly available was never checked.
9. **Q-0009 cannot be answered whole without complex amplitudes**, and Q-0010 and Q-0011 are blocked behind it: a deadlock unless
   Q-0009's closure is redefined or the ledger (T-0004 option 2) is chosen.
10. **Stale reader text**: the manuscript abstract says "Nothing has been tested yet"; "What remains" in HYPOTHESIS.md is history.
11. **Fragile analysis code**: q0022 imports q0020, q0018, q0004 and q0002 by path; no shared, versioned library.
12. **Process**: my errors of this session (the 0.21 attribution, a ledger error in 0.23, five red release runs, a stale statement
    kept for two versions) are recorded; instruction counts stopped being predicted after 0.18.

## Graph

```mermaid
flowchart TD
  classDef author fill:#fde2e2,stroke:#c0392b
  classDef version fill:#e8f0fe,stroke:#3367d6
  classDef tooling fill:#eeeeee,stroke:#777777
  classDef branch fill:#fff3bf,stroke:#c9a400

  subgraph A["A. Hygiene (no decision needed)"]
    A1["A1 v0.24: abstract, What remains pruned,<br/>T-0003 closed as moot"]:::version
    A2["A2 analysis/lib: one versioned library of routines;<br/>every saved result regenerates byte-identical"]:::tooling
    A3["A3 host-work counter in every run<br/>(chains written, values decoded, laws applied)"]:::tooling
    A4["A4 look for open-access full texts of T-0006"]:::version
    A4y{"found?"}:::branch
    A4a["A4a read, set reading_level primary,<br/>recheck C-0019..C-0021, C-0034..C-0036"]:::version
    A4n["A4n T-0006 stays blocked (access)"]:::author
    A5["A5 source records for hydrogen and two spins;<br/>compare C-0044, C-0059, C-0033"]:::version
    A4 --> A4y
    A4y -->|yes| A4a
    A4y -->|no| A4n
  end

  subgraph C["C. Is the direction empty? (criterion 4)"]
    C1["C1 list every claim sharper than the formulation"]:::version
    D1["D1 baselines, prediction first: the same cases in sqlite NULL,<br/>plain Python units, Python sets of worlds"]:::version
    D2["D2 measure what each makes explicit:<br/>states kept apart, errors refused, loss stated"]:::version
    C2{"form adds something<br/>no baseline does?"}:::branch
    C3a["C3a record it: part sharpened"]:::version
    C3b["C3b author: narrow a part or stop"]:::author
    C1 --> C2
    D1 --> D2 --> C2
    C2 -->|yes| C3a
    C2 -->|no| C3b
  end

  subgraph B["B. Decisions"]
    B1{"B1 T-0004: what the core is for"}:::author
    B2["B2 T-0005: where the processor work lives"]:::author
    B4["B4 licence, branch protection, dispatch secret"]:::author
  end

  subgraph E["E. One form (SEMANTICS made real)"]
    E1["E1 decision: a fact = one entity,<br/>labels: relation, context, state, provenance"]:::author
    E2["E2 re-encode Q-0005: the 120 states classify as before"]:::version
    E3["E3 re-encode Q-0006 and Q-0007:<br/>units and frames; step vs observation by provenance"]:::version
    E4["E4 re-encode Q-0012: null kept apart"]:::version
    E5{"one form carries all four?"}:::branch
    E5y["E5y claim: one form, with its cost per fact"]:::version
    E5n["E5n part 2 narrowed for the case that needs more"]:::author
    E6["E6 untested part 1: provenance, conditions,<br/>closed world, intervals, retraction"]:::version
    E1 --> E2 --> E3 --> E4 --> E5
    E5 -->|yes| E5y --> E6
    E5 -->|no| E5n
  end

  subgraph F["F. Is the core decoration? (ledger)"]
    F1["F1 the record of a module call:<br/>inputs, outputs, unit, error, host work"]:::version
    F2["F2 cases: wrong unit, unknown as zero,<br/>two sources that contradict; module alone as baseline"]:::version
    F3{"the ledger catches what<br/>the module alone does not?"}:::branch
    F3y["F3y claim: the core is not decoration"]:::version
    F3n["F3n author: part 2 is decoration, narrow or drop"]:::author
    F1 --> F2 --> F3
    F3 -->|yes| F3y
    F3 -->|no| F3n
  end

  subgraph G["G. Part 3 across scales"]
    G1["G1 CTX-G: GHZ phase pair, three-body parity:<br/>equal marginals, different states, loss stated"]:::version
    G2["G2 Q-0009 closed in ledger mode:<br/>amplitudes by a module, moments against a source"]:::version
    G3["G3 Q-0010: atom to molecule (H2+),<br/>Born-Oppenheimer, what it keeps and loses"]:::version
    G4{"loss stated across scales?"}:::branch
    G4y["G4y part 3 supported across one pair of scales"]:::version
    G4n["G4n against part 3: narrow"]:::author
    G5["G5 Q-0011: below the atom?"]:::author
    G2 --> G3 --> G4
    G4 -->|yes| G4y --> G5
    G4 -->|no| G4n
  end

  A1 --> C1
  A2 --> A3 --> D1
  A5 --> G2
  C3a --> B1
  C3b --> B1
  B1 -->|"option 2: ledger"| E1
  B1 -->|"option 1: calculator"| E1
  B1 -->|"option 3: larger backend"| E1
  E5y --> F1
  F3y --> G2
  E5y --> G1
  B2 -.-> G3
  H["H. consolidation every third iteration"]:::version
  E6 -.-> H
  G1 -.-> H
```

## Done since this was written

- A1 in 0.24.0 (with the first branch of the emptiness audit, C1: Q-0023, C-0061, C-0062).
- A2 in part, as tooling: `analysis/lib/routines.py` is one versioned door with pinned hashes; the chain of imports between the old runs is not moved, because moving a definition moves the flags that the tests set and risks the saved results.
- A4 in 0.25.0 (three of the four T-0006 texts found open and read) and A5 in 0.26.0 (the hydrogen and two-spin formulas compared with an open source, C-0065); Belnap 1977 stays unread.
- C and D in 0.27.0: the baselines were run on three cases (Q-0024, C-0066 to C-0069): nothing is gained on them, which is the `no` branch of C2, so the author's decision (now T-0008, with B1) comes before E, F and G; the rest of the graph below is **paused** until it is taken.
- A3, the counter itself: `analysis/lib/hostwork.py`; it is used from the next run on, and the earlier runs are not rewritten.

## The steps, with what each needs and what ends it

| Step | Kind | Needs | Ends when | Branches |
| --- | --- | --- | --- | --- |
| A1 | version 0.24 | nothing | abstract and What remains are true of 0.23; T-0003 closed with a line | none |
| A2 | tooling | nothing | `analysis/lib/` holds Prog, sums, products, bit chains; all `results/*.json` regenerate identical | if a result changes: report first, then decide |
| A3 | tooling | A2 | every new result carries a host-work count | none |
| A4 | version | nothing | each T-0006 text found or not found, by a recorded search | found: A4a; not: stays with the author |
| A5 | version | nothing | a source record per formula; each compared, `statement_check` set | a formula that differs: its claim refuted |
| C1 | version | A1 | a list, each with why it is sharper than the statement | feeds C2 |
| D1, D2 | version | A3 | three cases in baselines, a measure fixed before the run | feeds C2 |
| C2 | branch | C1, D2 | the answer is written as a decision proposal | yes: C3a; no: the author narrows or stops |
| B1 | author | C2 | T-0004 decided | each option leads to E1 with a different backend |
| E1 | author | B1 | the form is a decision with `formulation: changed` | none |
| E2 to E4 | versions | E1 | the earlier results reproduced in the one form | E5 |
| E5 | branch | E2 to E4 | yes: one form with its cost; no: the case that needs more | no: part 2 narrowed |
| E6 | version | E5 yes | each untested item of part 1 run once | each item can refute part 1 for that item |
| F1 to F3 | versions | E5 yes, B1 option 2 | the ledger catches, or does not, what a module alone misses | no: part 2 is decoration |
| G1 | version | E5 yes | CTX-G run with its loss stated | can count against part 3 |
| G2, G3 | versions | A5, F3 yes, B2 | Q-0009 and Q-0010 answered | G4 |
| G5 | author | G4 yes | Q-0011 decided | none |

## Order recommended

1. A1, A2 and A4 at once (no decision). Then A3 and A5.
2. C1 with D1 and D2: the emptiness audit with baselines **before** any new construction, because it decides whether the rest is worth
   doing.
3. B1, informed by C2. Then E, F, G in that order.
4. Paused: further arithmetic on the core (K2b for levels 2 and 3, larger counts). They no longer bear on parts 1 to 3.
