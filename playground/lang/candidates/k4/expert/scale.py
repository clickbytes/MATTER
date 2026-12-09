"""Scaling families for K4. source(family, n) returns a K4 program; sizes above one run are cut into chunks of at most REACH_CHUNK / LIST_CHUNK."""
REACH_CHUNK = 24
LIST_CHUNK = 10


def _sizes(n, m):
    k = -(-n // m)
    return [n // k + (1 if i < n % k else 0) for i in range(k)]


def source(family, n):
    if family == "reach":
        sizes = _sizes(n, REACH_CHUNK)
        return REACH % (tuple(sizes[:-1]), sizes[-1])
    if family == "list":
        sizes = _sizes(n, LIST_CHUNK)
        return LIST % (tuple(sizes[:-1]), sizes[-1])
    raise ValueError(family)


# v0 .. v(n-1) are built from the end, a chunk at a time. A chunk ends by walking its chain on the core and leaving a stub whose d0 is
# the last cell the walk reached (an atom); the next chunk's last value rests on the stub. The last chunk walks and raises the flags.
REACH = '''def program(b):
    C, D = b.atom("C"), b.atom("D")
    b.out("first_on_C", "first_on_D")
    tail = C
    for sz in %r:
        h = tail
        for i in range(sz):
            h = b.node(d0=h)
        t = b.var()
        with b.walk(h, "d0") as c:
            b.assign(t, c)
        tail = b.new()
        b.set(tail, "d0", t)
        b.cut(keep=[C, D, tail])
    h = tail
    for i in range(%d):
        h = b.node(d0=h)
    with b.walk(h, "d0") as c:
        with b.if_same(c, C):
            b.raise_flag("first_on_C")
        with b.if_same(c, D):
            b.raise_flag("first_on_D")
'''

# Two lists, built from the head in chunks. A chunk that is not the last ends in two pad cells (so that the test for "second to last" cannot
# fire inside it); the next chunk replaces them by linking its head to the last cell kept (lp, lq; cells with no value stand for "before the
# head" in the first chunk). Every chunk walks both lists in step on the core and tests what it reads.
LIST = '''def program(b):
    A, B = b.atom("A"), b.atom("B")
    b.out("differ_last2", "differ_0")
    lp, lq = b.new(), b.new()
    for sz in %r:
        pad = b.node(next=b.new())
        hp = hq = pad
        for i in range(sz):
            hp = b.node(value=A, next=hp)
            hq = b.node(value=A, next=hq)
            if i == 0:
                ep, eq = hp, hq
        b.set(lp, "next", hp)
        b.set(lq, "next", hq)
        with b.if_null(b.get(lp, "value")):
            with b.if_differ(b.get(hp, "value"), b.get(hq, "value")):
                b.raise_flag("differ_0")
        with b.walk_pair(hp, hq, "next") as (x, y):
            n1 = b.get(x, "next")
            with b.if_not_null(n1):
                with b.if_null(b.get(n1, "next")):
                    with b.if_differ(b.get(x, "value"), b.get(y, "value")):
                        b.raise_flag("differ_last2")
        lp, lq = ep, eq
        b.cut(keep=[A, B, lp, lq])
    hp = hq = None
    for i in range(%d):
        hp = b.node(value=A, next=hp)
        hq = b.node(value=B if i == 1 else A, next=hq)
    b.set(lp, "next", hp)
    b.set(lq, "next", hq)
    with b.if_null(b.get(lp, "value")):
        with b.if_differ(b.get(hp, "value"), b.get(hq, "value")):
            b.raise_flag("differ_0")
    with b.walk_pair(hp, hq, "next") as (x, y):
        n1 = b.get(x, "next")
        with b.if_not_null(n1):
            with b.if_null(b.get(n1, "next")):
                with b.if_differ(b.get(x, "value"), b.get(y, "value")):
                    b.raise_flag("differ_last2")
'''
