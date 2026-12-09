def program(b):
    u1 = b.new()
    u2 = b.new()
    u3 = b.new()
    u4 = b.new()
    e1 = b.node(fixes=u1)
    e2 = b.node(fixes=u2)
    e3 = b.node(fixes=u3)
    b.set(e3, "follows_from", e1)
    e4 = b.node(fixes=u2)
    b.out("free_u1", "free_u2", "free_u3", "free_u4")
    for name, U in (("u1", u1), ("u2", u2), ("u3", u3), ("u4", u4)):
        fixed = b.var()
        for e in (e1, e2, e3, e4):
            with b.if_null(b.get(e, "follows_from")):
                with b.if_same(b.get(e, "fixes"), U):
                    b.assign(fixed, U)
        with b.if_null(fixed):
            b.raise_flag("free_" + name)
