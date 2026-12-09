def program(b):
    C1, C2 = b.atom("C1"), b.atom("C2")
    v1 = b.node(d0=C1, d1=C2)
    v2 = b.node(d0=v1)
    v4 = b.new()
    v3 = b.node(d0=v2, d1=v4)
    v5 = b.node(d0=C2)
    vs = {"v2": v2, "v3": v3, "v4": v4, "v5": v5}
    cs = {"C1": C1, "C2": C2}
    b.out(*[v + "_on_" + c for v in vs for c in cs])
    for v in vs:
        with b.reach(vs[v], via=["d0", "d1", "d2"], mark="m") as n:
            for c in cs:
                with b.if_same(n, cs[c]):
                    b.raise_flag(v + "_on_" + c)
