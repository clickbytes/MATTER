def program(b):
    EMPTY = b.atom("EMPTY")
    MASS = b.atom("MASS")
    LITERAL = b.atom("LITERAL")
    BYMETER = b.atom("BYMETER")
    POLE = b.atom("POLE")
    RUNNING = b.atom("RUNNING")
    c1 = b.node(term=EMPTY, sense=LITERAL)
    c2 = b.node(term=EMPTY, sense=LITERAL)
    b.set(c2, "from", c1)
    c3 = b.node(term=EMPTY, sense=BYMETER)
    b.set(c3, "from", c2)
    c4 = b.node(term=MASS, sense=POLE)
    b.set(c4, "from", c3)
    c5 = b.node(term=MASS, sense=RUNNING)
    b.set(c5, "from", c4)
    c6 = b.node(term=MASS, sense=RUNNING)
    b.set(c6, "from", c5)
    b.out("switch_c2", "switch_c3", "switch_c4", "switch_c5", "switch_c6")
    for name, c in (("c2", c2), ("c3", c3), ("c4", c4), ("c5", c5), ("c6", c6)):
        prem = b.get(c, "from")
        with b.if_same(b.get(c, "term"), b.get(prem, "term")):
            with b.if_differ(b.get(c, "sense"), b.get(prem, "sense")):
                b.raise_flag("switch_" + name)
