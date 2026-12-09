def program(b):
    FS = b.atom("FS")
    FS1 = b.atom("FS1")
    FS2 = b.atom("FS2")
    FS3 = b.atom("FS3")
    U = b.atom("U")
    u1 = b.node(d0=FS1, d1=U)
    u2 = b.node(d0=u1, d1=FS3)
    u3 = b.node(d0=u2, d1=U)
    u4 = b.node(d0=u3, d1=FS2)
    u5 = b.node(d0=u4)
    w1 = b.new()
    w2 = b.node(d0=w1, d1=FS1)
    b.set(w1, "d0", w2)
    b.set(w1, "d1", FS)
    b.out("u5_on_FS", "u5_on_FS1", "u5_on_FS2", "u5_on_FS3", "u5_on_U",
          "w1_on_FS", "w1_on_FS1", "w1_on_FS2", "w1_on_FS3", "w1_on_U")
    for name, root in (("u5", u5), ("w1", w1)):
        with b.reach(root, via=["d0", "d1"], mark="seen") as node:
            for cname, C in (("FS", FS), ("FS1", FS1), ("FS2", FS2), ("FS3", FS3), ("U", U)):
                with b.if_same(node, C):
                    b.raise_flag(name + "_on_" + cname)
