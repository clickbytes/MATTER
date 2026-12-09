"""K0 scaling programs. K0 has no chunks, so a run holds at most 32 entities: reach needs n + 2, list needs 2n + 2."""


def source(family, n):
    if family == "reach":
        return _reach(n)
    if family == "list":
        return _list(n)
    raise ValueError("unknown family %r" % family)


def _reach(n):
    if n + 2 > 32:
        raise ValueError("reach n=%d needs %d entities, the core holds 32 and K0 has no chunks" % (n, n + 2))
    L = ["NEW r1", "NEW r2", "NEW r3", "SET r3 0 r1"]       # r1 = C, r2 = D, r3 = v(n-1)
    prev = "r3"
    for i in range(n - 1):
        cur = ("r4", "r3")[i % 2]
        L += ["NEW " + cur, "SET %s 0 %s" % (cur, prev)]
        prev = cur
    L += ["loop:", "GET %s %s 0" % (prev, prev), "JEQ %s r0 end" % prev, "JEQ %s r1 yc" % prev, "JEQ %s r2 yd" % prev, "JMP loop",
          "end:", "HALT", "yc:", "SET r1 1 r1", "JMP loop", "yd:", "SET r2 1 r2", "JMP loop"]
    return ";! out first_on_C r1 1\n;! out first_on_D r2 1\n" + "\n".join(L) + "\n"


def _list(n):
    if 2 * n + 2 > 32:
        raise ValueError("list n=%d needs %d entities, the core holds 32 and K0 has no chunks" % (n, 2 * n + 2))
    L = ["NEW r1", "NEW r2", "NEW r3", "SET r3 0 r1", "NEW r4", "SET r4 0 r1", "SET r4 1 r3"]   # r1 = A, r2 = B, r4 = p(n-2)
    prev = "r4"
    for i in range(n - 2):
        cur = ("r3", "r5")[i % 2]
        L += ["NEW " + cur, "SET %s 0 r1" % cur, "SET %s 1 %s" % (cur, prev)]
        prev = cur
    ph = prev                                                   # p0
    L += ["COPY r9 " + ph, "NEW r6", "SET r6 0 r1", "NEW r7", "SET r7 0 r2", "SET r7 1 r6"]
    prev = "r7"
    for i in range(n - 2):
        cur = ("r6", "r8")[i % 2]
        L += ["NEW " + cur, "SET %s 0 r1" % cur, "SET %s 1 %s" % (cur, prev)]
        prev = cur
    L += ["loop:", "GET r10 r9 0", "GET r11 %s 0" % prev, "JEQ r10 r11 adv", "SET r9 2 r9", "adv:",
          "GET r9 r9 1", "GET %s %s 1" % (prev, prev), "JEQ r9 r0 end", "JMP loop", "end:", "HALT"]
    return ";! out differ_last2 r4 2\n;! out differ_0 %s 2\n" % ph + "\n".join(L) + "\n"
