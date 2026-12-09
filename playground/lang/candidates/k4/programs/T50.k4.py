def program(b):
    E = b.new()
    X = b.new()
    Y = b.new()
    Z = b.new()
    A = b.node(d0=X)
    B = b.node(d0=A)
    C = b.node(d0=Y)
    D = b.node(d0=Z, d1=Y)
    b.out("shared_A_B", "shared_A_C", "shared_C_D", "shared_B_D", "shared_A_E", "shared_D_E")
    for name, p, q in (("A_B", A, B), ("A_C", A, C), ("C_D", C, D),
                       ("B_D", B, D), ("A_E", A, E), ("D_E", D, E)):
        with b.reach(p, via=["d0", "d1"], mark="mp") as n:
            with b.reach(q, via=["d0", "d1"], mark="mq") as m:
                with b.if_same(n, m):
                    b.raise_flag("shared_" + name)
