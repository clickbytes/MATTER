def program(b):
    FIT = b.atom("FIT")
    GATE = b.atom("GATE")
    k1 = b.node(d0=GATE)
    k2 = b.node(d0=FIT)
    k3 = b.node(d0=k1, d1=k2)
    k4 = b.node(d0=k2)
    k5 = b.node(d0=k3)
    k6 = b.new()
    b.out("conditional_k1", "conditional_k2", "conditional_k3",
          "conditional_k4", "conditional_k5", "conditional_k6")
    for name, k in (("k1", k1), ("k2", k2), ("k3", k3), ("k4", k4), ("k5", k5), ("k6", k6)):
        with b.reach(k, via=["d0", "d1", "d2"], mark="seen") as node:
            with b.if_same(node, GATE):
                b.raise_flag("conditional_" + name)
