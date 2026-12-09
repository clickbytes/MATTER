def program(b):
    n = b.nodes("A", "B", "C", "D", "E", "X", "Y", "Z")
    for p, f, q in (("A", "d0", "X"), ("B", "d0", "A"), ("C", "d0", "Y"), ("D", "d0", "Z"), ("D", "d1", "Y")):
        b.set(n[p], f, n[q])
    ps = ["A_B", "A_C", "C_D", "B_D", "A_E", "D_E"]
    b.out(*["shared_" + p for p in ps])
    for p in ps:
        with b.reach(n[p[0]], via=["d0", "d1"], mark="m") as x:
            with b.reach(n[p[2]], via=["d0", "d1"], mark="k") as y:
                with b.if_same(x, y):
                    b.raise_flag("shared_" + p)
