# Aligning SEED, dessert, AVED and SPECIAL-THEORY-OF-OBJECTIVITY (copied from the clickbytes workspace)

A copy of `physics/ALIGNMENT.md` of clickbytes/clickbytes, kept whole. For MATTER it is a working case of kind 10 (an assumption carried across labs) and kind 1 (a convention) of `2026-12-09-lab-cases.md`, and an input to Q-0028 and Q-0031. Record identifiers in it belong to the repositories it names, not to MATTER.

Coordination note of the physics domain, 2026-12-09. It holds no result of its own. It lists the facts that several repositories use, says which repository owns each, marks where the repositories disagree or are out of date, and gives the order in which to update them.

**What was read on 2026-12-09:**

| Repository | What was read |
|---|---|
| SEED (`master`) | `docs/foundation.md`, `docs/predictions.md`, `docs/leads.md` |
| dessert (`main`) | `CHARTER.md`, `README.md`, the P3 and P5 reports |
| dessert (patches, not on `main`) | P14 and P15 in `physics/foundation/dessert-P14-P15.zip`. P16 to P20 are not in the workspace |
| AVED (`main`, v0.1.0) | `HYPOTHESIS.md`, `README.md`, C-0011, the open questions |
| SPECIAL-THEORY-OF-OBJECTIVITY | `README.md`, the archived `seed_lambda` handover |
| workspace notes | DESERT.md, JUNCTION.md, BETS.md, MODELS-ABC.md |

`physics/big-unknown` exists only locally; it has no GitHub repository.

## 1. Shared facts: owner, value, consistency

| Fact | Owner (proposed) | What the repositories say now | State |
|---|---|---|---|
| **FOUNDATION, its forms** | SEED | SEED `foundation.md`: F1 and F2 *at* M_Pl = 1.22 × 10¹⁹ GeV (end point). dessert P14/P15 (patches): tangency, min_μ λ = 0, invariant under the end scale. AVED C-0006: tangency of the flattest valley (V2); C-0001 (F1) withdrawn. ToO L7/L11: F1 and F2 at the end point. JUNCTION.md (exploratory): F1 moves M_t by 0.03 GeV across M_Pl, M_Pl/√2 and M_Pl/√(8π), F2 by a factor 1.9 | **conflict**: the owner states the end-point form, two users use tangency |
| **"Empty desert"** | dessert | CHARTER: \|D\| < B = 0.0019 (by the meter). AVED: the same. Outside analyses sometimes read it as "no particles at all" | consistent in the records; the literal reading must be named when it is used (section 3) |
| **Top-mass inputs** | dessert P7 | SEED iteration 134: 172.57 GeV (PDG 2024). dessert row A: 172.60 (PDG 2026). AVED: row A, and SMASH's 172.38 for its gate | consistent if the two instruments are never put in one table (rule 13 of the master prompt) |
| **Instability scale Λ_I** | dessert | dessert row A: 4.04 × 10¹⁰ GeV. SEED map: 3.8 × 10¹⁰. **AVED C-0011:** at SMASH's inputs (m_t 172.38) the dessert engine gives 1.48 × 10¹¹, and SMASH prints 6.5 × 10¹²: **−1.64 decades**. AVED's gate G1 failed | **open conflict, highest priority.** Λ_I bounds the residents' window (P14, P15), the P20 inflation test, the PQ window (m_ρ ≤ 4.4 × 10¹⁰ in ToO `pq_window.py`) and DESERT.md |
| **Seesaw visible to the meter** | dessert P5 | \|D\| > B above M_N = 10^13.79 GeV (one N) or 10^13.48 (three). Below that the seesaw is invisible | consistent. ToO L11's M_N = 4.5 × 10¹³ (10^13.65) sits in the visible band by construction, and is conditional on the end-point F2 (JUNCTION) |
| **Axion window** | AVED | DESERT.md fork (a): 0.02–0.3 µeV (from F2 with two residents). AVED and SMASH-V2: 50–200 µeV. AVED C-0003: m_A ≈ 57 µeV × (10¹¹ GeV / f_A) | DESERT.md is **out of date** |
| **E15 (Σm_ν = 0.059 eV)** | dessert (sealed), SEED (pointer) | its premise, lightest neutrino below 10⁻⁵ eV, is cited from the νMSM (P5, L3) | consistent, but **E15 tests only the literal empty desert (νMSM)**, not every empty desert. A note is owed; the seal is not changed |
| **Studies P14 to P20** | dessert | only patches; the owner works on dessert locally | every citation of them (AVED, JUNCTION, master prompt) is to unlanded work |
| **Three candidate worlds** | AVED (its Q-0005, "which future measurement decides") | A: literally empty (νMSM, Higgs inflation). B: empty by the meter (seesaw below 10¹³ GeV). C: populated (SMASH-V2) | no home yet |

## 2. What to update, where, and how

| # | Repository | Change | How | Priority |
|---|---|---|---|---|
| 1 | **dessert + AVED** | Resolve Λ_I: dessert engine against SMASH's printed 6.5 × 10¹² at the same inputs. Candidate causes: matching, loop order, the definition of Λ_I, SMASH's own inputs. Gate: reproduce Buttazzo et al. (1307.3536) Λ_I at their reference point | AVED, as the next iteration on its gate (it owns the failed G1); the fix to the engine as a patch for dessert | **1** |
| 2 | **dessert** | Land P14 to P20 (the owner's local work), with the P20 correction: the bound r < 3 × 10⁻⁸ assumes the barrier at Λ_I with the measured top; the test reads "r detected and top truly 172.6, so the desert is populated" | the owner; patches are ready (P14, P15 in the workspace; P16 to P20 in the owner's files) | **1** |
| 3 | **SEED** | `docs/foundation.md`: state four forms (F1 and F2 at an end point, tangency, V2 with a resident), say which is invariant under the end scale, and mark F2 at an end point as depending on the convention. Add the note to E15's pointer | PR to SEED (master) | 2 |
| 4 | **SPECIAL-THEORY-OF-OBJECTIVITY** | Mark L11 (y_N, M_N) as conditional on F2 at the end point; propose "the objective form of FOUNDATION is tangency" (change 2 plus change 5) | PR; the author decides what enters `theory.md` | 2 |
| 5 | **workspace** | DESERT.md: fork (a) superseded by SMASH-V2; add the three worlds; point to this note | PR to clickbytes | 2 |
| 6 | **AVED** | Q-0005: the table of the three worlds, with the decisive measurements. The top-mass threshold scan decides H0 cleanly; an axion detection at 50–200 µeV kills the empty desert, and non-detection supports it only weakly; Σm_ν > 0.07 eV kills world A | AVED iteration (after #1) | 3 |
| 7 | **AVED or dessert** | Branch "D3+": critical Higgs inflation (world A) on the engine. Gate: published n_s, r and ξ of critical Higgs inflation, read at L3 or better. Sources to read first: X-ray and Lyman-α limits on keV sterile neutrinos; the νMSM prediction for the lightest neutrino; Salvio on critical Higgs inflation (the record in the workspace, 1501.03781, is about axions and right-handed neutrinos, not this) | a plan frozen first | 3 |
| 8 | **big-unknown** | Decide whether it gets a GitHub repository; its window (10¹⁷ to 1.22 × 10¹⁹ GeV) contains the tangency point μ* = 4.8 × 10¹⁷ GeV, a second positive control | the author | 4 |

## 3. Rules for the cluster, to keep it aligned

1. **One owner per shared fact** (section 1). Others cite the owner's record and do not restate the number.
2. **Every use of "empty" says which**: by the meter (|D| < B), or literally no particles.
3. **Every use of FOUNDATION names its form** (F1-end, F2-end, TAN, V2) and, for an end-point form, the end scale.
4. **Two instruments are never in one table** (SEED iteration 134 at 172.57; dessert row A at 172.60).
5. **A citation of unlanded work says so**, for example "dessert P15 (patch, not on main)".

## 4. MATTER

These cross-repository facts are a working case for MATTER:
- type 10 of its catalogue (an assumption carried across labs: F1 withdrawn in AVED and still stated by SEED);
- type 1 (a convention: the end scale; the meaning of "empty").

It is recorded there as `reviews/2026-12-09-physics-alignment.md`, an input to Q-0028 and Q-0031.
