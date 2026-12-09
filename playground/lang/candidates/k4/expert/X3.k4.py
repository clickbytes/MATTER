def program(b):
    A = b.atoms("YES", "NO", "BEFORE")
    ps = [b.node(in_S=A["YES"], in_S1=A["NO"]), b.node(in_S=A["BEFORE"], in_S1=A["BEFORE"], in_S2=A["BEFORE"]),
          b.node(in_S=A["BEFORE"]), b.node(in_S1=A["NO"], in_S2=A["NO"])]
    b.out(*["p%d_%s" % (i, s) for i in range(1, 5) for s in ("depends", "same", "one_frame")])
    for i, p in enumerate(ps, 1):
        first, second, diff = b.var(), b.var(), b.var()
        for f in ("in_S", "in_S1", "in_S2"):
            v = b.get(p, f)
            with b.if_not_null(v):
                with b.if_null(first) as c:
                    b.assign(first, v)
                with c.otherwise():
                    b.assign(second, v)
                    with b.if_differ(first, v):
                        b.assign(diff, v)
        with b.if_not_null(first):
            with b.if_null(second) as c:
                b.raise_flag("p%d_one_frame" % i)
            with c.otherwise():
                with b.if_null(diff) as d:
                    b.raise_flag("p%d_same" % i)
                with d.otherwise():
                    b.raise_flag("p%d_depends" % i)
