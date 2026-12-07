# Physics application track — MATTER

> **Historical (2026-12-06).** The physics track as first proposed. Its reference cases are now in `analysis/` (hydrogen, Q-0009 and Q-0022, with what they do not carry stated there); this text does not describe the state of the work.

Status: prospective, not a physical solver. No UI. Start with exactly solvable systems and a reference implementation independent of REL.

| Scale | Candidate reference and required observables |
| --- | --- |
| Classical | Newtonian motion, constraints, collision, conservation of momentum/energy where applicable; equilibrium/statistical ensembles |
| Quantum controls | finite spin Hamiltonians, complex amplitudes, probability currents, reduced states, correlations, response |
| Atomic | hydrogen 1s and excited states, energy spectrum and normalized radial probability; explicit reduced mass and relativistic/QED scope; helium correlation |
| Molecular | H2+ one-electron, H2 Born–Oppenheimer curves, dissociation, density differences, spin; exact diagonalization/FCI in fixed basis vs HF and DFT, with independent solver |
| Nuclear | deuteron, few-body nuclei, binding and separation energies, density/response, spin; effective Hamiltonians and published uncertainty; compare only same conventions and regime |
| Hadronic | proton/neutron/mesons/antiparticles; form factors, masses, correlations, scale-dependent parton observables; lattice QCD and effective theory matching, not classical colored balls |
| Fields | QCD, QED, electroweak and appropriate symmetries; regulated finite benchmarks; gauge-invariant observables or declared gauge, renormalization and scale |
| Condensed | selected crystal/interaction examples, response and collective organization only after preceding gates |

A particle is not required to be a permanent classical node: variable particle number, creation/annihilation, field excitations and indistinguishability require appropriate semantics. Do not equate a valence quark count with a complete proton state. A common interface can carry state, basis, Hamiltonian, environment, scope, scale, uncertainty, and observables without assuming identical microscopic dynamics.

The earlier proposed 12 information domains are a review checklist, not fundamental types: composition, geometry, quantum state, coherence, correlations, energy, interactions, response, dynamics, environment, hierarchy, uncertainty. A property may be derived, nonapplicable or unknown. Use response functions and curvature only for well-defined coordinates, units and regimes. Track time scales and relaxation, metastability, available reaction channels, bath/radiation and energy/momentum balance. A lower-energy configuration alone does not guarantee formation.

Antimatter: encode conjugate quantum numbers and CPT predictions as a control, distinguish independent measurements; mixtures allow annihilation and require dynamical and thermodynamic modeling. If exploring chemical potential mu_B and temperature, record conserved charges, ensemble and equation of state. No synthetic connecting geometry or extrapolation of nuclear ground-state masses into hot QCD. NICEIL's missing parameter question must be studied via independent predictive residuals, not visual symmetry. BABE's evolution and GENESIS historical outputs are separate evidence.

Candidate endpoints: quantify information lost in coarse descriptions; compare fixed-basis H2 energy and joint observables under compression; derive a defensible observable-preserving interface with declared error bounds; evaluate if any result transfers across scales. Do not run costly lattice/ab-initio solvers until data, compute budget, and independent reference criteria are agreed.
