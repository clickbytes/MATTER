"""Scaling programs for K2. A single run holds 32 entities and K2 has no chunks, so reach goes to n = 29 and list to n = 14."""


def source(family, n):
    if family == "reach":
        if n > 29:
            raise ValueError("reach: %d values and 3 more entities do not fit in 32 entities (K2 has no chunks)" % n)
        nodes = " ".join("node v%d { d0: %s }" % (i, "v%d" % (i + 1) if i < n - 1 else "C") for i in range(n))
        return ("atom C, D\n%s\nflag first_on_C, first_on_D\n"
                "reach1(v0, C, d0, d1) { raise first_on_C }\nreach1(v0, D, d0, d1) { raise first_on_D }\n" % nodes)
    if family == "list":
        if n > 14:
            raise ValueError("list: 2*%d cells and 3 more entities do not fit in 32 entities (K2 has no chunks)" % n)
        def lst(c, bad):
            return " ".join("node %s%d { value: %s%s }" % (c, i, "B" if i == bad else "A", ", next: %s%d" % (c, i + 1) if i < n - 1 else "")
                            for i in range(n))
        return ("atom A, B\n%s\n%s\nflag differ_last2, differ_0\n"
                "if p0.value != q0.value { raise differ_0 }\n"
                "loop { if p0.next.next == null { break }  p0 = p0.next  q0 = q0.next }\n"
                "if p0.value != q0.value { raise differ_last2 }\n" % (lst("p", -1), lst("q", n - 2)))
    raise ValueError(family)
