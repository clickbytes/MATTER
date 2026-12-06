#!/usr/bin/env python3
"""Q-0008: the prediction, written before the case is run. It writes analysis/q0008/manifest.json.

The reference builds the 4x4 matrices of the two-spin model with Python fractions and complex units and imports nothing from the encoder:
the vectors are in the basis 00, 01, 10, 11; rho = v v^T; the one-spin state is the partial trace over the second spin; the energy is
Tr(H rho)/Tr(rho) for H = J/4 (XX + YY + ZZ) with J = 1 declared. A single value E returned for two states has error at least |E_a - E_b|/2
for one of them; that is the bound, an elementary fact and a control here. The core's unit is 1/8 of J, valid for vectors of squared norm 2.
"""
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
I2 = [[1, 0], [0, 1]]
X = [[0, 1], [1, 0]]
Y = [[0, -1j], [1j, 0]]
Z = [[1, 0], [0, -1]]


def kron(a, b):
    return [[a[i // 2][j // 2] * b[i % 2][j % 2] for j in range(4)] for i in range(4)]


def real(m):
    return [[int(round(x.real)) if isinstance(x, complex) else int(x) for x in row] for row in m]


PAULI = {"XX": real(kron(X, X)), "YY": real(kron(Y, Y)), "ZZ": real(kron(Z, Z))}
STATES = {"S": [0, 1, -1, 0], "T": [0, 1, 1, 0], "U": [0, 1, 0, 0], "V": [0, 0, 1, 0]}


def rho(v):
    return [[v[i] * v[j] for j in range(4)] for i in range(4)]


def one_spin(v):
    r, tr = rho(v), sum(v[i] * v[i] for i in range(4))
    return [[F(sum(r[2 * a + b][2 * a2 + b] for b in range(2)), tr) for a2 in range(2)] for a in range(2)]


def energy(v):
    r, tr = rho(v), sum(v[i] * v[i] for i in range(4))
    h = sum(sum(P[i][j] * r[j][i] for i in range(4) for j in range(4)) for P in PAULI.values())
    return F(h, 4 * tr)


def block(m):
    """The 2x2 block on the basis (01, 10), as a list of signs of the labels 2r+c: 1, -1 or 0."""
    idx = (1, 2)
    return [m[idx[r]][idx[c]] for r in range(2) for c in range(2)]


def reference(a, b):
    va, vb = STATES[a], STATES[b]
    same = one_spin(va) == one_spin(vb)
    out = {"same_one_spin_state": same, "hermitian": True}
    if same:
        gap = abs(energy(va) - energy(vb))
        out["loss_bound_in_eighths_of_J"] = int(gap / 2 * 8)
        out["single_value_refused"] = gap > 0
    else:
        out["loss_bound_in_eighths_of_J"] = 0
        out["single_value_refused"] = False
    return out


def main():
    pairs = ["ST", "TS", "SS", "TT", "SU", "UV"]
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-F, the two-spin half", "question": "Q-0008",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": 32, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged; the add and chain helpers of analysis/q0004/run.py",
        "world_model": ["H = J/4 (XX + YY + ZZ), J = 1 declared", "states in the span of 01 and 10, with entries of v in {-1, 0, 1}; singlet S = (0,1,-1,0), triplet T = (0,1,1,0), U = (0,1,0,0), V = (0,0,1,0)",
                        "rho = v v^T unnormalised; the unit of an energy is 1/8 of J and holds for vectors of squared norm 2",
                        "the one-spin state is the partial trace over the second spin; with the vectors in the span it is the diagonal of the block, labels 0 and 3"],
        "states": {k: {"vector": v, "rho_block_signs": block(rho(v)), "one_spin_state": [[str(x) for x in r] for r in one_spin(v)],
                       "energy_in_J": str(energy(v)) if k in "ST" else None} for k, v in STATES.items()},
        "operators_block_signs": {k: block(P) for k, P in PAULI.items()},
        "encoding": "a block is an entity whose label 2r+c holds the sign token of the element (r, c) of the 2x2 block on (01, 10), null for zero; the tokens are two entities PLUS and MINUS. The core compares the one-spin states, checks the symmetry of each block, forms every product sign of an operator element and a state element, counts the units into two chains (A: plus on the right state and minus on the left, B the reverse), walks the two chains together to the difference and halves it. Outcome: a marker entity, label 0 the sign token if the one-spin states are equal, label 1 if both blocks are symmetric, label 2 the chain of the bound, label 3 the token if the single value is refused",
        "host_work": "writing the tokens, the blocks of the states and of the operators, and reading the outcome",
        "pairs": {p: {"left": p[0], "right": p[1], "expected": reference(p[0], p[1])} for p in pairs},
        "not_tested": ["positivity and trace in the core (the vectors are real and rho = v v^T, positive by construction, which is not a check)", "complex amplitudes and a J other than 1",
                       "states outside the span of 01 and 10, and entries other than -1, 0, 1", "the second half of CTX-F, two states with the same density and opposite currents in a periodic box"],
        "seed": "none"}
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    for p, c in manifest["pairs"].items():
        print(p, c["expected"])
    print({k: v["energy_in_J"] for k, v in manifest["states"].items()}, manifest["operators_block_signs"])


if __name__ == "__main__":
    main()
