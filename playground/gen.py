"""Generators of .rel text for cases that are too long to write by hand (host work: counted in the node that uses them)."""
import itertools


def sequences(ops, max_len=None):
    """Every ordered selection without repetition of `ops`, from the empty one up: for 'ABDS' the 65 of Q-0007."""
    n = len(ops) if max_len is None else max_len
    return [list(t) for k in range(n + 1) for t in itertools.permutations(ops, k)]


def tuples(alphabet, max_arity):
    """Every ordered tuple of arity 0..max_arity over the alphabet: for 'AB' and 4 the 31 of Q-0002."""
    return [list(t) for k in range(max_arity + 1) for t in itertools.product(alphabet, repeat=k)]


def const_program(n):
    """The number n as a chain, in the program text, with the macro."""
    return "CONST r1 %d\nHALT\n" % n


class Emit:
    def __init__(self):
        self.lines, self.n = [], 0

    def __call__(self, s):
        self.lines.append(s)

    def label(self, base="L"):
        self.n += 1
        return "%s%d" % (base, self.n)

    def text(self):
        return "\n".join(self.lines) + "\n"


# ---------------------------------------------------------------- closed world (Reiter, example 5.1)
# Worlds of the database "P(a) or P(b)": W1 both true, W2 only a, W3 only b. Label 0 = P(a), 1 = P(b), 3 = excluded.

def closed_world(order):
    """order 'simultaneous': find every unknown atom in the original knowledge, then close them all (Reiter).
       order 'sequential': close the atoms one after the other, each time on what is left."""
    e = Emit()
    e("NEW r1"); e("NEW r2"); e("NEW r3"); e("NEW r4")
    e("SET r2 0 r1"); e("SET r2 1 r1"); e("SET r3 0 r1"); e("SET r4 1 r1")
    worlds = ["r2", "r3", "r4"]

    def flag(atom, reg):
        e("COPY r5 r0"); e("COPY r6 r0")
        for w in worlds:
            skip, isfalse = e.label("skip"), e.label("false")
            e("GET r7 %s 3" % w); e("JEQ r7 r1 %s" % skip)
            e("GET r8 %s %d" % (w, atom)); e("JEQ r8 r0 %s" % isfalse)
            e("COPY r5 r1"); e("JMP %s" % skip)
            e("%s: COPY r6 r1" % isfalse)
            e("%s:" % skip)
        end = e.label("end")
        e("COPY %s r0" % reg); e("JEQ r5 r0 %s" % end); e("JEQ r6 r0 %s" % end); e("COPY %s r1" % reg)
        e("%s:" % end)

    def close(atom, reg):
        done = e.label("done")
        e("JEQ %s r0 %s" % (reg, done))
        for w in worlds:
            nxt = e.label("next")
            e("GET r8 %s %d" % (w, atom)); e("JEQ r8 r0 %s" % nxt); e("SET %s 3 r1" % w)
            e("%s:" % nxt)
        e("%s:" % done)

    if order == "simultaneous":
        flag(0, "r9"); flag(1, "r10"); close(0, "r9"); close(1, "r10")
    else:
        flag(0, "r9"); close(0, "r9"); flag(1, "r10"); close(1, "r10")
    e("HALT")
    return e.text()


# ---------------------------------------------------------------- two states over three bits, compared on a part (6.1, 6.2)

PARTS = [p for k in (1, 2, 3) for p in itertools.combinations(range(3), k)]


def _build_terms(e, strings, signs=None):
    """Entities r2 (zero bit), r3 (one bit), r4 (plus), r5 (minus), then one term entity per string in regs starting at r6."""
    e("NEW r2"); e("NEW r3")
    if signs:
        e("NEW r4"); e("NEW r5")


def parity_program(part, even=("000", "011", "101", "110"), odd=("001", "010", "100", "111")):
    """Is every term of the first state, cut to the labels in `part`, found among the terms of the second? Result: r14 = token if so."""
    e = Emit()
    e("NEW r1"); e("NEW r10"); e("NEW r11")           # r1 token, r10 zero bit, r11 one bit
    regs = ["r%d" % i for i in range(2, 10)]
    terms = list(even) + list(odd)
    for reg, s in zip(regs, terms):
        e("NEW %s" % reg)
        for l, ch in enumerate(s):
            e("SET %s %d %s" % (reg, l, "r11" if ch == "1" else "r10"))
    first, second = regs[:len(even)], regs[len(even):]
    e("COPY r14 r1")
    for a in first:
        found = e.label("found")
        e("COPY r13 r0")
        for b in second:
            nxt, hit = e.label("next"), e.label("hit")
            for l in part:
                e("GET r10 %s %d" % (a, l)); e("GET r11 %s %d" % (b, l)); e("JEQ r10 r11 %s" % ("ok%s%d" % (nxt, l)))
                e("JMP %s" % nxt)
                e("ok%s%d:" % (nxt, l))
            e("COPY r13 r1"); e("JMP %s" % found)
            e("%s:" % nxt)
        e("%s: JEQ r13 r1 %s" % (found, found + "y"))
        e("COPY r14 r0")
        e("%sy:" % found)
    e("HALT")
    return e.text()


def ghz_program(part):
    """Two states, (|000> + |111>) and (|000> - |111>), each as two terms with a sign at label 3.
       Cut to `part`; a coherence between the two terms survives only if the terms agree outside `part`, and then the signs count.
       Result: r14 = token if the two states are equal on `part`."""
    e = Emit()
    e("NEW r1"); e("NEW r2"); e("NEW r3"); e("NEW r4"); e("NEW r5")     # token, zero, one, plus, minus
    terms = {"r6": ("000", "r4"), "r7": ("111", "r4"), "r8": ("000", "r4"), "r9": ("111", "r5")}   # S1: r6 r7, S2: r8 r9
    for reg, (s, sign) in terms.items():
        e("NEW %s" % reg)
        for l, ch in enumerate(s):
            e("SET %s %d %s" % (reg, l, "r3" if ch == "1" else "r2"))
        e("SET %s 3 %s" % (reg, sign))
    outside = [l for l in range(3) if l not in part]

    def agree(x, y, labels, flag):
        e("COPY %s r1" % flag)
        for l in labels:
            ok = e.label("ok")
            e("GET r2 %s %d" % (x, l)); e("GET r3 %s %d" % (y, l)); e("JEQ r2 r3 %s" % ok)
            e("COPY %s r0" % flag)
            e("%s:" % ok)

    agree("r6", "r8", part, "r10")          # first terms equal on the part
    agree("r7", "r9", part, "r11")          # second terms equal on the part
    agree("r6", "r7", outside, "r12")       # coherence: the two terms agree outside the part
    agree("r6", "r7", [3], "r13")           # relative sign in S1 (same sign?)
    agree("r8", "r9", [3], "r15")           # relative sign in S2
    e("COPY r14 r1")
    done = e.label("done")
    e("JEQ r10 r0 %sno" % done); e("JEQ r11 r0 %sno" % done)
    e("JEQ r12 r0 %s" % done)              # no coherence: the signs are lost, the states are equal on the part
    e("JEQ r13 r15 %s" % done)             # coherence and equal relative signs: equal
    e("%sno: COPY r14 r0" % done)
    e("%s:" % done)
    e("HALT")
    return e.text()
