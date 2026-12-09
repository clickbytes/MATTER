def program(b):
    S1 = b.atom("S1")
    S2 = b.atom("S2")
    YES = b.atom("YES")
    c1 = b.new()
    q2 = b.node(scope=S1)
    q3 = b.node(scope=S2, designed=YES)
    q4 = b.node(scope=S1, found=YES)
    c2 = b.node(search=q2)
    c3 = b.node(search=q3)
    c4 = b.node(search=q4)
    ask = b.node(scope=S2)
    b.out("c1_unknown", "c2_absent_in_scope", "c3_measured_negative", "c4_found",
          "c2_measured_negative", "c3_absent_in_scope", "c4_unknown",
          "c2_holds_in_asked_scope", "c3_holds_in_asked_scope")
    ask_scope = b.get(ask, "scope")

    # c1: no search at all
    with b.if_null(b.get(c1, "search")):
        b.raise_flag("c1_unknown")

    # c2
    sr2 = b.get(c2, "search")
    with b.if_not_null(sr2):
        f2 = b.get(sr2, "found")
        with b.if_null(f2):
            d2 = b.get(sr2, "designed")
            with b.if_null(d2) as nd2:
                b.raise_flag("c2_absent_in_scope")
            with nd2.otherwise():
                b.raise_flag("c2_measured_negative")
        with b.if_same(b.get(sr2, "scope"), ask_scope):
            b.raise_flag("c2_holds_in_asked_scope")

    # c3
    sr3 = b.get(c3, "search")
    with b.if_not_null(sr3):
        f3 = b.get(sr3, "found")
        with b.if_null(f3):
            d3 = b.get(sr3, "designed")
            with b.if_null(d3) as nd3:
                b.raise_flag("c3_absent_in_scope")
            with nd3.otherwise():
                b.raise_flag("c3_measured_negative")
        with b.if_same(b.get(sr3, "scope"), ask_scope):
            b.raise_flag("c3_holds_in_asked_scope")

    # c4: has a search that is found
    with b.if_null(b.get(c4, "search")):
        b.raise_flag("c4_unknown")
    with b.if_not_null(b.get(b.get(c4, "search"), "found")):
        b.raise_flag("c4_found")
