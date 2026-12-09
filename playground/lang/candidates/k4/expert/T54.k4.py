def program(b):
    FIT, GATE = b.atom("FIT"), b.atom("GATE")
    k1, k2 = b.node(d0=GATE), b.node(d0=FIT)
    k3 = b.node(d0=k1, d1=k2)
    k = [k1, k2, k3, b.node(d0=k2), b.node(d0=k3), b.new()]
    b.out(*["conditional_k%d" % i for i in range(1, 7)])
    for i in range(6):
        with b.reach(k[i], via=["d0", "d1", "d2"], mark="m") as n:
            with b.if_same(n, GATE):
                b.raise_flag("conditional_k%d" % (i + 1))
