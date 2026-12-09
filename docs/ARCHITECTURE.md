# Architecture: one core, vocabularies, modules

Adopted by D-0009 (2026-12-09), with D-0007 for the modules. This file describes the layers; the decisions are the authority.

## The three layers

| Layer | What it holds | Example | Who changes it |
|---|---|---|---|
| **Core** (one, small, fixed) | relations in context; the states of knowledge; where a value comes from and how far its source was read; what depends on what | the states of CTX-C (Q-0005) | only a decision, and only under the two-domain rule |
| **Vocabularies** (one per domain, data) | which conventions, units, objects and methods exist in a domain | physics: renormalisation scale, end scale, top-mass scheme; origins: reservoir offset, calibrated age, specimen and structure; astrophysics: survey scope | freely, as data in `vocabularies/` |
| **Modules** (outside the core) | computation: running couplings, calibrations, fits | SEED's three-loop running; a radiocarbon calibration | each lab; every call recorded as in `docs/MODULE_CALL.md` and counted as host work |

## The two-domain rule

A concept enters the core only when two independent domains need it. A concept that one domain needs stays in that domain's vocabulary. If two independent domains need a concept and the core cannot hold it without a new operation, that counts against part 2 of the statement and is recorded as a result, not patched.

## Why not one module per domain inside the core

Part 2 says the core has no operation made for a particular domain. The survey of 2026-12-09 (`reviews/2026-12-09-lab-cases.md`) also found that the hard kinds of knowledge problem do not belong to a domain: a value that depends on a convention arose in physics and in radiocarbon dating, an absence that holds only within a search arose in origin-of-life work and in astrophysics. Separate cores would give separate meanings to "measured" and "source", and the labs could no longer be compared.

## Delegation

On 2026-12-09 the author asked that the orchestration of this programme may be given to a mid-tier model (Sonnet) following a written plan, an exception to the roles in AGENTS.md; such a split is recorded with the work it covers.
