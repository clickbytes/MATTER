def program(b):
    MEDLINE = b.atom("MEDLINE")
    EMBASE = b.atom("EMBASE")
    RCT = b.atom("RCT")
    Y2024 = b.atom("Y2024")
    Y2020 = b.atom("Y2020")
    YES = b.atom("YES")
    sA = b.node(db=MEDLINE, rule=RCT, date=Y2024)
    sB = b.node(db=MEDLINE, rule=RCT, date=Y2024)
    sC = b.node(db=EMBASE, rule=RCT, date=Y2024)
    sD = b.node(db=MEDLINE, rule=RCT, date=Y2020)
    n1 = b.node(scope=sA)
    n2 = b.node(scope=sA, designed=YES)
    r1 = b.node(null=n1, asked=sB)
    r2 = b.node(null=n1, asked=sC)
    r3 = b.node(null=n1, asked=sD)
    r4 = b.node(null=n2, asked=sB)
    b.out("r1_holds", "r2_holds", "r3_holds", "r4_holds", "n1_shown_absent", "n2_shown_absent")
    for name, r in (("r1", r1), ("r2", r2), ("r3", r3), ("r4", r4)):
        sc = b.get(b.get(r, "null"), "scope")
        asked = b.get(r, "asked")
        with b.if_same(b.get(sc, "db"), b.get(asked, "db")):
            with b.if_same(b.get(sc, "rule"), b.get(asked, "rule")):
                with b.if_same(b.get(sc, "date"), b.get(asked, "date")):
                    b.raise_flag(name + "_holds")
    for name, n in (("n1", n1), ("n2", n2)):
        with b.if_not_null(b.get(n, "designed")):
            b.raise_flag(name + "_shown_absent")
