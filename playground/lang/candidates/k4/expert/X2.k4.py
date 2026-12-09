def program(b):
    c = b.atoms("FS", "FS1", "FS2", "FS3", "U")
    u1 = b.node(d0=c["FS1"], d1=c["U"])
    u2 = b.node(d0=u1, d1=c["FS3"])
    u3 = b.node(d0=u2, d1=c["U"])
    u4 = b.node(d0=u3, d1=c["FS2"])
    u5 = b.node(d0=u4)
    w1, w2 = b.node(d1=c["FS"]), b.node(d1=c["FS1"])
    b.set(w1, "d0", w2)
    b.set(w2, "d0", w1)
    b.out(*[v + "_on_" + k for v in ("u5", "w1") for k in c])
    for v, r in (("u5", u5), ("w1", w1)):
        with b.reach(r, via=["d0", "d1", "d2"], mark="m") as n:
            for k in c:
                with b.if_same(n, c[k]):
                    b.raise_flag(v + "_on_" + k)
