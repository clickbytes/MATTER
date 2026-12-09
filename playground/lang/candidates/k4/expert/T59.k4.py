def program(b):
    STD1, STD2 = b.atom("STD1"), b.atom("STD2")
    r1, r2 = b.node(d0=STD1), b.node(d0=STD2)
    r3 = b.node(d0=r1, d1=STD2)
    r4, r5 = b.node(d0=r3), b.node(d0=r2)
    r = [r1, r2, r3, r4, r5, b.node(d0=r4, d1=r5)]
    b.out(*["review_r%d" % i for i in range(1, 7)])
    for i in range(6):
        with b.reach(r[i], via=["d0", "d1", "d2"], mark="m") as n:
            with b.if_same(n, STD1):
                b.raise_flag("review_r%d" % (i + 1))
