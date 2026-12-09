def program(b):
    C = b.new()
    B = b.node(d0=C)
    A = b.node(d0=B)
    b.set(C, "d0", A)
    F = b.new()
    E = b.node(d0=F)
    G = b.node(d0=E, d1=B)
    b.out("refuse_a_c", "refuse_e_f", "refuse_f_e", "refuse_g_a", "refuse_e_a")
    for name, ev, sup in (("a_c", A, C), ("e_f", E, F), ("f_e", F, E),
                          ("g_a", G, A), ("e_a", E, A)):
        with b.reach(ev, via=["d0", "d1"], mark="seen") as node:
            with b.if_same(node, sup):
                b.raise_flag("refuse_" + name)
