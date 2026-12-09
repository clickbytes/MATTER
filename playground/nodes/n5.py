"""Level 5: a reduction that says what it loses. The automaton (Q-0015) and the two spins (Q-0008)."""
from fractions import Fraction as F
from .common import judge, rec, legacy, load, checks_ok
import host


def n51(c):
    q15 = legacy("q0015")
    base = load("q0024").case_c()
    names = sorted(base)
    verdicts_agree = all(base[n]["lossless"] == base[n]["core_lossless"] for n in names)
    pairs_agree = all(base[n]["pair"] == base[n]["core_pair"] for n in names)
    agree = bool(q15["all_as_predicted"]) and verdicts_agree and pairs_agree
    core_items = 2      # a verdict and the first pair that breaks, with what breaks (acceptance or a letter)
    base_items = 3      # the same and the shortest word that separates the pair
    return rec("a partition of a 6-state automaton: lossless, or the pair that breaks (5 candidates)", judge(agree, core_items, base_items),
               "score = kinds of information given about the loss: verdict, first pair that breaks, shortest separating word (higher is better)",
               {"candidates": len(names), "gives": ["verdict", "first pair and what breaks"], "legacy": checks_ok(q15)},
               {"gives": ["verdict", "first pair", "shortest separating word"], "words": {n: base[n]["word"] for n in names}},
               agree, host.ledger().count("encode", 5).count("compare", 5))


def n52(c):
    q8 = legacy("q0008")
    # by hand, for H = J/4 (XX + YY + ZZ), J = 1: singlet energy -3/4, m=0 triplet 1/4, the same one-spin state I/2
    e = {"S": F(-3, 4), "T": F(1, 4)}
    bound = abs(e["S"] - e["T"]) / 2
    core = q8["outcomes"]["ST"]
    agree = bool(q8["all_as_predicted"]) and core["loss_bound_in_eighths_of_J"] == bound * 8 and core["same_one_spin_state"]
    return rec("two spins: singlet against triplet, same one-spin state, a single value is at least J/2 wrong", judge(agree, 1, 1),
               "score = losses stated with a bound (1 each); both must give J/2",
               {"bound_in_eighths_of_J": core["loss_bound_in_eighths_of_J"], "same_one_spin_state": core["same_one_spin_state"], "legacy": checks_ok(q8)},
               {"bound_J": str(bound)}, agree, host.ledger().count("law", 2).count("compare", 1))


def n53(c):
    return {"title": "what is kept and what is lost, in one telling", "outcome": "info", "rule": "no score; a summary of 5.1 and 5.2",
            "core": {"automaton": "keeps the language, states the pair and the reason of the first break",
                     "two_spins": "keeps the one-spin state, states the energy bound lost"},
            "baseline": {"automaton": "a partition check with the shortest separating word",
                         "two_spins": "partial trace and an energy difference by hand"},
            "agree": True, "host": None,
            "notes": "the form puts the verdict, the loss and what is kept in one description; the baselines say the same in separate pieces. Whether that is worth anything is a question of use, not of measurement here"}


NODES = {"5.1": n51, "5.2": n52, "5.3": n53}
