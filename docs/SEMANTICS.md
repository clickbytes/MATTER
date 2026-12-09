# Candidate semantic specification — REL-CTX

Status: proposed, not implemented. Separate mathematical meaning from syntax, encoding and execution. Candidate finite semantics first, then symbolic and numerical extensions.

## Core objects

Let U be a finite set of identities, T a set of semantic type descriptors, L relation labels, and V typed values. Facts are reified tuples (predicate, ordered arguments, context, evidence), optionally with a validity interval and uncertainty. Entity identity is not structural equality, and a relation with n arguments is not n independent binary facts. Encode a tuple by a dedicated relation entity with ordered argument cells or a linked list; type and metadata are relations. In ASM-002 a cell contains one identity or null; no physical scalar is a privileged primitive. Fix a serialization, canonicalization, and decoder. State graph is mutable at the execution level; logical observations are append-only and historical state versions are distinct.

Proposed representation layers:
- REL-VM: existing C17/x86-64 executor; fixed native capacity and bytecode.
- REL-STD: identities, equality, ordered tuples, integers/rationals, complex pairs, collections, typed quantities. No implementation is assumed.
- REL-CTX: facts, partial knowledge, constraints, inference, proof/dependency traces and transformations.
- REL-PHYS: physical schemas, laws, dimensions, frames, regimes and invariants.
- MATTER: physical models, observables and reduction maps.

Any compiler, adapter, host enumeration or solver is explicitly accounted for. A result computed by Python and inserted into a graph is not a native REL inference.

## Knowledge and truth

For a declared finite universe Omega, knowledge K denotes Omega_K = {s in Omega | s satisfies K}. A query returns its set of values on Omega_K or a sound enclosure. An observation intersects Omega_K with its constraint. If Omega_K is empty, the result is contradiction, not an arbitrary answer. A genuinely unknown field denotes multiple eligible values, not zero. Absence of a relation is not proof of negation (open-world policy); a closed-world predicate needs an explicit completeness declaration.

Distinguish:
- exact value (including zero), measured value and uncertainty, interval, distribution, symbolic expression;
- unknown but applicable, undefined/not applicable, explicitly absent, contradiction;
- derived, conditional, and asserted as provenance rather than value categories.
Represent a measurement's likelihood or interval according to the measurement model; do not treat all noisy observations as exact constraints. Record source, units, context/time, assumptions, parent facts and derivation. A derived fact must be reproducible and invalidate/recompute when its supporting assumptions change.

A solver is sound if each returned definite statement holds in every eligible state; exact finite queries additionally require completeness. For an approximation A(K), Omega_K must be contained in A(K). Do not require completeness of general infinite or nonlinear inference. Report unknown/timeout/budget separately from unsatisfiable and from false. Specify branch ordering and termination/resource bounds.

## Types and quantities

Quantity = (numeric representation, dimension vector, unit/scale, reference frame where relevant, uncertainty, regime). SI base dimensions and exact conversion ratios where appropriate; absolute temperature versus temperature difference; affine units; scalar/vector/tensor distinction; dimensionless quantities with different semantic types (angle, ratio, count). Start with exact rational arithmetic; round only under declared policy. A relation with velocity but no reference frame is incomplete. Unknown charge must never be treated as electrically neutral. Pressure may be inapplicable without a thermodynamic or stress-tensor definition.

For F = ma use the net force, inertial frame, constant nonrelativistic mass and nonzero mass for inverse acceleration. A constraint can be solved in either direction when sufficient premises exist; division by zero, multiple solutions and nonlinear root branches are explicit. A candidate law does not infer its own applicability from a name alone.

## Transformations and time

Physical state s, knowledge K, and machine execution state M are separate. A physical map U_dt takes physical states to states, a relation or a distribution; a measurement/inference update modifies K; M follows REL instructions. In general a measurement instrument can both change s and produce evidence for K. A deterministic physical evolution may induce a pushforward of a set or probability measure. Snapshot writes use a common pre-state, then commit atomically; specify conflicts, rollback and nondeterminism. Separate sequential composition, parallel composition and simultaneous update. Computational step count is not physical time.

## Hierarchy and information loss

Define reduction R_l, fine observables O, coarse prediction O_eff, domain D, error metric and resource budget. Compare O(s) to O_eff(R_l(s)). If R_l(s1)=R_l(s2) yet O(s1) != O(s2), no deterministic coarse decoder can be exact for both. With scalar absolute error, at least one error is >= |O(s1)-O(s2)|/2. This elementary bound is a proposed proof/control, not a discovery. Measure the error for each declared observable; never claim lossless recovery of arbitrary eliminated details. Check composability, conservation and domain restrictions. Higher-level laws may depend on history, environment and correlations.

## Quantum extension

State in a specified Hilbert space or density operator rho; hermiticity, positive semidefiniteness and unit trace. Pure state |psi> has norm one; amplitudes are complex, relative phase matters. Observables Tr(rho O); unitary or declared open-system channels; Born probabilities and instruments. Tensor products and reduced states are basis-aware and subject to identical-particle constraints. A reduced density matrix is not a classical set of possible values. Distinguish 1-RDM/2-RDM conventions, N-representability, gauge/phase invariance and fermionic antisymmetry. Encode finite exact cases first; numerical complex amplitudes with stated tolerance later. The finite ASM-002 machine cannot be assumed to have capacity for even small quantum states without explicit encoding and cost results.

No concrete grammar is frozen yet. Example notations in other files are design sketches, never executable code.

## Draft additions, 2026-12-09 (not adopted)

Written for I-0028 from `reviews/2026-12-09-lab-cases.md`. Each is a candidate for the core under the two-domain rule of D-0009 and is adopted only by a decision after its question is answered.

1. **Absent within a search scope** (Q-0027). A value marked as searched for, with the scope, the queries and the date, and not found. Distinct from unknown (not searched), absent (not mentioned) and a measured negative (a search designed to detect, with a stated sensitivity). Domains: origin-of-life work (claim 78 of fate-of-carbon), astrophysics (novelty `new` against `unknown`).
2. **Convention and invariance** (Q-0028). A value is `invariant`, depends on a convention `c`, or is `measured` at a reading level; a value derived from one that depends on `c` depends on `c`; a check across the values of `c` marks it `unstable` if the spread exceeds its stated error, and what depends on it `conditional`. Domains: physics (an end scale), radiocarbon dating (a reservoir offset).
3. **What a value is about** (Q-0030). The object a measurement was made on is part of the value's context, and is compared with the object the claim is about. Domains: radiocarbon on soil crusts (claim 12 of half-life-3); to find a second.
4. **Shared lineage** (Q-0029). Sources carry what they were built from; two agreeing sources with a shared ancestor are not two pieces of evidence. Domains: nuclear mass models (NICEIL), the lab's own repositories (submodule pins).
5. **Propagation of status** (kinds 9 and 10 of the review). A change of status of a value or an assumption passes along `assumes` to what rests on it. Domains: fits (FORMULA-OF-LIFE), assumptions across repositories (claim 1 of AVED).
