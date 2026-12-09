# Reviews

Outside reviews, audits and the project's own periodic re-readings, one dated file each, kept whole and unchanged. A report from another assistant or another conversation is a secondary source until its statements are found in what it cites.

This file is the authority on whether each review was acted on. One row per review:

| Review | Date | From | Acted on | Where |
| --- | --- | --- | --- | --- |
| [NOVA / REL: a possible evolution of the computational model](2026-12-06-nova-rel-evolution-handoff.md) | 2026-12-06 | A research handoff written in another conversation about NOVA, pasted by the author; a secondary source. Checked against what it cites on 2026-12-06: NOVA's branch `research/rel-processor` exists at bed7ee6, four commits ahead of main at 5e6eeb9, with the four files it names; `OBSERVABLE_EXECUTION.md` was read as an extract and holds the contract and the experiment O1 as described. Nothing else in it was compared. | in part | see below |
| [Cases from the other clickbytes labs](2026-12-09-lab-cases.md) | 2026-12-09 | The project's own survey of the clickbytes workspace (31 repositories, keyword search and samples, not read in full), written for I-0028. | yes | D-0008; Q-0027 to Q-0031; HYPOTHESIS.md, What remains |
| [Proposal: Tare, a language for the state of a lab](2026-12-09-tare-proposal.md) | 2026-12-09 | A design written in another conversation of the same day and withdrawn in favour of MATTER; a secondary source. | in part | D-0007 (the ledger with recorded module calls), D-0009 (one core, vocabularies, modules); its use cases feed Q-0027 to Q-0030; its language is not adopted |
| [Aligning SEED, dessert, AVED and SPECIAL-THEORY-OF-OBJECTIVITY](2026-12-09-physics-alignment.md) | 2026-12-09 | A coordination note of the clickbytes physics domain, copied whole; a secondary source for MATTER. | recorded | a case of kinds 1 and 10 for Q-0028 and Q-0031; no record changed |

### 2026-12-06, the NOVA / REL handoff, point by point

Corrections first, gaps second, additions last; judgements go to the author.

| Point of the review | Sort | Acted on | Where |
| --- | --- | --- | --- |
| The check of ASM-002 had not been reproduced outside NOVA | correction, to the review and to `docs/UPSTREAM.md` | yes | T-0002 reproduced NOVA's own check on 2026-12-06 with the counts the review quotes; `docs/UPSTREAM.md` now says so, and says it is a rerun of NOVA's harness and not an independent test |
| The exact condition for a reduction that keeps an observable (Q = q o R, R o T = U o R), and its prior art | gap | recorded | Q-0013 |
| O1, finite automata, as the first experiment on reductions | judgement for the author | recorded | T-0003 |
| A layered or modular REL; numerical units beside the relational core | judgement for the author | recorded | T-0004 |
| A gain must survive comparison with a baseline that uses the same reduction | gap, in the wording of what would refute the whole | not yet | it is a criterion, so it enters by a decision when the formulation is next narrowed; noted in T-0003 and Q-0013 |
| Processor family, RTL, synthesis, the hardware Resolution Engine | addition | no | NOVA's, not MATTER's: no UI and no hardware are in scope here, and the first result here is limited by representation, not by speed |
| URF, a universal format, and the hypotheses of 80% coverage over 24 categories | addition | no | NOVA's. Its metadata (units, tolerances, sources) overlaps part 1 and is covered by Q-0003 and Q-0006 |
| REL-DELTA (incremental execution) and REL-REFINE (adaptive resolution) | addition | no | outside the three parts of the formulation as adopted |

A review is integrated corrections first, additions second (skill `integrate-review`). The project re-reads itself for errors, drift and overclaims before every change to the formulation.
