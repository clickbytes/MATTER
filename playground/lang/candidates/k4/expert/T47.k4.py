def program(b):
    S1, S2, YES = b.atom("S1"), b.atom("S2"), b.atom("YES")
    q2 = b.node(scope=S1)
    q3 = b.node(scope=S2, designed=YES)
    q4 = b.node(scope=S1, found=YES)
    c = {"c1": b.new(), "c2": b.node(search=q2), "c3": b.node(search=q3), "c4": b.node(search=q4)}
    ask = b.node(scope=S2)
    fl = ["c1_unknown", "c2_absent_in_scope", "c3_measured_negative", "c4_found", "c2_measured_negative",
          "c3_absent_in_scope", "c4_unknown", "c2_holds_in_asked_scope", "c3_holds_in_asked_scope"]
    b.out(*fl)
    for f in fl:
        k, st = f.split("_", 1)
        s = b.get(c[k], "search")
        if st == "unknown":
            with b.if_null(s):
                b.raise_flag(f)
        elif st == "holds_in_asked_scope":
            with b.if_same(b.get(s, "scope"), b.get(ask, "scope")):
                b.raise_flag(f)
        elif st == "found":
            with b.if_not_null(b.get(s, "found")):
                b.raise_flag(f)
        else:
            with b.if_null(b.get(s, "found")):
                with b.if_not_null(s):
                    with b.if_same(b.get(s, "designed"), YES if st == "measured_negative" else None):
                        b.raise_flag(f)
