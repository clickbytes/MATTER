# Benchmark and preregistration protocol (candidate)

Freeze each case manifest before obtaining the REL result: ID, question, input domain, exact reference and independent oracle, expected outputs, admissibility, invariants, units, tolerances, backend version, compiler version, seed, cost-accounting rules, failure classifications. Commit prediction separately before results. Keep discovery and held-out evaluation separate. Follow upstream NOVA analysis/REL_COMPARISON_PROTOCOL.md as a precedent, not as this project's adopted numerical success threshold. No 10x claim borrowed from NOVA.

## Controls and proposed finite test suite

CTX-A: 3 entities, 2 partial unary relation labels, all 4^3 x 4^3 x 9 = 36,864 start/goal queries. Reproduce the upstream Q-0012 protocol when its result is published; preserve the distinction between local reproduction and upstream confirmation. Null propagates; no hidden host composition. Test C and ASM canonical state if feasible.

CTX-B: ordered tuples of arity 0..4 over two distinct identities (31 tuples); prove/check no collisions among encodings within bounds, round-trip, order sensitivity and repeated arguments, explicit null handling and label/identity distinction. Test an over-capacity tuple and document exact resource behavior. Cross product cases may be independent runs, not simultaneously resident.

CTX-C: finite world m in {1,2} kg, v in {0,1,2} m/s, q in {-1,0,+1} e, fixed inertial frame. 18 worlds, E=m v^2/2 (exact rational joules). Constraints v=2, E=4, q=0, m=1. Enumerate all 16 subsets of these observations, all query fields and all 24 permutations of the full observation list, including intermediate prefixes; independent oracle by direct enumeration. Distinguish exact, multiple values, contradiction and inapplicable. The unconstrained q remains unknown even when m and v are inferred. Predictions (analytical controls, not execution results): v=2 leaves 6 worlds; v=2 and E=4 leaves 3; add q=0 leaves 1; add m=1 leaves 0. No closed-world assumption for unrelated fields. Order-independent conjunction required.

CTX-D: typed rational arithmetic and units. Test conversions, affine temperature, dimension errors, zero division and inverse-law ambiguity. Include finite capacities, exact comparison with fractions; host arithmetic must be reported separately. Do not claim a native solver if it calls a Python solver.

CTX-E: two-body collision and constant-acceleration control. Specify mass, frame, contact condition, integrator and tolerances. Include balanced friction (x=0,v=2,m=1, net force 0, dt=3 gives x=6); distinguish contact from overlap. These are regression cases inspired by historical NOVA review, not new evidence.

CTX-F: quantum two-spin control. Singlet and m=0 triplet have identical one-spin reduced states I/2 but E_s=-3J/4 and E_t=J/4 for H=J sigma1·sigma2/4. Use J as declared model parameter; independent exact matrix or analytical oracle. Check trace, Hermiticity, positivity, joint correlators, and one-body information loss lower bound |J|/2. Include two states with same position density but opposite currents in a finite periodic box, gauge convention and normalization stated.

CTX-G: larger correlation controls (GHZ phase pair, three-body parity; identical marginals do not fix joint state), compare reduced descriptions and exact state. Do not mistake classical correlation for entanglement. Exclude impossible encodings from pass counts only if declared beforehand; resource failure remains a result.

## Cost and reporting

Report source and expanded instruction bytes, complete standalone package, amortized shared code using a frozen allocation, input encoding and output recovery, compiler/setup cost, wall time, peak memory, native operations, host operations, allocations, failures and verification separately. For speed use same machine and inputs, warmups, multiple fresh processes, median/IQR, measured variance. Never compare a tiny REL call with an entire conventional implementation while excluding REL dependencies.

Fidelity is exact for symbolic/finite cases or within preregistered per-observable tolerance for real quantities. Independent reference must not share the candidate encoder/solver. Verify encode/decode and invalid inputs separately. A reference-only demonstration, host-assisted execution, native REL, and independently replicated run are distinct evidence levels. State whether resource failure, missing data, test failure or negative result occurred; preserve the smallest counterexample. Count no new core opcode as a success condition for the fixed-core test, not an eternal design constraint.

## Data

Canonical UTF-8 JSON with sorted object keys, explicit units, decimal strings for exact numbers where needed, stable IDs and ordered arrays. Hash manifests, executable inputs and results. Use immutable per-iteration output directories. No expensive solver before input and acceptance criteria are approved. Register licenses and source lineage before redistributing data.
