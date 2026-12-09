def program(b):
    u = b.nodes("u1", "u2", "u3", "u4")
    e1 = b.node(fixes=u["u1"])
    e2 = b.node(fixes=u["u2"])
    e3 = b.node(fixes=u["u3"], follows_from=e1)
    e4 = b.node(fixes=u["u2"])
    b.out(*["free_" + k for k in u])
    for k in u:
        hit = b.var()
        for e in (e1, e2, e3, e4):
            with b.if_null(b.get(e, "follows_from")):
                f = b.get(e, "fixes")
                with b.if_same(f, u[k]):
                    b.assign(hit, f)
        with b.if_null(hit):
            b.raise_flag("free_" + k)
