def program(b):
    a = b.atoms("EMPTY", "MASS", "LITERAL", "BYMETER", "POLE", "RUNNING")
    spec = [("EMPTY", "LITERAL"), ("EMPTY", "LITERAL"), ("EMPTY", "BYMETER"), ("MASS", "POLE"), ("MASS", "RUNNING"), ("MASS", "RUNNING")]
    c = []
    prev = None
    for t, s in spec:
        prev = b.node(term=a[t], sense=a[s], **{"from": prev})
        c.append(prev)
    b.out(*["switch_c%d" % i for i in range(2, 7)])
    for i in range(1, 6):
        p = b.get(c[i], "from")
        with b.if_same(b.get(c[i], "term"), b.get(p, "term")):
            with b.if_differ(b.get(c[i], "sense"), b.get(p, "sense")):
                b.raise_flag("switch_c%d" % (i + 1))
