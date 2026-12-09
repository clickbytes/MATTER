"""Level 6: across scales. Parts of a whole against the whole (never run on the core before this tree), and the hydrogen levels."""
import itertools
from collections import Counter
from fractions import Fraction as F
from .common import judge, rec, legacy, checks_ok
import asm, gen, host

PARTS = gen.PARTS


def _flags(c, programs):
    runs = c.run([("p%d" % i, asm.assemble(t)) for i, t in enumerate(programs)])
    return [(r["c"]["status"] == 1 and r["c"]["regs"][14] != 0) for r in runs], runs


def n61(c):
    flags, runs = _flags(c, [gen.ghz_program(p) for p in PARTS])
    # by hand: |psi> = |000> +- |111>; rho = |psi><psi| on integers; trace out what is not in the part
    def rho(sign):
        psi = {0: 1, 7: sign}
        return {(i, j): a * b for i, a in psi.items() for j, b in psi.items()}

    def reduce(r, part):
        out = Counter()
        for (i, j), v in r.items():
            bi = [(i >> (2 - l)) & 1 for l in range(3)]
            bj = [(j >> (2 - l)) & 1 for l in range(3)]
            if all(bi[l] == bj[l] for l in range(3) if l not in part):
                out[(tuple(bi[l] for l in part), tuple(bj[l] for l in part))] += v
        return {k: v for k, v in out.items() if v}

    base = [reduce(rho(1), p) == reduce(rho(-1), p) for p in PARTS]
    agree = flags == base and all(r["c"]["status"] == 1 for r in runs)
    return rec("GHZ: (|000> + |111>) against (|000> - |111>): equal on every part of one or two bodies, different on the whole",
               judge(agree, sum(a == b for a, b in zip(flags, base)), len(PARTS)),
               "score = parts (of 7) on which the verdict is right (higher is better); the reference is the density matrix by hand",
               {"equal_on_part": dict(zip(["".join(map(str, p)) for p in PARTS], flags)), "instructions": runs[-1]["c"]["executed"]},
               {"equal_on_part": dict(zip(["".join(map(str, p)) for p in PARTS], base))}, agree,
               host.ledger().count("encode", 7).count("decode", 7).count("compare", 7),
               "the core compares terms cut to a part, and counts a sign only when the two terms agree outside the part; that rule is the host's, written into the program")


def n62(c):
    flags, runs = _flags(c, [gen.parity_program(p) for p in PARTS])
    even, odd = ["000", "011", "101", "110"], ["001", "010", "100", "111"]
    base = [Counter("".join(s[l] for l in p) for s in even) == Counter("".join(s[l] for l in p) for s in odd) for p in PARTS]
    agree = flags == base and all(r["c"]["status"] == 1 for r in runs)
    return rec("even against odd parity of three bits: equal marginals on one and two bits, different joint",
               judge(agree, sum(a == b for a, b in zip(flags, base)), len(PARTS)),
               "score = parts (of 7) on which the verdict is right (higher is better); the reference is a counter of marginals",
               {"equal_on_part": dict(zip(["".join(map(str, p)) for p in PARTS], flags)), "instructions_largest": max(r["c"]["executed"] for r in runs)},
               {"equal_on_part": dict(zip(["".join(map(str, p)) for p in PARTS], base))}, agree,
               host.ledger().count("encode", 7).count("decode", 7).count("compare", 7),
               "the core checks that each term of one state is found in the other, one direction only; multiplicities are not compared (they agree here)")


def n63(c):
    q9 = legacy("q0009")
    lines = [(1, 2, F(1, 1) - F(1, 4)), (1, 3, F(1, 1) - F(1, 9)), (2, 3, F(1, 4) - F(1, 9))]
    obs = {x["check"]: x["observed"] for x in q9["checks"]}
    agree = bool(q9["all_as_predicted"])
    return rec("hydrogen: three levels, three lines, orbitals counted", judge(agree, 3, 10 ** 6),
               "score = levels the description holds (higher is better); the baseline is exact fractions by hand, bounded only by memory",
               {"levels_in_one_unit": 3, "legacy": checks_ok(q9), "entities_limit": 32},
               {"levels": "any", "lines_in_Ry_units": {"%d-%d" % (a, b): str(v) for a, b, v in lines}}, agree,
               host.ledger().count("law", 3).count("compare", 3), "the lines check exactly on the core; the table of levels fits only in the bit encoding")


NODES = {"6.1": n61, "6.2": n62, "6.3": n63}
