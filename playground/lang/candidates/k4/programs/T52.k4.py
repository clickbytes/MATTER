def program(b):
    EDIT = b.atom("EDIT")
    PATCH = b.atom("PATCH")
    r3 = b.new()
    r2 = b.node(superseded_by=r3)
    r1 = b.node(superseded_by=r2)
    id7 = b.node(taken_by=r1)
    id8 = b.new()
    labD = b.node(forbids=EDIT)
    labA = b.new()
    plan1 = b.node(id=id7, lab=labD, action=EDIT)
    plan2 = b.node(id=id8, lab=labD, action=PATCH)
    plan3 = b.node(id=id8, lab=labA, action=EDIT)
    b.out("plan1_id_taken", "plan1_breaks_rule", "plan2_id_taken", "plan2_breaks_rule",
          "plan3_id_taken", "plan3_breaks_rule", "r1_live", "r2_live", "r3_live")
    for name, plan in (("plan1", plan1), ("plan2", plan2), ("plan3", plan3)):
        tk = b.get(b.get(plan, "id"), "taken_by")
        with b.if_not_null(tk):
            b.raise_flag(name + "_id_taken")
        forb = b.get(b.get(plan, "lab"), "forbids")
        with b.if_not_null(forb):
            with b.if_same(b.get(plan, "action"), forb):
                b.raise_flag(name + "_breaks_rule")
    for name, r in (("r1", r1), ("r2", r2), ("r3", r3)):
        with b.if_null(b.get(r, "superseded_by")):
            b.raise_flag(name + "_live")
