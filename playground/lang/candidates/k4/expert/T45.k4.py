def program(b):
    F, G = b.atoms("F", "G").values()
    s = [b.node(d0=F)]
    s += [b.node(d0=s[0]), b.new()]
    s += [b.node(d0=s[1], d1=G), b.node(d0=G)]
    b.out(*["stale_s%d" % i for i in range(1, 6)])
    for i in range(5):
        with b.reach(s[i], via=["d0", "d1", "d2"], mark="m") as n:
            with b.if_same(n, F):
                b.raise_flag("stale_s%d" % (i + 1))
