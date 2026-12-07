"""A counter of what the host does outside the core, for part 2 ("everything done outside that core shown and counted").

The runs count the core's entities and instructions. They did not count the work of the program that surrounds the core (C-0062).
A HostLedger counts it, by a fixed set of kinds, so that a result can be saved with "the core did this, the host did that".

    law      a law, a formula or a table of the host applied to give an expected or an input value (E_n, a unit factor, a Kramers moment)
    encode   a host value turned into program text or into a chain the core is given (a number written as a build, a tuple as a tree)
    decode   a value read back from what the core left (the entities of a chain read as a number, a label vector as a state)
    compare  a comparison with a reference or between two answers, made by the host and not by the core
    search   a choice made by the host over cases (an enumeration of worlds, a minimum over runs, a sort)

A count is of operations the host performs, not of lines of code and not of time. It says how much of an answer the core gave only
together with the core's own count; it is a lower bound where an operation is done inside a library call (a `sum`, a `sorted`),
which counts once. The ledger refuses a kind that is not in the set, so that a new kind is a decision in review.
"""

KINDS = ("law", "encode", "decode", "compare", "search")


class HostLedger:
    def __init__(self):
        self.counts = {k: 0 for k in KINDS}

    def count(self, kind, n=1):
        if kind not in self.counts:
            raise KeyError("unknown kind of host work: %r (the kinds are %s)" % (kind, ", ".join(KINDS)))
        if n < 0 or int(n) != n:
            raise ValueError("a count is a whole number of operations, not %r" % (n,))
        self.counts[kind] += int(n)
        return self

    def total(self):
        return sum(self.counts.values())

    def as_dict(self):
        """The counts by kind and the total, in a fixed order, as saved with a result."""
        d = {k: self.counts[k] for k in KINDS}
        d["total"] = self.total()
        return d

    def merged(self, other):
        out = HostLedger()
        for k in KINDS:
            out.counts[k] = self.counts[k] + other.counts[k]
        return out
