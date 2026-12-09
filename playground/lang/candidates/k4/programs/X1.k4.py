def program(b):
    a6 = b.new()
    a5 = b.node(next=a6)
    a4 = b.node(next=a5)
    a3 = b.node(next=a4)
    a2 = b.node(next=a3)
    a1 = b.node(next=a2)
    a0 = b.node(next=a1)
    z = b.new()
    b.out("on_a3", "on_a6", "on_z", "last_a5", "last_a6")
    with b.walk(a0, "next") as cur:
        with b.if_same(cur, a3):
            b.raise_flag("on_a3")
        with b.if_same(cur, a6):
            b.raise_flag("on_a6")
        with b.if_same(cur, z):
            b.raise_flag("on_z")
        with b.if_null(b.get(cur, "next")):
            with b.if_same(cur, a5):
                b.raise_flag("last_a5")
            with b.if_same(cur, a6):
                b.raise_flag("last_a6")
