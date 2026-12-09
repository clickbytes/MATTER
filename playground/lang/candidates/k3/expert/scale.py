def source(family, n):
    if family == "reach":
        s = "atom C D\n"
        for i in range(n):
            s += "node v%d d0=%s\n" % (i, "v%d" % (i + 1) if i < n - 1 else "C")
        s += "flag first_on_C = reach(v0, C, via d0)\nflag first_on_D = reach(v0, D, via d0)\n"
        return s
    if family == "list":
        s = "atom A B\n"
        for L in "pq":
            for i in range(n):
                v = "B" if (L == "q" and i == n - 2) else "A"
                s += "node %s%d value=%s%s\n" % (L, i, v, " next=%s%d" % (L, i + 1) if i < n - 1 else "")
        path = lambda k: ".next" * k
        s += "flag differ_last2 = not same(p0%s.value, q0%s.value)\n" % (path(n - 2), path(n - 2))
        s += "flag differ_0 = not same(p0.value, q0.value)\n"
        return s
    raise ValueError(family)
