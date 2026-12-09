def program(b):
    v = b.atoms("L2", "L3", "aMS", "defA", "defB", "m172", "u1", "v7")
    def lst(vals):
        nxt = None
        for a in reversed(vals):
            nxt = b.node(value=v[a], next=nxt)
        return nxt
    x = b.var(lst(["m172", "aMS", "L2", "v7", "defA", "u1"]))
    y = b.var(lst(["m172", "aMS", "L3", "v7", "defB", "u1"]))
    b.out(*["differ_%d" % i for i in range(6)], *["first_%d" % i for i in range(6)])
    seen = b.var()
    for i in range(6):
        a = b.get(x, "value")
        with b.if_differ(a, b.get(y, "value")):
            b.raise_flag("differ_%d" % i)
            with b.if_null(seen):
                b.raise_flag("first_%d" % i)
                b.assign(seen, x)
        b.get_into(x, x, "next")
        b.get_into(y, y, "next")
