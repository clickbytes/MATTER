def program(b):
    tissue = b.new()
    organ = b.new()
    rock = b.new()
    cell = b.node(**{"in": tissue})
    b.set(tissue, "in", organ)
    m1, m2, m3 = b.node(on=cell), b.node(on=organ), b.node(on=rock)
    ks = {"k1": (cell, m1), "k2": (cell, m2), "k3": (cell, m3), "k4": (tissue, m2)}
    b.out(*[k + "_" + s for k in ks for s in ("same", "containing", "mismatch")])
    for k in ks:
        about, m = ks[k]
        k_ = b.node(about=about, by=m)
        o = b.get(k_, "by", "on")
        a = b.get(k_, "about")
        with b.if_same(o, a) as c:
            b.raise_flag(k + "_same")
        with c.otherwise():
            hit = b.var()
            with b.walk(a, "in") as x:
                with b.if_same(x, o):
                    b.assign(hit, x)
            with b.if_null(hit) as d:
                b.raise_flag(k + "_mismatch")
            with d.otherwise():
                b.raise_flag(k + "_containing")
