# FACTS: the open use-case issues (#45 to #61) as benchmark sources

Source: the text of the issues. "Not stated" means the issue does not say it. Existing analyses seen in `analysis/`: q0027, q0028, q0033 (no q0029, q0030, q0031 directory). Every issue carries the same boilerplate "Status of the claim": MATTER is not yet shown to do better than an existing method; on the three cases of I-0027 a baseline did as well (C-0069); if a plain registry with a script does as well, the answer is the plain registry. It is not repeated below.

Computability test used: "yes" = can be posed as a graph of at most about 30 entities and at most 3 outgoing dependence edges per node, with a definite answer by reachability, identity comparison or marks. "no" = organisational, overview, or needs numerics/text/files.

---

## #45

- **Title:** Shared facts go stale across repositories: one owner per fact, dependents flagged on change
- **Problem in one sentence:** Several repositories use the same fact and each restates it, so when the owner changes it the copies go stale silently.
- **What MATTER would do:** Each shared fact gets one owner record; others hold a reference, not a copy; a change at the owner marks every dependent statement for review, across repositories.
- **How it is tested:** Write the physics cluster's shared facts (`reviews/2026-12-09-physics-alignment.md` section 1) as records; change the owner's FOUNDATION form; measure which dependents are flagged, against a hand-built key. Baseline: a table of facts with a foreign key and a recursive query. Question id: not named in the test (Related: Q-0028 and Q-0031, kind 10).
- **Computable on the core?** yes. Dependents of a changed owner are the nodes that reach it by reference edges.
- **Proposed task:** Nodes are fact owners and statements (in several repositories); an edge points from a statement to the owner or statement it references (at most 3). One owner is changed. Asked: which statements must be flagged for review. Answer: a set of nodes, compared with a key. Include a stale copy that holds no reference (restated, not referenced) as a case the reference rule cannot reach (what the issue says about copies is only that they go stale; how the key treats them is not stated).
- **Which earlier work covers it:** Q-0028 (same reachability shape, conventions instead of facts) and Q-0031 are named as related; no analysis of its own.

## #46

- **Title:** A value depends on a convention, and what is derived from it inherits that silently
- **Problem in one sentence:** A value depends on a choice the world does not fix (a unit, an end scale, a scheme, a calibration), and values derived from it inherit that dependence without saying so.
- **What MATTER would do:** A value carries its type: `invariant`, `convention(c)` or `measured(level)`. A derived value inherits the conventions of its inputs. A check across the admissible values of `c` marks a value `unstable` if its spread exceeds its stated error, and marks everything that depends on it `conditional`.
- **How it is tested:** Q-0028: the two cases (physics, radiocarbon) as records; baselines: a table with a convention column plus a recursive query, and a TOML file with a script. Rule of I-0027.
- **Computable on the core?** yes. Inherited conventions are the union over reachable inputs; the `unstable` marking needs a spread-versus-error comparison, which is a number and can be given as a precomputed mark on the leaf.
- **Proposed task:** Nodes are values and conventions; an edge points from a value to what it is stated under or derived from (at most 3). Asked: on which conventions does each value (or a named value) depend, directly or through derivations; optionally, which values become `conditional` when a given convention is marked `unstable`. Answer: a set of conventions per value, or a set of values.
- **Which earlier work covers it:** Q-0028 (`analysis/q0028/predict.py`: ten values, five conventions, fixpoint reference).

## #47

- **Title:** "Searched and not found" is collapsed with unknown, absent and a measured negative
- **Problem in one sentence:** "Searched with these queries, in this scope, on this date, and found nothing" is not unknown, not absent, and not a measured negative, but a NULL collapses all four.
- **What MATTER would do:** A fifth state of knowledge beside CTX-C's: absent within a scope, carrying the scope, the queries and the date; a conclusion of absence is valid only within that scope.
- **How it is tested:** Q-0027 (the next iteration): six situations, four methods (SQL record with NULL, Python dict with None, SQL with a table of searches, the core extending CTX-C), and 15 pairs. Rule of I-0027. If the core needs a new operation to hold the scope, that counts against part 2.
- **Computable on the core?** partly. The state of a claim is a function of which search records point to it and of scope identity, which is computable; the "measured negative" requires a stated sensitivity (a number) and the queries and dates are text.
- **Proposed task:** Nodes are claims, search records and scope entities; a search record has labels to the claim searched for, its scope and (as an entity) a "designed to detect" flag. Asked: for each claim, which of the four states holds (unknown, absent-in-scope, measured negative, not mentioned), and whether a conclusion of absence made under scope S1 is valid under scope S2. Answer: a verdict from a fixed set per claim, and yes/no per scope pair (identity comparison of scopes).
- **Which earlier work covers it:** Q-0027 (`analysis/q0027/`). CTX-C is named but not defined in the issue.

## #48

- **Title:** Circular evidence: a result offered as confirmation of a premise it already assumed
- **Problem in one sentence:** A conclusion is offered as support for a premise it already assumed.
- **What MATTER would do:** Follow `assumes` edges from a claim offered as evidence to the claim it supports, and refuse "confirms" when the supported claim is among its own premises.
- **How it is tested:** The E15 and nuMSM chain as records; the check must flag the circle. Baseline: a recursive query over the same edges. "A tie is likely; the value is that the check runs by default." Question id: not stated.
- **Computable on the core?** yes. The check is reachability from the evidence claim along `assumes` edges to the supported claim.
- **Proposed task:** Nodes are claims; edges are `assumes` (at most 3); some (evidence, supported) pairs are offered as "confirms". Asked: for each offered pair, is the supported claim reachable from the evidence claim through `assumes`. Answer: yes/no per pair (refuse or allow), including a pair whose circle is indirect (two or more hops) and a pair with no circle.
- **Which earlier work covers it:** None named (draft item 5 of `docs/SEMANTICS.md`, propagation). Same reachability as Q-0028.

## #49

- **Title:** A value is right but about the wrong object (measured on a containing object)
- **Problem in one sentence:** A number can be right and be about the wrong object.
- **What MATTER would do:** The object a measurement was made on is part of the value's context and is compared with the object the claim is about; a mismatch blocks the claim, or marks it as resting on a containing object.
- **How it is tested:** Q-0030; baseline: a foreign key to the measured object plus a flag "measured on a containing object". Rule of I-0027.
- **Computable on the core?** yes. Compare two object identities and test containment along a `part-of` chain.
- **Proposed task:** Nodes are objects (with `contained-in` edges, one per node), measurements (label to the object measured) and claims (label to the object the claim is about, label to the measurement). Asked: for each claim, is its measurement on the same object (accept), on a containing object (mark "rests on a containing object"), or on an unrelated object (block). Answer: a three-way verdict per claim, by identity and chain walk.
- **Which earlier work covers it:** Q-0030 (named; no `analysis/q0030` directory exists yet).

## #50

- **Title:** Evidence counted twice through a shared lineage of sources
- **Problem in one sentence:** Two sources that agree are not two pieces of evidence when one is built on the other.
- **What MATTER would do:** Sources carry what they were built from; agreement between sources with a shared ancestor counts once, and the double count is shown.
- **How it is tested:** Q-0029: a NICEIL lineage as records; baselines: a recursive query and a Datalog program over the same edges. Rule of I-0027.
- **Computable on the core?** yes. Independence is whether the ancestor sets of two sources intersect.
- **Proposed task:** Nodes are sources; an edge points from a source to what it was built on (at most 3). A set of sources agree on a claim. Asked: how many independent pieces of evidence do they make, and which pairs share an ancestor. Answer: a partition of the agreeing sources into groups with shared lineage (count = number of groups, compared by identity of the group representatives), plus the set of double-counted pairs.
- **Which earlier work covers it:** Q-0029 (named; no `analysis/q0029` directory exists yet).

## #51

- **Title:** Two computations of the same quantity disagree, and what differs between them is not recorded
- **Problem in one sentence:** Two computations of "the same" number disagree, and nobody can say quickly what differs between them: inputs, versions, definitions, or loop order.
- **What MATTER would do:** Every module call is recorded with its inputs, units, the script hash, the plan hash and its outputs (`docs/MODULE_CALL.md`, D-0007); two calls for one quantity can be compared field by field, and the first differing input is shown.
- **How it is tested:** Record the dessert call and SMASH's printed value with their stated inputs and definitions; the comparison must name the differences a reader of the two sources finds by hand. Baseline: two JSON files and a diff. Question id: not stated.
- **Computable on the core?** partly. Field-by-field comparison by entity identity (same unit entity, same definition entity) is computable; the numeric values themselves (172.38 GeV, 1.48e11 vs 6.5e12) and the hashes are numbers or strings, so only equality of interned entities can be asked.
- **Proposed task:** Nodes are two calls and their fields (input values, units, definitions, versions, each an interned entity; a call has more than 4 fields, so fields are chained in a list, order fixed). Asked: which fields differ, and which is the first differing one in the fixed order. Answer: a set of field positions and one named first position.
- **Which earlier work covers it:** None (D-0007 and `docs/MODULE_CALL.md` are named as the record form).

## #52

- **Title:** Agents plan from a stale picture of the lab (taken identifiers, forbidden actions, repeated results)
- **Problem in one sentence:** An agent, or a person, starts work from a stale picture of the lab and plans what is already done, numbered or forbidden.
- **What MATTER would do:** Serve the state as records (what is live, what is superseded, which identifiers are taken, which rules a lab sets, for example "dessert: patches only"); an agent asks before it plans, and a plan that breaks a recorded rule is refused.
- **How it is tested:** The benchmark in `reviews/2026-12-09-tare-proposal.md` (B1 and B2): 20 state questions answered from prose and from records, measured by tokens and accuracy. B6 is the plain-registry baseline.
- **Computable on the core?** partly. State questions (is an identifier taken, is a record live or superseded, does a plan break a rule) are identity and chain questions; the tested measure (tokens from prose) is not computable on the core.
- **Proposed task:** Nodes are records, identifiers and rules; edges are `supersedes` (from a record to the one it replaces) and `taken-by`. A plan is a node with labels to an identifier and to a lab. Asked: is the identifier already taken; which record in a supersession chain is live; does the plan violate a rule set for its lab. Answer: yes/no per question, one node for "live".
- **Which earlier work covers it:** None; the Tare proposal (B1, B2, B6; use cases UC-02, UC-06) is the named source. Not stated in the issue: the 20 questions themselves.

## #53

- **Title:** Evidence artefacts are lost after the claim that rests on them is recorded
- **Problem in one sentence:** The evidence behind a claim is lost or overwritten after the claim is recorded.
- **What MATTER would do:** A result is written with its hash and its module-call record when produced, independently of the working branch; a claim's evidence points to that hash, not to a path that may change.
- **How it is tested:** A run interrupted by a branch switch must leave a recoverable record. Baseline: a content-addressed output folder. "A tie is expected; the point is that the record is made by default." Question id: not stated.
- **Computable on the core?** no. The failure is in files, hashes and a version-control branch switch, outside what a graph of pointers decides.
- **Proposed task:** none.
- **Which earlier work covers it:** None (kind 7, `docs/MODULE_CALL.md`).

## #54

- **Title:** Claims keep their status after the instrument they rest on fails
- **Problem in one sentence:** A claim depends on the state of an instrument (a fit that converged, a gate that passed), and when the instrument fails later the claims on it keep their status.
- **What MATTER would do:** A gate or convergence check is a record that claims rest on; its failure passes along the dependencies and every claim that rests on it becomes `conditional` until rechecked.
- **How it is tested:** The FORMULA-OF-LIFE chain as records; fail the fit; the expected set of claims must turn conditional. Baseline: a recursive query. Question id: not stated.
- **Computable on the core?** yes. The conditional set is everything that reaches the failed instrument along `rests-on` edges.
- **Proposed task:** Nodes are instruments (fits, gates) and claims; edges are `rests-on` (at most 3). One instrument is marked failed. Asked: which claims become `conditional`. Answer: a set of nodes. Variant: two instruments, one fails, a claim resting on both is conditional and a claim resting only on the other is not; a withdrawn claim (mark) stays withdrawn.
- **Which earlier work covers it:** None named (kind 9, draft item 5 of `docs/SEMANTICS.md`). Same reachability as Q-0028.

## #55

- **Title:** One word, two senses: a conclusion switches meaning between premise and result
- **Problem in one sentence:** One word carries two meanings, and conclusions drawn under one are read under the other.
- **What MATTER would do:** A term in a vocabulary can have several declared senses; a claim must say which sense it uses; a conclusion that switches sense between premise and result is flagged.
- **How it is tested:** The two readings of "empty" as vocabulary senses; the outside analysis's chain must be flagged at the step where the sense changes. "Baseline: none obvious; this may be a case where the form adds something." Question id: not stated.
- **Computable on the core?** yes. Each claim points to a term and a sense entity; the flag is a comparison of sense identities along inference edges.
- **Proposed task:** Nodes are claims, terms and senses; a claim has labels to its term, its sense and (as an edge) the claim it is inferred from (at most 3). Asked: at which inference steps does the sense of a shared term differ between premise and conclusion. Answer: a set of edges (or of conclusion nodes) where the sense changes; chain with no change returns the empty set.
- **Which earlier work covers it:** None (`vocabularies/physics.toml` and clickbytes `physics/ALIGNMENT.md` are named as sources).

## #56

- **Title:** Pages of mathematics, a small structural statement: unknowns against independent conditions
- **Problem in one sentence:** A problem takes pages of mathematics, but its conclusion is a small structural statement: so many unknowns against so many independent conditions, a convention switch, a replaced assumption.
- **What MATTER would do:** Hold unknowns and conditions as relations and state the structure as a query: degrees of freedom, which condition is degenerate, what is left free; the algebra stays in modules, counted.
- **How it is tested:** Q-0031: a catalogue frozen first. The measure is the full package on both sides with the host's work included, shared with NOVA's compactness signal. A reduction that only moves the computation to the host does not count.
- **Computable on the core?** partly. Counting unknowns against conditions can be done by pairing (matching) without arithmetic, and "which condition is degenerate" can be given as declared dependence between conditions; deciding independence from the algebra is not computable on the core, and the tested measure is size of package, not an answer.
- **Proposed task:** Nodes are unknowns and conditions; an edge points from a condition to the unknowns it constrains (at most 3). A condition may be declared a consequence of another. Asked: how many unknowns remain free after pairing each independent condition with a distinct unknown, and which unknown(s) are free. Answer: a set of unknowns (the example in the issue: four unknowns, three conditions, one free); a degenerate condition is excluded from the pairing.
- **Which earlier work covers it:** Q-0031 (named; no `analysis/q0031` directory exists yet).

## #57

- **Title:** Bookkeeping failures behind non-replicable results
- **Problem in one sentence:** Many results that do not replicate fail on bookkeeping rather than on physics or statistics: unrecorded assumptions, mixed data versions, sources counted twice, absences overstated.
- **What MATTER would do:** The lab cases (#45 to #54) applied to a published study's claims, sources and data versions; it would not repair a bad statistic, it would expose bookkeeping failures.
- **How it is tested:** Not before the lab cases are decided. A first test is one published reanalysis with known bookkeeping errors, written as records: does the ledger find them without being told where they are? The study is not stated.
- **Computable on the core?** no. It is a composition of #45 to #54 on an unnamed external study; it has no question of its own.
- **Proposed task:** none (its parts appear under #45 to #54).
- **Which earlier work covers it:** None; "outside the current queue".

## #58

- **Title:** Systematic reviews: "no evidence of effect" reported as "evidence of no effect"
- **Problem in one sentence:** A systematic review that finds no studies of an effect is often reported as if the effect had been shown absent.
- **What MATTER would do:** The state of #47 (absent within a search scope) carries the databases, the queries, the dates and the inclusion rules; a conclusion of absence is valid only within them.
- **How it is tested:** After Q-0027: one published systematic review with a reported null, written as records; the ledger must keep "not found in scope S" apart from "shown absent". The review is not stated.
- **Computable on the core?** partly. Same as #47: the distinction between "not found in scope S" and "shown absent" is a comparison of scope entities and of a detection flag; the databases, queries and dates are text.
- **Proposed task:** As #47, with scope split into database, inclusion rule and date entities: nodes are conclusions, searches and scopes; asked: for each reported null, is it "not found in scope S" or "shown absent" (a design with stated sensitivity), and does it hold when the question is asked under a wider scope. Answer: a verdict from two values plus yes/no per scope comparison.
- **Which earlier work covers it:** Q-0027 (`analysis/q0027/`).

## #59

- **Title:** Results that depend on a standard or code version, and do not know when it changes
- **Problem in one sentence:** In engineering and regulation, results depend on a standard, a unit system, a reference frame or the version of a code, and when the standard changes nobody knows which results changed with it.
- **What MATTER would do:** A standard or version is a `convention`, and results carry it (#46); a change of standard marks every dependent result for review.
- **How it is tested:** After Q-0028: one change of a published standard with known consequences, written as records. The standard is not stated.
- **Computable on the core?** yes. It is the #46 shape with the convention being a standard or version: dependents are reachable from the changed convention.
- **Proposed task:** Nodes are standards (versions) and results; edges point from a result to the standard or result it rests on (at most 3). One standard is replaced by a new version. Asked: which results are marked for review. Answer: a set of nodes. Include a result that uses the standard only through a derived result.
- **Which earlier work covers it:** Q-0028 (`analysis/q0028/`).

## #60

- **Title:** Shared, checkable state for teams of AI agents and people
- **Problem in one sentence:** Teams of AI agents, and people working with them, keep their state in prose and in each session's memory, rebuild it differently each time, overwrite each other's work and draw conclusions from stale facts.
- **What MATTER would do:** A shared, checkable state: records that agents read and write through the core, with status, provenance and dependencies, served to agents (the Tare proposal suggests an MCP interface) so that they query rather than remember.
- **How it is tested:** The B1 to B6 benchmark of the Tare proposal, run on the clickbytes lab itself, including the plain-registry baseline.
- **Computable on the core?** no. It is a service and an interface; its test is the Tare benchmark (tokens and accuracy), whose state questions are covered by #52.
- **Proposed task:** none.
- **Which earlier work covers it:** None; related issue #52 and `reviews/2026-12-09-tare-proposal.md`.

## #61

- **Title:** Use cases: what MATTER would solve as a full framework (overview)
- **Problem in one sentence:** Not a problem of its own; it lists the problems #45 to #60 and what MATTER would not solve.
- **What MATTER would do:** One core used as a ledger, vocabularies per domain, recorded module calls (D-0007, D-0009, released in 0.28.0). It would not discover physics, replace mathematics or computation, judge whether an assumption is true, or know what nobody records.
- **How it is tested:** By the queue in HYPOTHESIS.md under the rule of I-0027: each case is compared with the best existing method (SQL with NULL, a table with a convention column, a recursive query, Datalog, TOML with a script). Question ids in its list: Q-0028 (#46), Q-0027 (#47, "next"), Q-0030 (#49), Q-0029 (#50), Q-0031 (#56).
- **Computable on the core?** no. It is an overview.
- **Proposed task:** none.
- **Which earlier work covers it:** Q-0027, Q-0028 by reference; C-0069 (three easy cases, a baseline tied).

---

## Summary table

| issue | computable | task shape in five words | closest existing analysis |
|---|---|---|---|
| #45 | yes | owner changed, flag dependents | q0028 (same reachability) |
| #46 | yes | conventions inherited through derivations | q0028 |
| #47 | partly | search scope decides knowledge state | q0027 |
| #48 | yes | does evidence assume its conclusion | none (reachability, cf. q0028) |
| #49 | yes | measured object versus claimed object | none (Q-0030 not yet written) |
| #50 | yes | independent sources by shared ancestor | none (Q-0029 not yet written) |
| #51 | partly | first differing field of two calls | none |
| #52 | partly | identifier taken, live, rule broken | none |
| #53 | no | files and hashes, not graph | none |
| #54 | yes | failed instrument, dependents turn conditional | none (reachability, cf. q0028) |
| #55 | yes | sense changes along inference chain | none |
| #56 | partly | unknowns paired with independent conditions | none (Q-0031 not yet written) |
| #57 | no | composition on external study | none |
| #58 | partly | not-found-in-scope versus shown-absent | q0027 |
| #59 | yes | standard replaced, results flagged | q0028 |
| #60 | no | service for agents | none |
| #61 | no | overview, no question | none |

Counts: yes 8 (#45, #46, #48, #49, #50, #54, #55, #59); partly 5 (#47, #51, #52, #56, #58); no 4 (#53, #57, #60, #61).
