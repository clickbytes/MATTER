"""K3, declarative: a program is data (atoms and nodes with named fields) plus queries (flags built from a small generic vocabulary).

The compiler plans (field -> label, build order, registers) and writes the assembly of the core. It never evaluates a query: every flag is raised by
instructions that read the data built on the core. See SYNTAX.md.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
import asm  # noqa: E402


class LangError(Exception):
    pass


IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
KEYWORDS = {"not", "and", "or", "null", "set", "same", "reach", "reach0", "meet", "via", "any", "every"}


def err(line, msg):
    raise LangError("line %d: %s" % (line, msg))


# ---------------------------------------------------------------------------------------------------------------- text level (templates)

def subst(text, var, val):
    return text.replace("$" + var, val)


def expand_quant(text, line):
    """any(X in a b c : body) / every(X in a b c : body) become an or / an and of the body, once per item."""
    rx = re.compile(r"\b(any|every)\(")
    while True:
        m = rx.search(text)
        if not m:
            return text
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"(": 1, ")": -1}.get(text[i], 0)
            i += 1
        if depth:
            err(line, "unbalanced parenthesis after %s(" % m.group(1))
        inner = text[m.end():i - 1]
        if ":" not in inner:
            err(line, "%s(X in a b c : condition) needs a ':'" % m.group(1))
        head, body = inner.split(":", 1)
        hm = re.fullmatch(r"\s*([A-Za-z])\s+in\s+(.+?)\s*", head)
        if not hm:
            err(line, "%s(X in a b c : condition): X is one letter" % m.group(1))
        items = hm.group(2).split()
        joiner = " or " if m.group(1) == "any" else " and "
        text = text[:m.start()] + "(" + joiner.join("(" + subst(body, hm.group(1), it) + ")" for it in items) + ")" + text[i:]


def expand_lines(source):
    """Source text -> list of (line number, text) with comments dropped and 'for' lines expanded."""
    out = []
    for no, raw in enumerate(source.splitlines(), 1):
        s = raw.split("#", 1)[0].strip()
        if not s:
            continue
        todo = [s]
        while todo:
            s = todo.pop(0)
            m = re.fullmatch(r"for\s+([A-Za-z])\s+in\s+([^:]*?)\s*:\s*(.*)", s)
            if m:
                items = m.group(2).split()
                if not items:
                    err(no, "for X in a b c : line - the list is empty")
                todo = [subst(m.group(3), m.group(1), it) for it in items] + todo
                continue
            if s.startswith("for ") or s.startswith("for\t"):
                err(no, "expected 'for X in a b c : line'")
            out.append((no, expand_quant(s, no)))
    return out


# ---------------------------------------------------------------------------------------------------------------- parsing

def tokenize(text, line):
    toks = re.findall(IDENT + r"|[(),.]|\S", text)
    for t in toks:
        if not (re.fullmatch(IDENT, t) or t in "(),."):
            err(line, "unexpected character %r in %r" % (t, text))
    return toks


class Parser:
    def __init__(self, text, line):
        self.t, self.i, self.line = tokenize(text, line), 0, line

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self, want=None):
        if self.i >= len(self.t):
            err(self.line, "the expression ends too soon")
        x = self.t[self.i]
        self.i += 1
        if want is not None and x != want:
            err(self.line, "expected %r, found %r" % (want, x))
        return x

    def expr(self):
        e = self.conj()
        while self.peek() == "or":
            self.take()
            e = ("or", e, self.conj())
        return e

    def conj(self):
        e = self.neg()
        while self.peek() == "and":
            self.take()
            e = ("and", e, self.neg())
        return e

    def neg(self):
        if self.peek() == "not":
            self.take()
            return ("not", self.neg())
        return self.atom()

    def path(self):
        root = self.take()
        if not re.fullmatch(IDENT, root) or root in KEYWORDS:
            err(self.line, "expected a name, found %r" % root)
        fields = []
        while self.peek() == ".":
            self.take()
            f = self.take()
            if not re.fullmatch(IDENT, f):
                err(self.line, "expected a field name after '.', found %r" % f)
            fields.append(f)
        return (root, tuple(fields))

    def atom(self):
        x = self.take()
        if x == "(":
            e = self.expr()
            self.take(")")
            return e
        if x in ("null", "set"):
            self.take("(")
            p = self.path()
            self.take(")")
            return (x, p)
        if x == "same":
            self.take("(")
            a = self.path()
            self.take(",")
            b = self.path()
            self.take(")")
            return ("same", a, b)
        if x in ("reach", "reach0", "meet"):
            self.take("(")
            a = self.path()
            self.take(",")
            b = self.path()
            self.take(",")
            self.take("via")
            via = []
            while self.peek() not in (")", None):
                f = self.take()
                if not re.fullmatch(IDENT, f) or f in KEYWORDS:
                    err(self.line, "expected a field name in via, found %r" % f)
                via.append(f)
            self.take(")")
            if not 1 <= len(via) <= 3:
                err(self.line, "via takes one to three fields")
            return (x, a, b, tuple(via))
        if re.fullmatch(IDENT, x) and x not in KEYWORDS:
            if self.peek() == "(":
                err(self.line, "unknown form %s(...)" % x)
            return ("ref", x)
        err(self.line, "unexpected %r" % x)

    def done(self):
        if self.i != len(self.t):
            err(self.line, "unexpected %r after the expression" % self.t[self.i])


def paths_of(e):
    """Every path of an expression."""
    k = e[0]
    if k in ("and", "or"):
        return paths_of(e[1]) + paths_of(e[2])
    if k == "not":
        return paths_of(e[1])
    if k in ("null", "set"):
        return [e[1]]
    if k == "same":
        return [e[1], e[2]]
    if k in ("reach", "reach0", "meet"):
        return [e[1], e[2]]
    return []


def walks_of(e):
    k = e[0]
    if k in ("and", "or"):
        return walks_of(e[1]) + walks_of(e[2])
    if k == "not":
        return walks_of(e[1])
    if k in ("reach", "reach0", "meet"):
        return [e]
    return []


def parse_program(source):
    decls, order, flags = {}, [], []          # decls: name -> (line, kind, {field: value}); flags: [(line, kind, name, ast)]
    names_flag = set()
    for no, text in expand_lines(source):
        w = text.split()
        head = w[0]
        if head == "atom":
            if len(w) < 2:
                err(no, "atom needs at least one name")
            for n in w[1:]:
                if not re.fullmatch(IDENT, n) or n in KEYWORDS:
                    err(no, "bad name %r" % n)
                if n in decls:
                    err(no, "%s is declared twice" % n)
                decls[n] = (no, "atom", {})
                order.append(n)
        elif head == "node":
            if len(w) < 2 or not re.fullmatch(IDENT, w[1]) or w[1] in KEYWORDS:
                err(no, "node needs a name")
            n = w[1]
            if n in decls:
                err(no, "%s is declared twice" % n)
            fields = {}
            for item in w[2:]:
                m = re.fullmatch("(%s)=(%s)" % (IDENT, IDENT), item)
                if not m:
                    err(no, "expected field=name, found %r" % item)
                if m.group(1) in fields:
                    err(no, "field %s is set twice on %s" % (m.group(1), n))
                fields[m.group(1)] = m.group(2)
            if len(fields) > 4:
                err(no, "node %s has %d fields; a node holds at most four" % (n, len(fields)))
            decls[n] = (no, "node", fields)
            order.append(n)
        elif head in ("flag", "let"):
            m = re.fullmatch(r"(flag|let)\s+(%s)\s*=\s*(.+)" % IDENT, text)
            if not m:
                err(no, "expected '%s NAME = expression'" % head)
            name = m.group(2)
            if name in names_flag:
                err(no, "%s is defined twice" % name)
            p = Parser(m.group(3), no)
            ast = p.expr()
            p.done()
            names_flag.add(name)
            flags.append((no, head, name, ast))
        else:
            err(no, "unknown statement %r (atom, node, flag, let, for)" % head)
    for name, (no, kind, fields) in decls.items():
        for f, v in fields.items():
            if v not in decls:
                err(no, "%s.%s refers to %s, which is not declared" % (name, f, v))
    defined = set()
    for no, kind, name, ast in flags:
        check_refs(ast, no, decls, defined)
        defined.add(name)
    return decls, order, flags


def check_refs(e, no, decls, defined):
    k = e[0]
    if k in ("and", "or"):
        check_refs(e[1], no, decls, defined)
        check_refs(e[2], no, decls, defined)
    elif k == "not":
        check_refs(e[1], no, decls, defined)
    elif k == "ref":
        if e[1] not in defined:
            err(no, "%s is not a flag or let defined above this line" % e[1])
    for root, _ in paths_of(e):
        if root not in decls:
            err(no, "%s is not declared (atom or node)" % root)


# ---------------------------------------------------------------------------------------------------------------- planning

def plan_labels(decls, flags):
    """Field -> label, so that fields of one node differ, and a walk reads only its own fields. Backtracking, deterministic."""
    fields, cooc = [], set()
    for name, (no, kind, fl) in decls.items():
        for f in fl:
            if f not in fields:
                fields.append(f)
        for a in fl:
            for b in fl:
                if a != b:
                    cooc.add((a, b))
    on_nodes = set(fields)
    vias, line_of = [], {}
    for no, kind, name, ast in flags:
        for w in walks_of(ast):
            for f in w[3]:
                if f not in fields:
                    fields.append(f)          # a field no node holds: it still takes a label, and every node reads null there
            vias.append(set(w[3]))
            line_of[tuple(sorted(w[3]))] = no
        for root, fs in paths_of(ast):
            for f in fs:
                if f not in fields:
                    err(no, "no node has a field %s" % f)
    typed = set()
    for no, kind, name, ast in flags:         # a step f on a node that does not declare f must not read another field's label
        for root, fs in paths_of(ast):
            cur = {root}
            for f in fs:
                nxt = set()
                for n in cur:
                    fl = decls[n][2]
                    if f in fl:
                        nxt.add(fl[f])
                    else:
                        for g in fl:
                            typed.add((f, g))
                            typed.add((g, f))
                cur = nxt
    walking = bool(vias)
    top = 3 if walking else 4
    apart = set(cooc) | typed
    for v in vias:
        for f in v:
            for g in fields:
                if g not in v:
                    apart.add((f, g))
                    apart.add((g, f))
    label = {}

    def go(i):
        if i == len(fields):
            return True
        f = fields[i]
        for l in range(top):
            if all(not ((f, g) in apart and label[g] == l) for g in label):
                label[f] = l
                if go(i + 1):
                    return True
                del label[f]
        return False
    if not go(0):
        why = "labels 0..2 (label 3 is the visited mark of a walk)" if walking else "labels 0..3"
        raise LangError("the fields %s cannot be given %s: fields of one node, and fields a walk follows against others, need different labels"
                        % (", ".join(fields), why))
    return label, walking


def build_events(decls, order, flags):
    """Names the flags mention, closed under fields; the events that build them (NEW / SET), tail first, atoms when first needed."""
    need, stack = set(), []
    for no, kind, name, ast in flags:
        for root, _ in paths_of(ast):
            stack.append(root)
    while stack:
        n = stack.pop()
        if n in need:
            continue
        need.add(n)
        stack.extend(decls[n][2].values())
    kept = [n for n in order if n in need]
    heads, state = set(), {}

    def pre(n):
        state[n] = 1
        for v in decls[n][2].values():
            if decls[v][1] == "node":
                if state.get(v) == 1:
                    heads.add(v)
                elif v not in state:
                    pre(v)
        state[n] = 2
    for n in kept:
        if decls[n][1] == "node" and n not in state:
            pre(n)
    ev, created, seen = [], set(), set()

    def ensure(n):
        if n not in created:
            created.add(n)
            ev.append(("new", n, decls[n][0]))

    def visit(n):
        seen.add(n)
        if n in heads:
            ensure(n)
        fl = decls[n][2]
        for f, v in fl.items():
            if decls[v][1] == "node" and v not in seen:
                visit(v)
        ensure(n)
        for f, v in fl.items():
            ensure(v)
            ev.append(("set", n, f, v, decls[n][0]))
    for n in kept:
        if decls[n][1] == "node" and n not in seen:
            visit(n)
    for n in kept:
        ensure(n)
    return ev, kept


# ---------------------------------------------------------------------------------------------------------------- emission

class OutOfRegisters(LangError):
    pass


class Emitter:
    def __init__(self, decls, order, flags, label, walking, mode, spill):
        self.decls, self.flags, self.label, self.walking, self.mode, self.spill = decls, flags, label, walking, mode, spill
        self.out, self.line, self.nlab = [], 0, 0
        self.uses_meet = any(w[0] == "meet" for _, _, _, a in flags for w in walks_of(a))

    # --- small helpers
    def emit(self, text):
        self.out.append((self.line, text))

    def lab(self):
        self.nlab += 1
        return "L%d" % self.nlab

    def place(self, name):
        self.out.append((self.line, name + ":"))

    def R(self, r):
        return "r%d" % r

    def take(self, n, what):
        if len(self.free) < n:
            raise OutOfRegisters("line %d: out of registers: %s needs %d scratch registers, %d are free (live names: %s)"
                                 % (self.line, what, n, len(self.free), ", ".join(sorted(self.reg)) or "none"))
        got, self.free = self.free[:n], self.free[n:]
        return got

    def give(self, regs):
        self.free = sorted(self.free + list(regs))

    # --- paths
    def load(self, path, temps):
        """The register that holds the value of PATH; a scratch register is taken only when the path has fields."""
        root, fields = path
        if root in self.reg:
            r = self.reg[root]
            if not fields:
                return r
            d = temps.pop()
            src = r
        else:                               # a name kept in the directory: read it back
            d = temps.pop()
            k, j = self.nslot[root]
            self.emit("GET %s %s %d" % (self.R(d), self.R(self.ndreg), k))
            self.emit("GET %s %s %d" % (self.R(d), self.R(d), j))
            src = d
        for f in fields:
            self.emit("GET %s %s %d" % (self.R(d), self.R(src), self.label[f]))
            src = d
        return d

    def n_temps(self, p):
        return 1 if p[1] or p[0] not in self.reg else 0

    # --- boolean code: t None = fall through when true (jump f when false); f None = fall through when false (jump t when true)
    def gen(self, e, t, f):
        k = e[0]
        if k == "and":
            if t is None:
                self.gen(e[1], None, f)
                self.gen(e[2], None, f)
            else:
                L = self.lab()
                self.gen(e[1], None, L)
                self.gen(e[2], t, None)
                self.place(L)
        elif k == "or":
            if f is None:
                self.gen(e[1], t, None)
                self.gen(e[2], t, None)
            else:
                L = self.lab()
                self.gen(e[1], L, None)
                self.gen(e[2], None, f)
                self.place(L)
        elif k == "not":
            self.gen(e[1], f, t)
        elif k in ("null", "set"):
            regs = self.take(self.n_temps(e[1]), k)
            x = self.load(e[1], list(regs))
            self.branch_set(x, t, f, invert=(k == "null"))
            self.give(regs)
        elif k == "same":
            regs = self.take(self.n_temps(e[1]) + self.n_temps(e[2]), "same")
            tmp = list(regs)
            x = self.load(e[1], tmp)
            y = self.load(e[2], tmp)
            X, Y = self.R(x), self.R(y)
            if t is None:
                L = self.lab()
                self.emit("JEQ %s r0 %s" % (X, f))
                self.emit("JEQ %s %s %s" % (X, Y, L))
                self.emit("JEQ r0 r0 %s" % f)
                self.place(L)
            else:
                L = self.lab()
                self.emit("JEQ %s r0 %s" % (X, L))
                self.emit("JEQ %s %s %s" % (X, Y, t))
                self.place(L)
            self.give(regs)
        elif k == "ref":
            slot = self.slot[e[1]]
            (tmpr,) = self.take(1, "a flag read")
            self.read_slot(tmpr, slot)
            self.branch_set(tmpr, t, f, invert=False)
            self.give([tmpr])
        else:
            self.gen_walk(e, t, f)

    def branch_set(self, x, t, f, invert):
        """Branch on whether register X is non-null (or null when INVERT)."""
        X = self.R(x)
        truth_is_null = invert
        if t is None:                       # fall when true, jump f when false
            if truth_is_null:               # false when non-null
                L = self.lab()
                self.emit("JEQ %s r0 %s" % (X, L))
                self.emit("JEQ r0 r0 %s" % f)
                self.place(L)
            else:                           # false when null
                self.emit("JEQ %s r0 %s" % (X, f))
        else:                               # fall when false, jump t when true
            if truth_is_null:
                self.emit("JEQ %s r0 %s" % (X, t))
            else:
                L = self.lab()
                self.emit("JEQ %s r0 %s" % (X, L))
                self.emit("JEQ r0 r0 %s" % t)
                self.place(L)

    # --- result slots
    def read_slot(self, d, slot):
        k, j = slot
        if self.mode == "dir":
            self.emit("GET %s %s %d" % (self.R(d), self.R(self.dirreg), k))
            self.emit("GET %s %s %d" % (self.R(d), self.R(d), j))
        else:
            self.emit("GET %s %s %d" % (self.R(d), self.R(self.resreg[k]), j))

    def raise_slot(self, slot):
        k, j = slot
        if self.mode == "dir":
            (t,) = self.take(1, "raising a flag")
            self.emit("GET %s %s %d" % (self.R(t), self.R(self.dirreg), k))
            self.emit("SET %s %d %s" % (self.R(t), j, self.R(self.tok)))
            self.give([t])
        else:
            self.emit("SET %s %d %s" % (self.R(self.resreg[k]), j, self.R(self.tok)))

    # --- walks
    def walk_blocks(self, p, rc, rk, rt, rq, rb, labels, done, root_tok, edge_hit, visited_code, found):
        """Depth-first walk along LABELS from the root held in RC, with the parent in label 3 (the visited mark).
        Emits the try blocks, the way back (to DONE when the root is left) and the way down. Returns the label of the first try."""
        m = len(labels)
        T = ["%st%d" % (p, i) for i in range(m)]
        back, down = p + "back", p + "down"
        for i, l in enumerate(labels):
            nxt = T[i + 1] if i + 1 < m else back
            self.place(T[i])
            self.emit("GET %s %s %d" % (rk, rc, l))
            self.emit("JEQ %s r0 %s" % (rk, nxt))
            if edge_hit is not None:
                self.emit("JEQ %s %s %s" % (rk, rb, found))
            self.emit("GET %s %s 3" % (rt, rk))
            self.emit("JEQ %s r0 %s" % (rt, down))
            if visited_code is not None:
                visited_code(nxt)
        self.place(back)
        self.emit("GET %s %s 3" % (rk, rc))
        self.emit("JEQ %s %s %s" % (rk, root_tok, done))
        self.emit("COPY %s %s" % (rq, rc))
        self.emit("COPY %s %s" % (rc, rk))
        for i in range(m - 1):
            self.emit("GET %s %s %d" % (rt, rc, labels[i]))
            self.emit("JEQ %s %s %s" % (rt, rq, T[i + 1]))
        self.emit("JEQ r0 r0 %s" % back)
        self.place(down)
        self.emit("SET %s 3 %s" % (rk, rc))
        self.emit("COPY %s %s" % (rc, rk))
        self.emit("JEQ r0 r0 %s" % T[0])

    def clear_blocks(self, p, rc, rk, rt, rq, labels, root_tok, after):
        """Undo the marks of one walk: go down by children whose parent is the current node, clear a node on the way back."""
        m = len(labels)
        C = ["%sc%d" % (p, i) for i in range(m)]
        back, down = p + "cback", p + "cdown"
        for i, l in enumerate(labels):
            nxt = C[i + 1] if i + 1 < m else back
            self.place(C[i])
            self.emit("GET %s %s %d" % (rk, rc, l))
            self.emit("JEQ %s r0 %s" % (rk, nxt))
            self.emit("GET %s %s 3" % (rt, rk))
            self.emit("JEQ %s %s %s" % (rt, rc, down))
        self.place(back)
        self.emit("GET %s %s 3" % (rk, rc))
        self.emit("SET %s 3 r0" % rc)
        self.emit("JEQ %s %s %s" % (rk, root_tok, after))
        self.emit("COPY %s %s" % (rq, rc))
        self.emit("COPY %s %s" % (rc, rk))
        for i in range(m - 1):
            self.emit("GET %s %s %d" % (rt, rc, labels[i]))
            self.emit("JEQ %s %s %s" % (rt, rq, C[i + 1]))
        self.emit("JEQ r0 r0 %s" % back)
        self.place(down)
        self.emit("COPY %s %s" % (rc, rk))
        self.emit("JEQ r0 r0 %s" % C[0])

    def gen_walk(self, e, t, f):
        kind, A, B, via = e
        labels = sorted({self.label[x] for x in via})
        ntemp = self.n_temps(A) + self.n_temps(B)
        regs = self.take(ntemp + 5, kind)
        tmp = regs[:ntemp]
        rc_, rk_, rt_, rq_, rres_ = regs[ntemp:]
        rs = self.load(A, tmp)
        rb = self.load(B, tmp)
        R = self.R
        rc, rk, rt, rq, rres = R(rc_), R(rk_), R(rt_), R(rq_), R(rres_)
        S, Bn, tok = R(rs), R(rb), R(self.tok)
        p = self.lab()
        end, yes = p + "end", p + "yes"
        self.emit("COPY %s r0" % rres)
        self.emit("JEQ %s r0 %s" % (S, end))
        if kind == "reach0":
            self.emit("JEQ %s %s %s" % (S, Bn, yes))
        if kind == "meet":
            self.gen_meet(p, S, Bn, labels, rc, rk, rt, rq, rres, end)
        else:
            found, clr = p + "found", p + "clr"
            self.emit("SET %s 3 %s" % (S, tok))
            self.emit("COPY %s %s" % (rc, S))
            self.walk_blocks(p, rc, rk, rt, rq, Bn, labels, clr, tok, True, None, found)
            self.place(found)
            self.emit("COPY %s %s" % (rres, tok))
            self.emit("COPY %s %s" % (rc, S))
            self.place(clr)
            self.clear_blocks(p, rc, rk, rt, rq, labels, tok, end)
            if kind == "reach0":
                self.place(yes)
                self.emit("COPY %s %s" % (rres, tok))
        self.place(end)
        self.branch_set(rres_, t, f, invert=False)
        self.give(regs)

    def gen_meet(self, p, S1, S2, labels, rc, rk, rt, rq, rres, end):
        """A node reachable (or self) from both starts S1 and S2: walk from S1 marking, then walk from S2 and look for a mark of the first walk."""
        R, tok, tok2 = self.R, self.R(self.tok), self.R(self.tok2)
        self.emit("JEQ %s r0 %s" % (S2, end))
        self.emit("SET %s 3 %s" % (S1, tok))
        self.emit("COPY %s %s" % (rc, S1))
        q0, qroot, qfound, qclr, pclr = p + "q0", p + "qroot", p + "qfound", p + "qclr", p + "pclr"
        self.walk_blocks(p + "a", rc, rk, rt, rq, None, labels, q0, tok, None, None, None)
        self.place(q0)
        self.emit("GET %s %s 3" % (rt, S2))
        self.emit("JEQ %s r0 %s" % (rt, qroot))
        self.emit("COPY %s %s" % (rres, tok))
        self.emit("JEQ r0 r0 %s" % pclr)
        self.place(qroot)
        self.emit("SET %s 3 %s" % (S2, tok2))
        self.emit("COPY %s %s" % (rc, S2))

        def inline(nxt):
            c = self.lab()
            self.place(c)
            self.emit("JEQ %s %s %s" % (rt, tok, qfound))
            self.emit("JEQ %s %s %s" % (rt, tok2, nxt))
            self.emit("GET %s %s 3" % (rt, rt))
            self.emit("JEQ r0 r0 %s" % c)
        self.walk_blocks(p + "b", rc, rk, rt, rq, None, labels, qclr, tok2, None, inline, None)
        self.place(qfound)
        self.emit("COPY %s %s" % (rres, tok))
        self.emit("COPY %s %s" % (rc, S2))
        self.place(qclr)
        self.clear_blocks(p + "b", rc, rk, rt, rq, labels, tok2, pclr)
        self.place(pclr)
        self.emit("COPY %s %s" % (rc, S1))
        self.clear_blocks(p + "a", rc, rk, rt, rq, labels, tok, end)

    # --- the whole program
    def run(self, kept_events, kept):
        decls, flags = self.decls, self.flags
        pinned = ["tok"] + (["tok2"] if self.uses_meet else [])
        slots = {}
        for no, kind, name, ast in flags:
            slots[name] = len(slots)
        nres = (len(slots) + 3) // 4
        names_used = []
        for no, kind, name, ast in flags:
            for r, _ in paths_of(ast):
                if r not in names_used:
                    names_used.append(r)
        if self.spill:
            if len(names_used) > 16:
                raise OutOfRegisters("more than 16 names are read by flags: the name directory holds 16")
            pinned.append("nd")
            self.nslot = {n: (i // 4, i % 4) for i, n in enumerate(names_used)}
        if self.mode == "dir":
            if nres > 4:
                raise OutOfRegisters("more than 16 flags and lets: the directory entity holds four result entities")
            pinned.append("dir")
        else:
            pinned += ["res%d" % k for k in range(nres)]
        pin = {n: i + 1 for i, n in enumerate(pinned)}
        self.tok = pin["tok"]
        self.tok2 = pin.get("tok2")
        self.dirreg = pin.get("dir")
        self.ndreg = pin.get("nd")
        nsub = (len(names_used) + 3) // 4 if self.spill else 0
        self.resreg = [pin["res%d" % k] for k in range(nres)] if self.mode == "direct" else []
        self.slot = {name: (s // 4, s % 4) for name, s in slots.items()}
        self.free = list(range(len(pinned) + 1, 16))
        self.reg = {}
        entities = len(pinned) + (nres if self.mode == "dir" else 0) + nsub + sum(1 for ev in kept_events if ev[0] == "new")
        if entities > 32:
            raise LangError("%d entities are needed (%d to build, the rest the machine's own: a token and result entities) and a run holds 32; "
                            "this language does not cut a program into chunks" % (entities, entities - len(pinned) - nsub - (nres if self.mode == "dir" else 0)))
        self.line = 0
        self.emit("NEW %s" % self.R(self.tok))
        if self.tok2:
            self.emit("NEW %s" % self.R(self.tok2))
        if self.mode == "dir":
            self.emit("NEW %s" % self.R(self.dirreg))
            (t,) = self.take(1, "the result directory")
            for k in range(nres):
                self.emit("NEW %s" % self.R(t))
                self.emit("SET %s %d %s" % (self.R(self.dirreg), k, self.R(t)))
            self.give([t])
        else:
            for k in range(nres):
                self.emit("NEW %s" % self.R(self.resreg[k]))
        if self.spill:
            self.emit("NEW %s" % self.R(self.ndreg))
            (t,) = self.take(1, "the name directory")
            for k in range(nsub):
                self.emit("NEW %s" % self.R(t))
                self.emit("SET %s %d %s" % (self.R(self.ndreg), k, self.R(t)))
            self.give([t])
        # last use of every name over the events
        evs = [("build", ev) for ev in kept_events] + [("flag", fl) for fl in flags]
        last, lastbuild = {}, {}
        for i, (kind, x) in enumerate(evs):
            if kind == "build":
                used = [x[1]] if x[0] == "new" else [x[1], x[3]]
            else:
                used = [r for r, _ in paths_of(x[3])]
            for n in used:
                last[n] = i
                if kind == "build":
                    lastbuild[n] = i
        for i, (kind, x) in enumerate(evs):
            if kind == "build":
                self.line = x[-1]
                if x[0] == "new":
                    (r,) = self.take(1, "building %s" % x[1])
                    self.reg[x[1]] = r
                    self.emit("NEW %s" % self.R(r))
                else:
                    self.emit("SET %s %d %s" % (self.R(self.reg[x[1]]), self.label[x[2]], self.R(self.reg[x[3]])))
                used = [x[1]] if x[0] == "new" else [x[1], x[3]]
            else:
                no, fk, name, ast = x
                self.line = no
                L = self.lab()
                self.gen(ast, None, L)
                self.raise_slot(self.slot[name])
                self.place(L)
                used = [r for r, _ in paths_of(ast)]
            for n in sorted(set(used)):
                if self.spill and kind == "build" and n in self.nslot and lastbuild.get(n) == i:
                    (t,) = self.take(1, "storing %s in the name directory" % n)
                    k, j = self.nslot[n]
                    self.emit("GET %s %s %d" % (self.R(t), self.R(self.ndreg), k))
                    self.emit("SET %s %d %s" % (self.R(t), j, self.R(self.reg[n])))
                    self.give([t])
                    self.give([self.reg.pop(n)])
                elif last.get(n) == i and n in self.reg:
                    self.give([self.reg.pop(n)])
        self.line = 0
        outputs = {}
        if self.mode == "dir":
            regs = [r for r in range(1, 16) if r != self.dirreg][:nres]
            for k, r in enumerate(regs):
                self.emit("GET %s %s %d" % (self.R(r), self.R(self.dirreg), k))
            resreg = regs
        else:
            resreg = self.resreg
        for no, fk, name, ast in flags:
            if fk == "flag":
                k, j = self.slot[name]
                outputs[name] = [resreg[k], j]
        self.emit("HALT")
        return outputs


def compile(source):
    decls, order, flags = parse_program(source)
    if not any(fk == "flag" for _, fk, _, _ in flags):
        raise LangError("line 1: the program declares no flag")
    label, walking = plan_labels(decls, flags)
    events, kept = build_events(decls, order, flags)
    for name, (no, kind, fl) in decls.items():
        if walking and any(label[f] == 3 for f in fl):
            err(no, "internal: label 3 used with a walk")
    texts = source.splitlines()
    result, first_error = None, None
    for mode, spill in (("direct", False), ("dir", False), ("direct", True), ("dir", True)):
        em = Emitter(decls, order, flags, label, walking, mode, spill)
        try:
            outputs = em.run(events, kept)
        except OutOfRegisters as e:
            first_error = first_error or e
            continue
        result = (em, outputs, mode + (" and a name directory" if spill else ""))
        break
    if result is None:
        raise first_error
    em, outputs, mode = result
    lines = [t for _, t in em.out]
    rel = "\n".join(lines) + "\n"
    try:
        ins = asm.assemble(rel)
    except asm.AsmError as e:
        raise LangError("internal: %s" % e)
    counts = {}
    for no, t in em.out:
        if not t.endswith(":"):
            counts[no] = counts.get(no, 0) + 1
    rep = ["K3: %d instructions in all; result slots in %s mode; field labels: %s" % (
        len(ins), mode, ", ".join("%s=%d" % (f, l) for f, l in label.items()) or "none")]
    pruned = [n for n in order if n not in set(kept)]
    if pruned:
        rep.append("not built (no flag reaches them through fields): %s" % ", ".join(pruned))
    for no in sorted(counts):
        src = texts[no - 1].strip() if 0 < no <= len(texts) else "(preamble: token and result entities)"
        rep.append("line %d: %d instructions: %s" % (no, counts[no], src))
    return {"rel": rel, "outputs": outputs, "report": "\n".join(rep)}
