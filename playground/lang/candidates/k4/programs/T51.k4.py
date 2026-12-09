def program(b):
    m172 = b.atom("m172")
    aMS = b.atom("aMS")
    L2 = b.atom("L2")
    L3 = b.atom("L3")
    v7 = b.atom("v7")
    defA = b.atom("defA")
    defB = b.atom("defB")
    u1 = b.atom("u1")
    p5 = b.node(value=u1)
    p4 = b.node(value=defA, next=p5)
    p3 = b.node(value=v7, next=p4)
    p2 = b.node(value=L2, next=p3)
    p1 = b.node(value=aMS, next=p2)
    p0 = b.node(value=m172, next=p1)
    q5 = b.node(value=u1)
    q4 = b.node(value=defB, next=q5)
    q3 = b.node(value=v7, next=q4)
    q2 = b.node(value=L3, next=q3)
    q1 = b.node(value=aMS, next=q2)
    q0 = b.node(value=m172, next=q1)
    b.out("differ_0", "differ_1", "differ_2", "differ_3", "differ_4", "differ_5",
          "first_0", "first_1", "first_2", "first_3", "first_4", "first_5")
    first = b.var()
    pc = p0
    qc = q0
    for i in range(6):
        vp = b.get(pc, "value")
        vq = b.get(qc, "value")
        with b.if_differ(vp, vq):
            b.raise_flag("differ_" + str(i))
            with b.if_null(first):
                b.raise_flag("first_" + str(i))
                b.assign(first, vp)
        pc = b.get(pc, "next")
        qc = b.get(qc, "next")
