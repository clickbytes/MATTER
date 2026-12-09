def program(b):
    C1, C2 = b.atom("C1"), b.atom("C2")
    v1 = b.node(d0=C1, d1=C2)
    v2 = b.node(d0=v1)
    v4 = b.new()
    v3 = b.node(d0=v2, d1=v4)
    v5 = b.node(d0=C2)
    b.out("v2_on_C1", "v2_on_C2", "v3_on_C1", "v3_on_C2",
          "v4_on_C1", "v4_on_C2", "v5_on_C1", "v5_on_C2")
    for name, v in (("v2", v2), ("v3", v3), ("v4", v4), ("v5", v5)):
        with b.reach(v, via=["d0", "d1", "d2"], mark="seen") as node:
            for cname, C in (("C1", C1), ("C2", C2)):
                with b.if_same(node, C):
                    b.raise_flag(name + "_on_" + cname)
