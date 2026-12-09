"""Level 8: a convention is switched, and what rests on it must be marked; which values may stand in one table.
The harder form of Q-0028 (I-0030, C-0077). The core's side is the run of the readers of analysis/q0028 (one generated program per value); the
decision which values are stale after a switch, and which pairs may be put in one table, is made by the host from the marks, in every method."""
import itertools
from .common import judge, rec, load
import host

_cache = {}


def _runs(c):
    if "x" not in _cache:
        q = load("q0028")
        man = q.manifest()
        graph, convs = man["depends_on"], set(man["conventions"])
        deep = dict(graph, **man["deep_value"])
        led_core, led_base = host.ledger(), host.ledger()
        core = q.core_runs(graph, deep, convs, led_core)["reached"]
        base = q.sql_recursive(deep, convs, led_base)
        ref = dict(man["expected"]["reached"], X1=man["expected"]["reached_deep_value"])
        _cache["x"] = (man, core, base, ref, led_core, led_base)
    return _cache["x"]


def _stale(reached, conv, values):
    return sorted(v for v in values if conv in reached[v])


def _stale_node(c, with_deep, title, rule):
    man, core, base, ref, lc, lb = _runs(c)
    values = [v for v in ref if with_deep or v != "X1"]
    convs = sorted(man["conventions"])
    right = lambda reached: sum(_stale(reached, k, values) == _stale(ref, k, values) for k in convs)
    sc, sb = right(core), right(base)
    led = host.ledger().count("compare", 3 * len(convs)).count("search", len(values))
    agree = sb == len(convs)
    wrong = {k: sorted(set(_stale(ref, k, values)) - set(_stale(core, k, values))) for k in convs if _stale(core, k, values) != _stale(ref, k, values)}
    return rec(title, judge(agree, sc, sb), rule,
               {"conventions_with_the_right_stale_set": sc, "of": len(convs), "missed": wrong},
               {"conventions_with_the_right_stale_set": sb, "of": len(convs)}, agree, led,
               "after switching a convention the values to mark are the ones that rest on it, directly or through what they are derived from")


def n81(c):
    return _stale_node(c, False, "a convention is switched: the values that rest on it are marked stale (five conventions, ten values)",
                       "score = conventions (of 5) for which the stale set equals the reference (higher is better); the baseline is the recursive query")


def n83(c):
    return _stale_node(c, True, "the same with a value four steps above a convention (X1): is it marked stale?",
                       "score = conventions (of 5) for which the stale set, X1 included, equals the reference (higher is better)")


def n82(c):
    man, core, base, ref, lc, lb = _runs(c)
    values = [v for v in ref if v != "X1"]
    ok = lambda reached, a, b: reached[a] == reached[b] or not reached[a] or not reached[b]
    pairs = list(itertools.combinations(values, 2))
    right = lambda reached: sum(ok(reached, a, b) == ok(ref, a, b) for a, b in pairs)
    sc, sb = right(core), right(base)
    led = host.ledger().count("compare", 3 * len(pairs))
    agree = sb == len(pairs)
    return rec("which pairs of values may be put in one table: equal conventions, or one rests on none (45 pairs)", judge(agree, sc, sb),
               "score = pairs (of 45) for which the verdict equals the reference (higher is better); the pair rule is the host's in every method",
               {"pairs_right": sc, "of": len(pairs), "joint_safe": sum(ok(core, a, b) for a, b in pairs)},
               {"pairs_right": sb, "of": len(pairs)}, agree, led,
               "the rule is the one of the review of 2026-12-09 that two instruments are never in one table, read as: the values rest on the same conventions, or one rests on none")


NODES = {"8.1": n81, "8.2": n82, "8.3": n83}
