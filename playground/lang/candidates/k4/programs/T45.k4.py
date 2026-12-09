def program(b):
    F, G = b.atom("F"), b.atom("G")
    s1 = b.node(d0=F)
    s2 = b.node(d0=s1)
    s3 = b.new()
    s4 = b.node(d0=s2, d1=G)
    s5 = b.node(d0=G)
    b.out("stale_s1", "stale_s2", "stale_s3", "stale_s4", "stale_s5")
    for name, n in (("s1", s1), ("s2", s2), ("s3", s3), ("s4", s4), ("s5", s5)):
        with b.reach(n, via=["d0", "d1", "d2"], mark="seen") as node:
            with b.if_same(node, F):
                b.raise_flag("stale_" + name)
