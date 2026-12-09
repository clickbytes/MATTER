"""The laws of special relativity for the twin journey (Q-0033), in exact arithmetic and counted. Host work (D-0007): the core keeps which value is stated in
which frame; the numbers are computed here, with Fraction, so that a result is exact and not a float that happens to agree.

    gamma(v)               the Lorentz factor; refused if it is not rational (a velocity such as 1/2)
    boost(t, x, v)         the coordinates of an event in the frame that moves at v relative to the first
    interval2(a, b)        the squared interval between two events of one frame (an invariant)
    proper_time(a, b)      its exact square root, or ValueError
    compose(u, v)          the velocity of a frame that moves at v relative to one that moves at u
    load(path)             the vocabulary vocabularies/frames.toml (Python 3.11 and later)
Every function takes an optional ledger (analysis/lib/hostwork.py) and counts one `law`.
"""
import math
import os
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _count(ledger, n=1):
    if ledger is not None:
        ledger.count("law", n)


def _root(q):
    """The exact square root of a non-negative Fraction, or None."""
    q = F(q)
    n, d = math.isqrt(q.numerator), math.isqrt(q.denominator)
    return F(n, d) if n * n == q.numerator and d * d == q.denominator else None


def gamma(v, ledger=None):
    _count(ledger)
    r = _root(1 - F(v) ** 2)
    if r is None or r == 0:
        raise ValueError("the Lorentz factor of v = %s is not rational: this case is exact or it is refused" % v)
    return 1 / r


def boost(t, x, v, ledger=None):
    g = gamma(v, ledger)
    _count(ledger)
    return (g * (F(t) - F(v) * F(x)), g * (F(x) - F(v) * F(t)))


def interval2(a, b, ledger=None):
    _count(ledger)
    return (F(b[0]) - F(a[0])) ** 2 - (F(b[1]) - F(a[1])) ** 2


def proper_time(a, b, ledger=None):
    s2 = interval2(a, b, ledger)
    r = _root(s2) if s2 >= 0 else None
    if r is None:
        raise ValueError("the interval %s is not a perfect square of a time (spacelike, or not exact)" % s2)
    return r


def compose(u, v, ledger=None):
    _count(ledger)
    return (F(u) + F(v)) / (1 + F(u) * F(v))


def load(path=None):
    import tomllib
    with open(path or os.path.join(ROOT, "vocabularies", "frames.toml"), "rb") as f:
        data = tomllib.load(f)
    return {"c": data["convention"]["c"]["value"], "frames": {k: F(v["v"]) for k, v in data["frame"].items()}}
