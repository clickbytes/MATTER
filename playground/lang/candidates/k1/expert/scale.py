"""K1 programs for the two scaling families. One run holds 32 entities and K1 has no chunks, so `source` refuses the sizes that do not fit."""


def source(family, n):
    if family == "reach":
        # entities: C, D, n values and one result entity
        if n + 3 > 32:
            raise ValueError("reach n=%d needs %d entities, a run holds 32 (K1 has no chunks)" % (n, n + 3))
        L = ["schema v { d0 }", "atom C, D", "out first_on_C, first_on_D"]
        nxt = "C"
        for i in range(n - 1, 0, -1):
            L += ["let v%d = new" % i, "v%d.d0 = %s" % (i, nxt)]
            nxt = "v%d" % i
        L += ["let c = new", "c.d0 = %s" % nxt,
              "loop:", "c = c.d0", "if c == null goto end", "if c == C goto hc", "if c == D goto hd", "goto loop",
              "hc:", "raise first_on_C", "goto loop", "hd:", "raise first_on_D", "goto loop", "end:"]
    elif family == "list":
        # entities: A, B, 2n cells and one result entity
        if 2 * n + 3 > 32:
            raise ValueError("list n=%d needs %d entities, a run holds 32 (K1 has no chunks)" % (n, 2 * n + 3))
        L = ["schema c { value, next }", "atom A, B", "out differ_last2, differ_0"]
        for i in range(n - 1, -1, -1):
            for nm in "pq":
                name = nm if i == 0 else "%s%d" % (nm, i)
                L += ["let %s = new" % name, "%s.value = %s" % (name, "B" if (nm == "q" and i == n - 2) else "A")]
                if i < n - 1:
                    L.append("%s.next = %s%d" % (name, nm, i + 1))
        L += ["let a = p.value", "let b = q.value", "if a == b goto s0", "raise differ_0", "s0:",
              "loop:", "let x = p.next", "let y = x.next", "if y == null goto last", "p = x", "q = q.next", "goto loop",
              "last:", "a = p.value", "b = q.value", "if a == b goto end", "raise differ_last2", "end:"]
    else:
        raise ValueError("unknown family %r" % family)
    return "\n".join(L) + "\n"
