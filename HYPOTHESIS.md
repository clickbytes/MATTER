# MATTER: the hypothesis

**Version:** 0.24.0

**Status:** a research programme, not a confirmed theory. Unpublished and not peer reviewed.

This file holds the current formulation and nothing else: no number that a record holds, no history. A change to the statement below is a decision (`decisions/`) with `formulation: changed`; the version that introduced it shows it in [VERSIONS.md](VERSIONS.md). A new result that leaves the statement unchanged is recorded without that field.

## Statement

The formulation is loose on purpose (D-0002). It gives the programme a direction, and the iterations are meant to narrow it; it is not yet a prediction with a threshold.

1. **Relations in context.** What is known about a system can be written as relations between things together with their context: the conditions under which each relation holds, its units and frame, how it is known and from where, and whether a value is unknown, absent, inapplicable or contradictory.
2. **One small core.** Such descriptions can be stored and transformed by one small, fixed relational core that has no operation made for a particular domain, with every piece of work done outside the core shown and counted.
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

1. **Q-0009**, the hydrogen atom, then **Q-0010**, the molecule. A first pass (0.18) carried the discrete levels, their counts and three lines, and found the table of three levels and level 4 beyond 32 entities in the unary encoding (C-0045); the radial probability, the reduced mass and the complex amplitudes still need rationals with squares, a measured level read at full text and more room, so what the core is for (T-0004) comes before the rest. A bit-chain encoding (0.19) brought the table into reach and the counts one level further; in-place routines (0.21) then reached level 6, 24 and 16 on the same core, so the limit was the routines' and not the absence of deallocation (C-0049 refuted in that half). The refusal at level 63 of 0.21 was the test driver's buffer and not the core (C-0055): the count reaches level 63 unrolled and level 45 looped (0.22), so capacity does not stop the hydrogen levels before level 45 and what stops Q-0009 is the missing rationals with squares (T-0007). A product on bit chains (0.23) then carried the first two radial moments of hydrogen as identities for the states of levels 1 to 3, each in its own run, with the relation of order 2 whole only for 1s (C-0058 to C-0060); the formulas are from memory and not compared with a source. What the core is for (T-0004) has six inputs. **Q-0003** and **Q-0013**, advanced on summaries, wait for the full texts (T-0006); approximate bisimulation was searched in 0.13 (S-0020 to S-0024), and no claim of the programme may be `new` until the full texts are read.
2. **Q-0011**, whether to go below the atom. It is the author's decision, taken on the results above and not before.

About every third iteration consolidates: after the first three iterations of this queue, claims that are `checked` are turned into `derived` where a proof exists, and the claims whose novelty is `unknown` are searched in the literature. The condition under which the direction is judged empty is under *What would refute it*.
