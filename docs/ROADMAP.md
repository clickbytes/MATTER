# Proposed roadmap and gates

> **Historical (2026-12-06, the first day).** This roadmap was proposed before D-0002 and the iterations 0.1 to 0.23. It is not the plan: the plan is `docs/PLAN.md`, generated from the records. Its 24 packages were never adopted.

Each of the 24 work packages below is a proposed equal-weight unit; progress = closed gates / 24 only after adoption. Maintain separate implementation and independent validation flags for each gate, neither inferred from the other. Initial state: all unassessed/unclosed; no numerical progress credit for documentation, upstream tests or visualisation. A completed negative experiment may close a research gate, with its outcome marked negative; a failed implementation acceptance is not a passed implementation. The gate registry and its denominator must be frozen by decision before reporting percentages. One iteration may address only one registered question. Approximately every third iteration consolidate. Queue may change by a recorded decision, not by retuning test conditions.

| ID | Package | Proposed exit evidence |
| --- | --- | --- |
| R01 | Foundation | Adopt bounded falsifiable statement, assumptions, source and cost policy |
| R02 | Literature and novelty | Primary source records; compare alternatives, record scope and gaps |
| R03 | Upstream boundary | Pin NOVA, inventory real C/ASM semantics, capacities and integration; verify gitlink |
| R04 | Relational encoding | Canonical ordered tuples and identity round-trip plus capacity failures |
| R05 | Context and partial knowledge | Explicit unknown/absence/zero/undefined/contradiction; finite oracle |
| R06 | Numerical semantics | Exact finite integers/rationals and complex pairs; errors/limits |
| R07 | Physical types | Units, dimensions, frame and applicability test suite |
| R08 | Constraint inference | Soundness/completeness finite cases; comparison with enumeration |
| R09 | Epistemic and physical transforms | Distinct semantics, snapshot writes, conflicts and time controls |
| R10 | Classical dynamics | Independent orbit/collision/constant-acceleration/invariant tests |
| R11 | Thermodynamics | Finite ensembles, energy/entropy and uncertainty benchmarks |
| R12 | Reduction and observables | Explicit coarse maps, collision proof and error/closure metric |
| R13 | Quantum states | Complex amplitude/density operators, probability and invariance checks |
| R14 | Correlations | Singlet/triplet, GHZ/parity, marginal ambiguity and joint observables |
| R15 | Compression | Compare exact, RDM, tensor or other declared methods at fixed error |
| R16 | Atom | Hydrogen and helium references with units, basis and uncertainty |
| R17 | Molecule | H2+ and H2 formation/dissociation benchmark and environmental limits |
| R18 | Nuclear | Few-body nuclei benchmark, effective interaction and matching limits |
| R19 | Hadronic | Gauge/scale-aware published observables and bounded QCD interface |
| R20 | Multiscale | Cross-regime state and observable transfer, quantified information loss |
| R21 | Predictive benchmark | Independent frozen holdout and comparison against standard methods |
| R22 | Native cost and limits | Measure full package and execution, memory, capacity; no hidden host work |
| R23 | Integration | Versioned headless state/observable contract; interop with downstream projects, no UI |
| R24 | Review and synthesis | Reproducible manuscript, adverse results, external review, next decision |

Recommended first technical queue after formulation: upstream audit and finite tuple encoding; finite partial-world inference; typed quantity tests; snapshot evolution vs observation; reduction counterexamples; spin controls. Keep the 15-case NOVA confirmatory pilot independent. Do not rush to nuclei or QCD. UI is a downstream overlay outside this roadmap until the author separately approves it.
