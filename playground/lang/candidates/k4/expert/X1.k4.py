def program(b):
    a = b.nodes(*["a%d" % i for i in range(7)], "z")
    for i in range(6):
        b.set(a["a%d" % i], "next", a["a%d" % (i + 1)])
    b.out("on_a3", "on_a6", "on_z", "last_a5", "last_a6")
    with b.walk(a["a0"], "next") as c:
        for n in ("a3", "a6", "z"):
            with b.if_same(c, a[n]):
                b.raise_flag("on_" + n)
        with b.if_null(b.get(c, "next")):
            for n in ("a5", "a6"):
                with b.if_same(c, a[n]):
                    b.raise_flag("last_" + n)
