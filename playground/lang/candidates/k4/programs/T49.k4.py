def program(b):
    organ = b.new()
    tissue = b.new()
    cell = b.new()
    b.set(tissue, "in", organ)
    b.set(cell, "in", tissue)
    rock = b.new()
    m1 = b.node(on=cell)
    m2 = b.node(on=organ)
    m3 = b.node(on=rock)
    k1 = b.node(about=cell, by=m1)
    k2 = b.node(about=cell, by=m2)
    k3 = b.node(about=cell, by=m3)
    k4 = b.node(about=tissue, by=m2)
    b.out("k1_same", "k1_containing", "k1_mismatch",
          "k2_same", "k2_containing", "k2_mismatch",
          "k3_same", "k3_containing", "k3_mismatch",
          "k4_same", "k4_containing", "k4_mismatch")
    for name, k in (("k1", k1), ("k2", k2), ("k3", k3), ("k4", k4)):
        about = b.get(k, "about")
        on = b.get(b.get(k, "by"), "on")
        hit = b.var()
        with b.if_same(on, about):
            b.raise_flag(name + "_same")
        with b.if_differ(on, about):
            with b.walk(b.get(about, "in"), "in") as cur:
                with b.if_same(cur, on):
                    b.raise_flag(name + "_containing")
                    b.assign(hit, on)
            with b.if_null(hit):
                b.raise_flag(name + "_mismatch")
