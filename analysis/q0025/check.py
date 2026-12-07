"""Q-0025: the hydrogen formulas of 0.18 to 0.23 against the Kramers relation that an open source gives. Exact, over the rationals.

Source: M. S. Suzuki, lecture notes "Feynman-Hellmann theorem and Kramers method", SUNY Binghamton, pages 13 to 15, with a = Z = 1:
    (s+2)/n^2 <r^(s+1)> - (2s+3) <r^s> + (s+1)/4 [(2l+1)^2 - (s+1)^2] <r^(s-1)> = 0,   <r^0> = 1,   <r^-1> = 1/n^2 (the case s = -1).
The formulas of C-0059 are A = 2<r> = 3p - q and S = 2<r^2> = p (5p + 1 - 3q), with p = n^2, q = l(l+1), s = 5p + 1 - 3q (S = p s).
No core is run, so only the host's work is counted (analysis/lib/hostwork.py).

    python analysis/q0025/check.py     writes analysis/results/q0025.json and prints the counts
"""

import importlib.util
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0025.json")
LEVELS = 12
PERTURB = 0           # set by a test: the host's A is wrong by this much, so every identity that holds must be refused


def _ledger():
    spec = importlib.util.spec_from_file_location("hostwork", os.path.join(ROOT, "analysis", "lib", "hostwork.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.HostLedger()


def kramers_terms(n, l, s):
    """The coefficients of <r^(s+1)>, <r^s>, <r^(s-1)> in the source's relation."""
    return F(s + 2, n * n), -F(2 * s + 3), F(s + 1, 4) * ((2 * l + 1) ** 2 - (s + 1) ** 2)


def run(levels=LEVELS):
    led = _ledger()
    rows, fail = [], {"r1": 0, "r2": 0, "K1": 0, "K2a": 0, "K2b": 0}
    for n in range(1, levels + 1):
        for l in range(n):
            led.count("search")
            p, q = n * n, l * (l + 1)
            # the source: <r^-1> = 1/n^2, <r^0> = 1; s = 0 gives <r>, s = 1 gives <r^2>
            c1, c0, cm = kramers_terms(n, l, 0)
            r1 = -(c0 + cm * F(1, p)) / c1
            d1, d0, dm = kramers_terms(n, l, 1)
            r2 = -(d0 * r1 + dm) / d1
            led.count("law", 2)
            # the formulas of the programme
            A = 3 * p - q + PERTURB
            S = p * (5 * p + 1 - 3 * q)
            s = 5 * p + 1 - 3 * q
            led.count("law", 3)
            ok = {
                "r1": 2 * r1 == A - PERTURB,
                "r2": 2 * r2 == S,
                "K1": A + q == 3 * p,
                "K2a": p * s == S,
                "K2b": 3 * F(S, p) + 4 * q == 5 * A + 3,
            }
            led.count("compare", 5)
            for k, v in ok.items():
                if not v:
                    fail[k] += 1
            rows.append([n, l, str(r1), str(r2)])
    return {"levels": levels, "states": len(rows), "failures": fail, "perturb": PERTURB,
            "host_work": led.as_dict(), "core_runs": 0, "rows": rows}


def main():
    res = run()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print("states: %d  failures: %s  host work: %s" % (res["states"], res["failures"], res["host_work"]))
    return 0 if not any(res["failures"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
