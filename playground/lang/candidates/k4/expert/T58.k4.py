def program(b):
    # field names are shared between kinds of node (4 labels): a = db / scope / null, b = rule / designed / asked, c = date
    a = b.atoms("MEDLINE", "EMBASE", "RCT", "Y2024", "Y2020", "YES")
    def sc(d, y):
        return b.node(a=a[d], b=a["RCT"], c=a[y])
    sA, sB, sC, sD = sc("MEDLINE", "Y2024"), sc("MEDLINE", "Y2024"), sc("EMBASE", "Y2024"), sc("MEDLINE", "Y2020")
    n1, n2 = b.node(a=sA), b.node(a=sA, b=a["YES"])
    rs = [b.node(a=n1, b=sB), b.node(a=n1, b=sC), b.node(a=n1, b=sD), b.node(a=n2, b=sB)]
    b.out(*["r%d_holds" % i for i in range(1, 5)], "n1_shown_absent", "n2_shown_absent")
    for i, r in enumerate(rs, 1):
        s, t = b.get(r, "a", "a"), b.get(r, "b")
        with b.if_same(b.get(s, "a"), b.get(t, "a")):
            with b.if_same(b.get(s, "b"), b.get(t, "b")):
                with b.if_same(b.get(s, "c"), b.get(t, "c")):
                    b.raise_flag("r%d_holds" % i)
    for i, n in enumerate((n1, n2), 1):
        with b.if_not_null(b.get(n, "b")):
            b.raise_flag("n%d_shown_absent" % i)
