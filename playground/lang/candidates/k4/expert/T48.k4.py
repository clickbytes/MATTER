def program(b):
    n = b.nodes("a", "b", "c", "e", "f", "g")
    b.set(n["a"], "d0", n["b"])
    b.set(n["b"], "d0", n["c"])
    b.set(n["c"], "d0", n["a"])
    b.set(n["e"], "d0", n["f"])
    b.set(n["g"], "d0", n["e"])
    b.set(n["g"], "d1", n["b"])
    ps = ["a_c", "e_f", "f_e", "g_a", "e_a"]
    b.out(*["refuse_" + p for p in ps])
    for p in ps:
        with b.reach(n[p[0]], via=["d0", "d1", "d2"], mark="m") as x:
            with b.if_same(x, n[p[2]]):
                b.raise_flag("refuse_" + p)
