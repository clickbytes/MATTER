def program(b):
    STD1 = b.atom("STD1")
    STD2 = b.atom("STD2")
    r1 = b.node(d0=STD1)
    r2 = b.node(d0=STD2)
    r3 = b.node(d0=r1, d1=STD2)
    r4 = b.node(d0=r3)
    r5 = b.node(d0=r2)
    r6 = b.node(d0=r4, d1=r5)
    b.out("review_r1", "review_r2", "review_r3", "review_r4", "review_r5", "review_r6")
    for name, r in (("r1", r1), ("r2", r2), ("r3", r3), ("r4", r4), ("r5", r5), ("r6", r6)):
        with b.reach(r, via=["d0", "d1", "d2"], mark="seen") as node:
            with b.if_same(node, STD1):
                b.raise_flag("review_" + name)
