# MATTER: the hypothesis

**Version:** 0.30.0

**Status:** a research programme, not a confirmed theory. Unpublished and not peer reviewed.

This file holds the current formulation and nothing else: no number that a record holds, no history. A change to the statement below is a decision (`decisions/`) with `formulation: changed`; the version that introduced it shows it in [VERSIONS.md](VERSIONS.md). A new result that leaves the statement unchanged is recorded without that field.

## Statement

The formulation is loose on purpose (D-0002). It gives the programme a direction, and the iterations are meant to narrow it; it is not yet a prediction with a threshold.

1. **Relations in context.** What is known about a system can be written as relations between things together with their context: the conditions under which each relation holds, its units and frame, how it is known and from where, and whether a value is unknown, absent, inapplicable or contradictory.
2. **One small core, used as a ledger.** Such descriptions can be stored by one small, fixed relational core that has no operation made for a particular domain. Numerical work is done by declared modules outside it, and every call is written to the core with its inputs, outputs, units and error, so that all work outside the core is shown and counted. A concept enters the core only when two independent domains need it (D-0007, D-0009).
3. **Across scales.** Descriptions of matter at different scales can be connected in that form by reductions that say which observables they keep and which they lose.

It does not say that any of this is new, that it is better or cheaper than existing tools, that it is universal, or that it is a physical theory. Which precise version of parts 1 to 3 is true, false or empty is what the first iterations are to find out.

## What is assumed

Inputs, not results. Each is a claim of type `assumption` and says what would end it.

- C-0001: the fixed core is the NOVA relational machine at one pinned revision, with the limits NOVA reports.
- C-0002: every scored case is finite, fixed before the candidate is run, and decided by a reference that shares no code with the candidate.

## What would refute it

Written 2026-12-06, before any result. Because the statement is loose, these end a part or force it to be narrowed; none is a threshold. A failure of correctness counts against a part. A failure caused only by the size of the core restricts the scope and is reported as a result.

1. **Against part 2.** A smallest case, ordered tuples of small arity written to the core and read back (Q-0002), cannot be done on the pinned core without work hidden outside it or a new instruction.
2. **Against part 1.** A case in which the form cannot keep apart two states of knowledge that an independent reference keeps apart, or in which it yields as definite something that is false in a state the reference admits.
3. **Against part 3.** A case where the loss under a reduction is known exactly, and no reduction can be written in the form that states that loss. The two-spin control drafted in [docs/BENCHMARK_PROTOCOL.md](docs/BENCHMARK_PROTOCOL.md) is such a case.
4. **Against the whole: emptiness.** After three further iterations no claim sharper than this statement has been recorded and tested, or every tested case is done as well by an existing method with nothing gained in what is made explicit. Then the direction is judged empty, and the author decides whether to narrow it or stop.

A result that counts against a part is met by a decision that narrows the part, never by rereading it.

## What is meant by the words

Working meanings. The candidate definitions are drafted in [docs/SEMANTICS.md](docs/SEMANTICS.md) and none of them is adopted yet; *useful* and *common form* are deliberately left undefined.

- **Relation in context**: a relation with ordered arguments, carried together with what it depends on (conditions, units, frame) and where it comes from.
- **Unknown, absent, inapplicable, contradictory**: four things a description can say about a value in place of the value. Unknown is not zero, and absence of a relation is not its negation.
- **Core**: the machine of C-0001. **Outside the core**: any compiler, adapter, enumeration or solver run by the host; a result computed there and written into the core is not a result of the core.
- **Reduction**: a map from a finer description to a coarser one, stated with the observables it is meant to keep.
- **Scale**: a level of description of matter with its own effective theory; a hierarchy of descriptions is not a hierarchy of separable parts.
- **Evolution and update**: a change of the system and a change of what is known about it are different things.

## What remains

The queue of the programme: the open questions in the order they should be taken, each with the first step that would decide it. The full list is generated in [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md); this section holds only the order and the reason for it.
1. **The consolidation owed**: 0.28, 0.29 and 0.30 are the first three iterations of this queue, two of them ties on cases written by the project (C-0073, C-0077). Claims that are `checked` are turned into `derived` where a proof exists, the claims whose novelty is `unknown` are searched in the literature, and the programme is reviewed for errors and overclaims before the next case; the review asks whether the cases taken are the easy kind that D-0008 warned about.
2. **Q-0029**, evidence counted twice through a shared lineage of sources, then **Q-0030**, what a measured value is about. Each under the rule of I-0027; a harder form of Q-0028 (a convention switched and the dependents recomputed, two values compared under their conventions) can be added to either. The catalogue they come from is `reviews/2026-12-09-lab-cases.md`.
3. The two cases T-0008 named: the order of observations (C-0016) and the step against the observation (C-0017, C-0018).
4. **Q-0031**, problems with pages of mathematics and a small structural statement, starting from AVED's closure count; its catalogue is frozen before any comparison, with the measure shared with NOVA.
5. **Q-0009**, the hydrogen atom, then **Q-0010**, the molecule: lower priority under D-0007, which takes numerical work off the core. **Q-0011**, whether to go below the atom, stays the author's.

About every third iteration consolidates: after the first three iterations of this queue, claims that are `checked` are turned into `derived` where a proof exists, and the claims whose novelty is `unknown` are searched in the literature. The condition under which the direction is judged empty is under *What would refute it*.
