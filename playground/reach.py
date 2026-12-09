"""Which conventions does a value rest on? A program for the core that reads a graph of dependences with a loop and a visited mark, with no operation
beyond the six, so that the depth is not bounded by the program's text (the bound of three of the reader of Q-0028, C-0079).

The graph: each value is an entity whose labels 0 to 2 hold its dependences (values or conventions); label 3 is the PARENT, which is also the visited mark
(null means not visited; the root is its own parent). A convention is an entity too, held in a register r1..r6 and compared by identity. The reader is a
depth-first search that goes down by an unvisited dependence and comes back by the parent, finding which label it came from by comparing; it marks each
convention it enters on two result entities. Cycles end, because a visited node is not entered again.

    text, res = reach_program(graph, convs, root)       # convs: up to six names, in the order of the marks; graph: node -> up to three dependences
    reading = decode(state, convs, res)                  # the names marked
    text = unrolled_program(graph, convs, root, depth)   # the control: a reader that reads DEPTH levels and no more
"""

POOL = ["r8", "r9", "r10", "r11", "r12"]
ROOT, TOK, R1, R2 = "r15", "r7", "r13", "r14"
FAN = 3


def _plan(graph, convs, root):
    """Postorder of the values reachable from ROOT (dependences first); an edge back to a node on the path is deferred (a cycle)."""
    order, deferred, state = [], [], {}

    def visit(v):
        state[v] = "open"
        for lab, d in enumerate(graph[v]):
            if d in convs:
                continue
            if d not in state:
                visit(d)
            elif state[d] == "open":
                deferred.append((v, lab, d))
        state[v] = "done"
        order.append(v)
    visit(root)
    for v in order:
        if len(graph[v]) > FAN:
            raise ValueError("%s has %d dependences; the reader reads %d" % (v, len(graph[v]), FAN))
    return order, deferred


def build_lines(graph, convs, root):
    """The lines that build the subgraph reachable from ROOT, with registers reused once a node is no longer needed. Returns (lines, reg_of)."""
    if len(convs) > 6:
        raise ValueError("at most six conventions")
    order, deferred = _plan(graph, convs, root)
    last = {}
    for i, v in enumerate(order):
        for d in graph[v]:
            last[d] = i
    keep_to_end = {x for e in deferred for x in (e[0], e[2])}
    lines = ["NEW r%d" % (k + 1) for k in range(len(convs))] + ["NEW %s" % TOK]
    reg = {c: "r%d" % (k + 1) for k, c in enumerate(convs)}
    free = list(POOL)
    for i, v in enumerate(order):
        if v == root:
            r = ROOT
        else:
            if not free:
                raise RuntimeError("out of registers building %s" % v)
            r = free.pop(0)
        lines.append("NEW %s" % r)
        reg[v] = r
        for lab, d in enumerate(graph[v]):
            if d in convs or d in reg and (v, lab, d) not in deferred:
                lines.append("SET %s %d %s" % (r, lab, reg[d]))
        for d in set(graph[v]):
            if d not in convs and d != root and last.get(d) == i and d not in keep_to_end and reg[d] not in free:
                free.append(reg[d])
        if v != root and v not in last and v not in keep_to_end:
            free.append(r)
    for v, lab, d in deferred:
        lines.append("SET %s %d %s" % (reg[v], lab, reg[d]))
    return lines, reg


def _mark(reg, convs, tag):
    out = []
    for k in range(len(convs)):
        target, lab = (R1, k) if k < 4 else (R2, k - 4)
        out += ["JEQ %s r%d hit%s%d" % (reg, k + 1, tag, k), "JMP nx%s%d" % (tag, k), "hit%s%d: SET %s %d %s" % (tag, k, target, lab, TOK), "nx%s%d:" % (tag, k)]
    return out


def reach_program(graph, convs, root):
    lines, reg = build_lines(graph, convs, root)
    lines += ["NEW %s" % R1, "NEW %s" % R2, "SET %s 3 %s" % (ROOT, ROOT), "COPY r8 %s" % ROOT, "enter:"]
    lines += _mark("r8", convs, "e")
    for i, nxt in enumerate(["try1", "try2", "back"]):
        if i:
            lines.append("try%d:" % i)
        lines += ["GET r9 r8 %d" % i, "JEQ r9 r0 %s" % nxt, "GET r10 r9 3", "JEQ r10 r0 down"]
    lines += ["back:", "GET r11 r8 3", "JEQ r11 r8 done", "COPY r12 r8", "COPY r8 r11", "GET r10 r8 0", "JEQ r10 r12 try1", "GET r10 r8 1", "JEQ r10 r12 try2", "JMP back",
              "down:", "SET r9 3 r8", "COPY r8 r9", "JMP enter", "done:", "HALT"]
    return "\n".join(lines) + "\n", (R1, R2)


def unrolled_program(graph, convs, root, depth):
    """The control: the reader of Q-0028, DEPTH levels read by straight-line code, and no more."""
    lines, reg = build_lines(graph, convs, root)
    lines += ["NEW %s" % R1, "NEW %s" % R2]
    temps = ["r8", "r9", "r10", "r11", "r12"]
    n = [0]

    def level(src, d):
        for i in range(FAN):
            t = temps[d - 1]
            lines.append("GET %s %s %d" % (t, src, i))
            n[0] += 1
            lines.extend(_mark(t, convs, "u%d" % n[0]))
            if d < depth:
                level(t, d + 1)
    level(ROOT, 1)
    lines.append("HALT")
    return "\n".join(lines) + "\n", (R1, R2)


def decode(state, convs, res):
    """The conventions marked, from a final state {regs, relations}; RES is the pair of result registers."""
    regs, rows = state["regs"], state["relations"]
    r1, r2 = rows[regs[int(res[0][1:])] - 1], rows[regs[int(res[1][1:])] - 1]
    return [c for k, c in enumerate(convs) if (r1[k] if k < 4 else r2[k - 4])]
