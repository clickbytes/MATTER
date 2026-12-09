def program(b):
    # field names are shared between kinds of node (4 labels): a = id / taken_by / superseded_by / forbids, b = lab, c = action
    EDIT, PATCH = b.atom("EDIT"), b.atom("PATCH")
    r3 = b.new()
    r2 = b.node(a=r3)
    r1 = b.node(a=r2)
    id7, id8 = b.node(a=r1), b.new()
    labD, labA = b.node(a=EDIT), b.new()
    plans = [b.node(a=id7, b=labD, c=EDIT), b.node(a=id8, b=labD, c=PATCH), b.node(a=id8, b=labA, c=EDIT)]
    b.out(*["plan%d_%s" % (i, s) for i in (1, 2, 3) for s in ("id_taken", "breaks_rule")], "r1_live", "r2_live", "r3_live")
    for i, p in enumerate(plans, 1):
        with b.if_not_null(b.get(p, "a", "a")):
            b.raise_flag("plan%d_id_taken" % i)
        with b.if_same(b.get(p, "c"), b.get(p, "b", "a")):
            b.raise_flag("plan%d_breaks_rule" % i)
    for i, r in enumerate((r1, r2, r3), 1):
        with b.if_null(b.get(r, "a")):
            b.raise_flag("r%d_live" % i)
