def program(b):
    YES = b.atom("YES")
    NO = b.atom("NO")
    BEFORE = b.atom("BEFORE")
    p1 = b.node(in_S=YES, in_S1=NO)
    p2 = b.node(in_S=BEFORE, in_S1=BEFORE, in_S2=BEFORE)
    p3 = b.node(in_S=BEFORE)
    p4 = b.node(in_S1=NO, in_S2=NO)
    b.out("p1_depends", "p1_same", "p1_one_frame",
          "p2_depends", "p2_same", "p2_one_frame",
          "p3_depends", "p3_same", "p3_one_frame",
          "p4_depends", "p4_same", "p4_one_frame")
    for name, P in (("p1", p1), ("p2", p2), ("p3", p3), ("p4", p4)):
        first = b.var()
        multi = b.var()
        differ = b.var()
        for f in ("in_S", "in_S1", "in_S2"):
            v = b.get(P, f)
            with b.if_not_null(v):
                with b.if_null(first) as none_yet:
                    b.assign(first, v)
                with none_yet.otherwise():
                    b.assign(multi, v)
                    with b.if_differ(v, first):
                        b.assign(differ, v)
        with b.if_not_null(first):
            with b.if_null(multi):
                b.raise_flag(name + "_one_frame")
        with b.if_not_null(multi):
            with b.if_null(differ):
                b.raise_flag(name + "_same")
        with b.if_not_null(differ):
            b.raise_flag(name + "_depends")
