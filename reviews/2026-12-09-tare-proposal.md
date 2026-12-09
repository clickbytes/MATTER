# Proposal: Tare, a language for the state of a lab (2026-12-09)

A proposal. Nothing here is adopted; the decisions of 2026-12-09 (D-0007 to D-0009) adopt only what they say.

Tare was designed on 2026-12-09 as a separate repository and withdrawn the same day in favour of developing MATTER, whose T-0004 option 2 (a ledger with counted modules) describes the same thing. Its use cases came from the lab's work of 2026-12-08: a convention leaking into a derived number, an identifier planned twice, a superseded branch treated as live, a claim resting on a branch its own source excluded, numbers from memory. It is kept here because its use cases and its benchmark plan (including a baseline of existing methods, after I-0027) are inputs to the queue of Q-0027 to Q-0031.

Below, four files of the design, as they were.

---

## docs/vision.md

## Vision

### The problem

Research with AI agents fails in a specific way. The physics is usually not the weak point. The **state** is: which claims are live, which number came from where, what a claim rests on, which choice of description a result depends on. That state lives in prose spread over reports, notes, patches and prompts. Every agent and every session rebuilds it by reading, and rebuilds it differently.

Observed in the clickbytes lab on 2026-12-08:

| What went wrong | Root cause |
|---|---|
| M_N ≈ 4.5 × 10¹³ GeV (ToO L11) moves by about 40 % with the choice between G and 8πG | a number was derived from F2 at an end scale, which is a convention; nothing marked it |
| a study numbered P16 twice | identifiers lived in prose and patches, not in a register |
| an end-scale result derived again | the earlier result (dessert P6) was not queryable |
| desert fork (a) treated as live after SMASH-V2 superseded it | no status, no dependency link |
| a claim built on a model branch its own authors had excluded | the kill condition was not recorded where the claim was |
| Ω_m and H₀ used from memory | no provenance level on numbers |

### The goal

One small language in which every statement of a lab is a **record**, not a paragraph:
- what is claimed;
- under which changes of description it must hold (**invariance**);
- what it depends on;
- which instrument computed it, and which gate that instrument passed;
- where each number comes from, and how far that source was read (L0 to L4);
- what would kill it, fixed in advance;
- what is sealed before a measurement.

The machine keeps the graph, checks the types, propagates changes and answers questions. The AI writes and reads records instead of prose, and people get reports.

### Principles

1. **Declarative.** You write what you claim, not how to compute it.
2. **Invariance is a type.** Every quantity is `invariant`, `convention(...)` or `measured(level)`. A conclusion typed as objective cannot depend on a convention without an explicit, visible acknowledgement.
3. **Every number has a home.** It comes from a source with a reading level, or from a run carrying the hash of its frozen plan. A number with no home is a compile error.
4. **Dependencies are explicit**, and the graph is part of the language.
5. **Status, not prose.** `alive`, `killed`, `sealed`, `confirmed`, `unstable`, `conditional`.
6. **A small grammar.** Twelve keywords, which an AI can learn from one prompt.
7. **Errors are data.** The checker returns structured diagnostics that an agent can act on.
8. **Plain text in git.** Diffable, reviewable in a pull request, with a canonical format to reduce merge conflicts between parallel sessions.
9. **Computation is outside.** Tare never reimplements an instrument. It calls one and records what it returned.

### Success, stated in advance

Tare is worth keeping if, on the frozen benchmark ([benchmarks/PLAN.md](../benchmarks/PLAN.md)):
- it answers state questions with at least five times less context;
- answers are more accurate;
- it propagates injected changes with at least 90 % recall;
- it catches at least 30 % of incidents before merge;
- it costs less to maintain than it saves.

Otherwise it is dropped, and the negative result is recorded.

---

## docs/language.md

## The language (draft v0)

A draft: every part of it can change before v0.1. Files use the extension `.tare`. One statement per block; a blank line separates blocks. Comments start with `#`.

### Keywords

| Keyword | Declares |
|---|---|
| `convention` | a choice that physics does not fix, with its admissible values |
| `quantity` | a quantity with its invariance type and unit |
| `source` | a reference with its reading level, L0 to L4 |
| `plan` | a frozen plan and its hash |
| `run` | an instrument: an external program, its JSON contract and its plan |
| `gate` | a number an instrument must reproduce before anything it computes is read |
| `claim` | a statement, with what it depends on and how it was obtained |
| `depends` | an explicit dependency, when it cannot be inferred |
| `kill` | the condition that would refute a claim, fixed in advance |
| `seal` | a prediction recorded before a named measurement |
| `rule` | an admissible change of description and what it preserves |
| `bits` | the strength of the evidence against a stated null, after the parameter penalty |

### Types

#### Invariance

| Type | Meaning | Example |
|---|---|---|
| `invariant` | unchanged by every declared `rule` | the mass ratio m_e/M_Pl |
| `convention(c)` | depends on convention `c` | mu_end; anything evaluated at mu_end |
| `measured(L)` | read from a source at level L | M_t = 172.57 ± 0.29 GeV, L4 |
| `runs-with mu` | depends on the renormalisation scale | lambda_H |

**Inference.** A claim's type is the join of its inputs' types:
- `invariant` with `convention(c)` gives `convention(c)`;
- a claim may be declared `objective` only if its inferred type contains no convention, or if `check invariance under c` has been run and passed;
- a failed check makes the claim `unstable` and every claim that depends on it `conditional`.

#### Units

Units are part of a quantity's type (`GeV`, `s`, `1`). Adding quantities of different units is an error. Ratios are `1` (dimensionless), and only ratios can be `invariant` under the `units` rule.

#### Provenance

Every literal number carries either `source X level L` or `via run`. A bare literal is an error, except for exact mathematical constants (2, π, 1/3) declared with `exact`.

### Statuses

| Status | Set by |
|---|---|
| `alive` | default for a claim whose gates pass and whose kill has not fired |
| `killed` | its kill condition fired; the record stays and the reason is kept |
| `sealed` | recorded before the named measurement; cannot be edited, only resolved |
| `confirmed` | a seal resolved within its stated error |
| `unstable` | fails an invariance check under a convention |
| `conditional` | depends on an `unstable` or `killed` claim |
| `superseded` | replaced by another claim, named |

### Syntax sketch

```
convention mu_end in {M_Pl, M_Pl/sqrt2, M_Pl/sqrt(8pi)}

source PDG2024 level L4 "Particle Data Group 2024, top-quark mass, direct"
quantity M_t : measured(L4) GeV = 172.57 ± 0.29  source PDG2024

plan P14 frozen sha 1bc6affe
run seed134 "SEED/experiments/2026-12-07-iter134/rge134.py" contract rg-v1 plan P14
gate G0 via seed134 : lambda_H(M_Pl) @ M_t = -0.0106 ± 0.0001

claim F2 : beta_lambda(mu_end) = 0  via seed134
claim L11.M_N : M_N ≈ 4.5e13 GeV    depends F2

kill TAN if threshold_scan.m_t_msbar != 161.44 ± 0.29 at 3 sigma
seal E14 : m_t(m_t) = 161.44 ± 0.29 GeV before threshold_scan
rule rg-scheme : mu -> c*mu preserves {TAN, pole masses}
```

### Commands

| Command | What it does |
|---|---|
| `tare check [files]` | parse, type-check, recompute statuses; exit code non-zero on errors |
| `tare check invariance under <convention>` | rerun the affected `run`s across the convention's values; mark claims `unstable` where the spread exceeds the stated error |
| `tare explain <claim>` | the chain a claim rests on, in plain words (English or Polish) |
| `tare what-if <quantity>=<value>` | which claims change status if a number changes; nothing is written |
| `tare diff [rev]` | what changed **status** since a git revision, not what changed in text |
| `tare plan <id>` | the skeleton of a PLAN.md from the gates, kills and seals |
| `tare report` | a report for the owner: corrections first, plain-language summary last |
| `tare fmt` | canonical formatting, stable order, stable identifiers |
| `tare graph --mermaid` | the dependency graph for a README or pull request |
| `tare mcp` | serve all of the above as tools for AI agents |

All commands accept `--json` and return structured diagnostics:

```json
{"code": "T0203", "severity": "warning", "claim": "L11.M_N",
 "message": "depends on F2, which is unstable under convention mu_end",
 "chain": ["L11.M_N", "L11.y_N", "F2", "mu_end"],
 "suggestion": "TAN implies F1 and F2 at mu*; depend on TAN instead"}
```

### The `run` contract

An instrument is any executable. Tare calls it with a JSON object of inputs on standard input; it prints a JSON object on standard output:

```json
{"outputs": {"lambda_H(M_Pl)": -0.01060}, "versions": {"script": "git:3f2a…"}, "plan": "1bc6affe"}
```

Tare caches the result under sha256(script content, inputs, plan hash). A cached result is reused; a changed script or plan invalidates it.

---

## use-cases/README.md

## Use cases

Each use case comes from real work in the clickbytes lab on 2026-12-08 and 2026-12-09. Each states what happened, what Tare would have to do, and how to test that it did. Together they are the acceptance tests of v0.1 to v0.3.

| # | Use case | Version | Benchmark |
|---|---|---|---|
| [UC-01](UC-01-convention-leak.md) | a convention leaks into a derived number | v0.1 | B3 |
| [UC-02](UC-02-identifier-collision.md) | the same identifier planned twice | v0.1 | B4 |
| [UC-03](UC-03-what-if-measurement.md) | a new measurement arrives: what changes? | v0.2 | B3 |
| [UC-04](UC-04-superseded-branch.md) | a superseded branch is still treated as live | v0.1 | B2 |
| [UC-05](UC-05-kill-at-source.md) | a claim rests on something its own source excluded | v0.1 | B4 |
| [UC-06](UC-06-agent-state.md) | an agent plans from a stale picture of the lab | v0.2 | B1, B2 |
| [UC-07](UC-07-owner-report.md) | a report for the owner | v0.2 | B2 |
| [UC-08](UC-08-seal-and-resolve.md) | a sealed prediction meets its measurement | v0.1 | B3 |
| [UC-09](UC-09-memory-numbers.md) | numbers from memory | v0.1 | B4 |

---

## benchmarks/PLAN.md

## Benchmark plan (DRAFT, not frozen)

**State: draft.** This plan is frozen (sha256 recorded in this file's history and in `benchmarks/PLAN.sha256`) **before the first line of the prototype is written**. After freezing it is never edited; a change is a new plan with a new hash.

### Why freeze first

A retrospective count on 2026-12-09 found that 8 of 11 recent incidents would have been caught in whole or in part. That count is **biased**: the design was written after seeing those incidents (look-elsewhere). Only a benchmark whose questions, injections and criteria were fixed before the tool exists can say whether Tare pays.

### Benchmarks

| # | Measures | Baseline | With Tare | Kill criterion |
|---|---|---|---|---|
| B1 | context needed to answer the 20 state questions in `questions.md` (tokens) | the lab's prose (reports, notes, patches, prompts) | Tare queries through MCP | saving below 5× |
| B2 | accuracy of an AI on the same 20 questions, scored by the owner against an answer key written before the run | prose | Tare | no improvement |
| B3 | propagation: 10 injected changes (list below); recall and precision of the affected claims against a hand-built key | an AI working by hand | `tare what-if` | recall below 90 % |
| B4 | incidents over 4 weeks in the labs that adopt Tare: the fraction caught before merge | the 4 weeks before adoption | Tare in CI | below 30 % |
| B5 | cost: hours to encode one lab and to keep it current | — | — | cost exceeds the savings of B1 to B4 after one month |
| B6 | **existing-method baseline** (after MATTER I-0027): the same B1 to B3 done with a plain TOML registry plus a short script, and with MATTER's core | TOML + script; MATTER | Tare | Tare not better than the plain baseline on B1 to B3 |

### B3 injections (draft)

1. M_t = 172.80 ± 0.26 GeV (NNPDF pole, 2026)
2. M_t = 172.60 ± 0.10 GeV (a threshold scan, hypothetical)
3. α_s = 0.1175 ± 0.0005
4. mu_end restricted to M_Pl/√(8π)
5. HSI excluded (kill fires on SMASH.HSI)
6. P19b result: a resonance window survives at m_h/2 ± 2 MeV
7. S2 decides prescription II
8. n_s = 0.9743 ± 0.0020 (hypothetical)
9. E14 resolved at 162.5 ± 0.05 GeV
10. the reading level of 1711.10391 raised from L2 to L4

### Protocol

- Two agents with the same model, prompt and question order; one given the prose, the other the Tare MCP server.
- Answer keys written by the owner, or by a third agent and checked by the owner, before the runs.
- Seeds and model identifiers recorded; all transcripts kept.

### What a negative result means

If B1 to B3 fail, or B6 shows no gain over the plain baseline, Tare is dropped. The negative result is recorded, together with what would have had to be true for it to be positive.
