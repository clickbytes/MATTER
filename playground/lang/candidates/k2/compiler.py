"""K2: a small structured language over the six operations of the core.

Pipeline: tokens -> in-place macros expanded (text level, no call stack, recursion refused) -> field names given labels 0..3 ->
statements parsed into a small tree (named variables, nodes, if / loop / while) -> registers allocated by liveness -> assembly.
Nothing is evaluated here: the compiler orders, allocates and emits; every answer is found by the core reading the data.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
import asm  # noqa: E402


class LangError(Exception):
    pass


KEYWORDS = {"atom", "node", "flag", "fields", "raise", "if", "else", "loop", "while", "break", "halt", "and", "or", "not",
            "null", "new", "macro"}
TOKEN = re.compile(r"[ \t\r]+|#[^\n]*|\n|==|!=|[{}(),;.=:]|[A-Za-z_][A-Za-z0-9_]*|.")
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(['\"][0-9]+)?$")


def tokenize(src):
    out, line = [], 1
    for m in TOKEN.finditer(src):
        t = m.group(0)
        if t == "\n":
            line += 1
        elif t[0] in " \t\r#":
            pass
        elif re.match(r"[{}(),;.=:]|==|!=|[A-Za-z_]", t):
            out.append((t, line))
        else:
            raise LangError("line %d: unexpected character %r (K2 has no numbers and no operators but == and !=)" % (line, t))
    return out


def is_ident(t):
    return bool(IDENT.match(t)) and t not in KEYWORDS


# ---------------------------------------------------------------- the standard macros, written in K2 (see SYNTAX.md)

def _prelude():
    def edge_scan(n, goal):
        s = ""
        for i in range(n):
            s += "      t = cur.f%d\n" % i
            if goal:
                s += "      if t == goal { hit = t  break }\n"
            s += "      if %st != null and t.mark == null { nx = t }\n" % ("nx == null and " if i else "")
        return s

    def clear_scan(n):
        s = ""
        for i in range(n):
            s += "      t = cur.f%d\n" % i
            s += "      if %st != null and t != cur and t.mark == cur { nx = t }\n" % ("nx == null and " if i else "")
        return s

    def mark_pass(n, goal):
        return ("    start.mark = start\n    cur = start\n    loop {\n      nx = null\n" + edge_scan(n, goal) +
                "      if nx != null { nx.mark = cur  cur = nx }\n      else { if cur == start { break }  cur = cur.mark }\n    }\n")

    def clear_pass(n):
        return ("    cur = start\n    loop {\n      nx = null\n" + clear_scan(n) +
                "      if nx != null { cur = nx }\n      else { p = cur.mark  cur.mark = null  if cur == start { break }  cur = p }\n    }\n")

    text = "macro walk(start, .next, p, body) {\n  p = start\n  while p != null { body  p = p.next }\n}\n"
    for n in (1, 2, 3):
        fs = ", ".join(".f%d" % i for i in range(n))
        text += "macro reach%d(start, goal, %s, .mark, then) {\n  hit = null\n  if start != null {\n%s%s  }\n  if hit != null then\n}\n" % (
            n, fs, mark_pass(n, True), clear_pass(n))
        text += "macro mark_reach%d(start, %s, .mark) {\n  if start != null {\n%s  }\n}\n" % (n, fs, mark_pass(n, False))
        text += "macro clear_reach%d(start, %s, .mark) {\n  if start != null {\n%s  }\n}\n" % (n, fs, clear_pass(n))
    return text


# ---------------------------------------------------------------- macros: text-level expansion

def split_macros(toks, table, prelude=False):
    out, i = [], 0
    while i < len(toks):
        t, line = toks[i]
        if t != "macro":
            out.append(toks[i])
            i += 1
            continue
        if i + 2 >= len(toks) or not is_ident(toks[i + 1][0]) or toks[i + 2][0] != "(":
            raise LangError("line %d: expected 'macro NAME(params) { ... }'" % line)
        name, j, params = toks[i + 1][0], i + 3, []
        while j < len(toks) and toks[j][0] != ")":
            if toks[j][0] == ".":
                j += 1
                if j >= len(toks) or not is_ident(toks[j][0]):
                    raise LangError("line %d: expected a field parameter after '.'" % line)
                params.append("." + toks[j][0])
            elif toks[j][0] != ",":
                if not is_ident(toks[j][0]):
                    raise LangError("line %d: %r is not a parameter name" % (toks[j][1], toks[j][0]))
                params.append(toks[j][0])
            j += 1
        if j + 1 >= len(toks) or toks[j + 1][0] != "{":
            raise LangError("line %d: macro %s needs a '{' body" % (line, name))
        depth, k = 0, j + 1
        while k < len(toks):
            depth += (toks[k][0] == "{") - (toks[k][0] == "}")
            k += 1
            if depth == 0:
                break
        if depth:
            raise LangError("line %d: macro %s is not closed" % (line, name))
        if name in table or name in KEYWORDS:
            raise LangError("line %d: macro %s is already defined or is a keyword" % (line, name))
        body = toks[j + 2:k - 1]
        for bt, bl in body:
            if bt in ("macro", "atom", "node", "flag", "fields"):
                raise LangError("line %d: '%s' is not allowed inside a macro (declare data outside)" % (bl, bt))
        table[name] = (params, body, line, prelude)
        i = k
    return out


def parse_args(toks, i):
    """toks[i] is '('. Returns (list of token lists, index after ')')."""
    args, cur, depth, j = [], [], 0, i + 1
    while j < len(toks):
        t = toks[j][0]
        if t in "({":
            depth += 1
        elif t in ")}":
            if depth == 0 and t == ")":
                if cur or args:
                    args.append(cur)
                return args, j + 1
            depth -= 1
        elif t == "," and depth == 0:
            args.append(cur)
            cur = []
            j += 1
            continue
        cur.append(toks[j])
        j += 1
    raise LangError("line %d: '(' is not closed" % toks[i][1])


class Expander:
    def __init__(self, table):
        self.table, self.uid = table, 0

    def expand(self, toks, stack=()):
        out, i = [], 0
        while i < len(toks):
            t, line = toks[i]
            if t in self.table and i + 1 < len(toks) and toks[i + 1][0] == "(":
                if t in stack:
                    raise LangError("line %d: macro %s uses itself (recursion is refused)" % (line, t))
                params, body, _, strict = self.table[t]
                args, j = parse_args(toks, i + 1)
                if len(args) == len(params) - 1 and j < len(toks) and toks[j][0] == "{":
                    depth, k = 0, j
                    while k < len(toks):
                        depth += (toks[k][0] == "{") - (toks[k][0] == "}")
                        k += 1
                        if depth == 0:
                            break
                    args.append(toks[j:k])
                    j = k
                if len(args) != len(params) or any(not a for a in args):
                    raise LangError("line %d: macro %s takes %d argument(s): %s" % (line, t, len(params), ", ".join(params)))
                for p, a in zip(params, args):
                    if p[0] == "." and not (len(a) == 1 and is_ident(a[0][0])):
                        raise LangError("line %d: macro %s: the argument for %s must be one field name" % (line, t, p))
                args = [self.expand(a, stack) for a in args]
                self.uid += 1
                local = set()
                plain = [p for p in params if p[0] != "."]
                for k in range(len(body) - 1):
                    n = body[k][0]
                    if body[k + 1][0] == "=" and is_ident(n) and n not in plain and (k == 0 or body[k - 1][0] != "."):
                        local.add(n)
                res = []
                for k, (bt, _) in enumerate(body):
                    after_dot = k > 0 and body[k - 1][0] == "."
                    if after_dot and "." + bt in params:
                        res += args[params.index("." + bt)]
                    elif not after_dot and bt in plain:
                        res += args[params.index(bt)]
                    elif bt in local and (k == 0 or body[k - 1][0] != ".") and (k + 1 >= len(body) or body[k + 1][0] != ":"):
                        res.append(("%s%s%d" % (bt, "'" if strict else '"', self.uid), line))
                    else:
                        res.append((bt, line))
                out += [("{", line)] + self.expand(res, stack + (t,)) + [("}", line)]
                i = j
            else:
                out.append(toks[i])
                i += 1
        return out


# ---------------------------------------------------------------- the tree

class Var:
    __slots__ = ("name", "line", "times", "reg", "first", "last")

    def __init__(self, name, line):
        self.name, self.line, self.times, self.reg = name, line, [], None


NULL = Var("null", 0)


class St:
    def __init__(self, op, line, *a):
        self.op, self.line, self.a = op, line, list(a)
        self.pos = self.end = 0


class Parser:
    def __init__(self, toks, labels, flags):
        self.toks, self.i, self.labels, self.flags = toks, 0, labels, flags
        self.names_by_block = [{}]
        self.tmp = 0
        self.allvars = []

    # -- token helpers
    def peek(self, k=0):
        return self.toks[self.i + k][0] if self.i + k < len(self.toks) else None

    def line(self):
        return self.toks[min(self.i, len(self.toks) - 1)][1] if self.toks else 0

    def next(self):
        if self.i >= len(self.toks):
            raise LangError("line %d: the program ends in the middle of a statement" % self.line())
        t = self.toks[self.i]
        self.i += 1
        return t

    def expect(self, text):
        t, line = self.next()
        if t != text:
            raise LangError("line %d: expected %r, found %r" % (line, text, t))
        return line

    def ident(self, what):
        t, line = self.next()
        if not is_ident(t):
            raise LangError("line %d: expected %s, found %r" % (line, what, t))
        return t, line

    # -- variables
    def lookup(self, name, line):
        v = self.find(name)
        if v is not None:
            return v
        if "'" in name or '"' in name:
            base = re.split("['\"]", name)[0]
            raise LangError("line %d: %r is read here before it has a value; a name that a macro assigns is private to it unless the "
                            "caller has a variable of that name, so pass it as a parameter" % (line, base))
        raise LangError("line %d: %r is not defined here (assign it, or declare it with atom/node, before using it)" % (line, name))

    def find(self, name):
        for sc in reversed(self.names_by_block):
            if name in sc:
                return sc[name]
        if '"' in name:
            return self.find(name.split('"')[0])
        return None

    def declare(self, name, line):
        v = Var(name, line)
        self.names_by_block[-1][name] = v
        self.allvars.append(v)
        return v

    def temp(self, line):
        self.tmp += 1
        v = Var("_t%d" % self.tmp, line)
        self.allvars.append(v)
        return v

    def label(self, name, line):
        if name not in self.labels:
            raise LangError("line %d: unknown field %r" % (line, name))
        return self.labels[name]

    # -- statements
    def program(self):
        body = self.block_body(top=True)
        return body

    def block(self):
        self.expect("{")
        self.names_by_block.append({})
        body = self.block_body()
        self.names_by_block.pop()
        self.expect("}")
        return body

    def block_body(self, top=False):
        out, group = [], []
        while True:
            t = self.peek()
            if t in (",", ";"):
                self.i += 1
                continue
            if t in ("atom", "node"):
                group.append(self.decl())
                continue
            if group:
                out += self.plan(group)
                group = []
            if t is None or t == "}":
                if t == "}" and top:
                    raise LangError("line %d: unmatched '}'" % self.line())
                return out
            out += self.statement()

    def decl(self):
        kind, line = self.next()
        names = []
        while True:
            n, nl = self.ident("a name")
            fields = []
            if kind == "node" and self.peek() == "{":
                self.next()
                while self.peek() != "}":
                    if self.peek() in (",", ";"):
                        self.next()
                        continue
                    f, fl = self.ident("a field name")
                    self.expect(":")
                    v, vl = self.next()
                    if v != "null" and not is_ident(v):
                        raise LangError("line %d: a field value is a node, an atom, a variable or null; found %r" % (vl, v))
                    fields.append((self.label(f, fl), v, vl))
                    if len(set(x[0] for x in fields)) != len(fields):
                        raise LangError("line %d: field %s given twice in node %s" % (fl, f, n))
                self.next()
            names.append((kind, n, nl, fields))
            if kind == "atom" and self.peek() == ",":
                self.next()
                continue
            break
        return names

    def plan(self, groups):
        """A run of atom/node declarations: NEW and SET in an order that keeps few registers live; cycles are fine."""
        decls = [d for g in groups for d in g]
        members = {}
        for kind, n, line, fields in decls:
            if n in members or n in self.names_by_block[-1]:
                raise LangError("line %d: %r is declared twice in the same block" % (line, n))
            if n in KEYWORDS or not is_ident(n):
                raise LangError("line %d: %r cannot be a name" % (line, n))
            members[n] = (kind, line, fields, self.declare(n, line))
        refs = {n: [] for n in members}
        incoming = set()
        for n, (kind, line, fields, v) in members.items():
            for lab, tv, tl in fields:
                if tv == "null":
                    continue
                if tv in members:
                    refs[n].append((lab, members[tv][3], tv, tl))
                    if tv != n:
                        incoming.add(tv)
                else:
                    refs[n].append((lab, self.lookup(tv, tl), None, tl))
        out, created = [], set()

        def create(n):
            created.add(n)
            out.append(St("new", members[n][1], members[n][3]))

        def process(n):
            fresh = []
            for lab, var, mem, tl in refs[n]:
                if mem is not None and mem not in created:
                    create(mem)
                    fresh.append(mem)
                out.append(St("set", tl, members[n][3], lab, var))
            for m in fresh:
                process(m)

        order = [n for n in members if members[n][0] == "node" and n not in incoming] + \
                [n for n in members if members[n][0] == "node"] + [n for n in members]
        for n in order:
            if n not in created:
                create(n)
                process(n)
        return out

    def path(self):
        """name(.field)* -> (var or None for null, [labels]) with the line."""
        t, line = self.next()
        if t == "null":
            return NULL, [], line
        if not is_ident(t):
            raise LangError("line %d: expected a variable, found %r" % (line, t))
        var = self.lookup(t, line)
        labs = []
        while self.peek() == "." and self.peek(1) is not None and is_ident(self.peek(1)):
            self.next()
            f, fl = self.next()
            labs.append(self.label(f, fl))
        return var, labs, line

    def value(self, pre, p):
        """Reduce a path to a variable holding its value, emitting GETs into PRE."""
        var, labs, line = p
        for lab in labs:
            t = self.temp(line)
            pre.append(St("get", line, t, var, lab))
            var = t
        return var

    def statement(self):
        t, line = self.peek(), self.line()
        if t == "{":
            return self.block()
        if t == "if":
            return self.if_stmt()
        if t == "loop":
            self.next()
            return [St("loop", line, self.block())]
        if t == "while":
            self.next()
            pre = []
            c = self.cond(pre)
            body = self.block()
            return [St("loop", line, pre + [St("if", line, ("not", c), [St("break", line)], [])] + body)]
        if t == "break":
            self.next()
            return [St("break", line)]
        if t == "halt":
            self.next()
            return [St("halt", line)]
        if t == "raise":
            self.next()
            n, nl = self.ident("a flag name")
            if n not in self.flags:
                raise LangError("line %d: flag %r is not declared (flag %s)" % (nl, n, n))
            return [St("raise", line, self.flags[n])]
        if t == "flag":
            self.next()
            while True:
                self.ident("a flag name")
                if self.peek() != ",":
                    break
                self.next()
            return []
        if t == "fields":
            self.next()
            while True:
                self.ident("a field name")
                if self.peek() != ",":
                    break
                self.next()
            return []
        if t == "else":
            raise LangError("line %d: 'else' without 'if'" % line)
        if t is not None and is_ident(t):
            return self.assignment()
        raise LangError("line %d: cannot start a statement with %r" % (line, t))

    def assign_target(self, name, line):
        v = self.find(name)
        if v is None:
            if name in KEYWORDS or not is_ident(name):
                raise LangError("line %d: %r cannot be a variable name" % (line, name))
            v = self.declare(name, line)
        return v

    def assignment(self):
        name, line = self.next()
        labs = []
        while self.peek() == ".":
            self.next()
            f, fl = self.ident("a field name")
            labs.append(self.label(f, fl))
        self.expect("=")
        pre = []
        if not labs:
            if self.peek() == "new":
                self.next()
                return [St("new", line, self.assign_target(name, line))]
            rv, rl, _ = self.path()
            for lab in rl[:-1]:
                t = self.temp(line)
                pre.append(St("get", line, t, rv, lab))
                rv = t
            dst = self.assign_target(name, line)
            if rl:
                return pre + [St("get", line, dst, rv, rl[-1])]
            return [St("copy", line, dst, rv)]
        base = self.lookup(name, line)
        for lab in labs[:-1]:
            t = self.temp(line)
            pre.append(St("get", line, t, base, lab))
            base = t
        val = self.value(pre, self.path())
        return pre + [St("set", line, base, labs[-1], val)]

    # -- conditions
    def cond(self, pre):
        c = self.cond_and(pre)
        while self.peek() == "or":
            self.next()
            c = ("or", c, self.cond_and(pre))
        return c

    def cond_and(self, pre):
        c = self.cond_not(pre)
        while self.peek() == "and":
            self.next()
            c = ("and", c, self.cond_not(pre))
        return c

    def cond_not(self, pre):
        if self.peek() == "not":
            self.next()
            return ("not", self.cond_not(pre))
        if self.peek() == "(":
            self.next()
            c = self.cond(pre)
            self.expect(")")
            return c
        a = self.value(pre, self.path())
        op, line = self.next()
        if op not in ("==", "!="):
            raise LangError("line %d: expected == or != in a condition, found %r" % (line, op))
        b = self.value(pre, self.path())
        return ("eq" if op == "==" else "ne", a, b)

    def if_stmt(self):
        line = self.line()
        self.next()
        pre = []
        c = self.cond(pre)
        then = self.block()
        els = []
        if self.peek() == "else":
            self.next()
            if self.peek() == "if":
                els = self.if_stmt()
            else:
                els = self.block()
        return pre + [St("if", line, c, then, els)]


# ---------------------------------------------------------------- registers

def reads_writes(st):
    op, a = st.op, st.a
    if op == "new":
        return [], [a[0]]
    if op == "get":
        return [a[1]], [a[0]]
    if op == "set":
        return [a[0], a[2]], []
    if op == "copy":
        return [a[1]], [a[0]]
    if op == "if":
        out = []

        def walk(c):
            if c[0] in ("eq", "ne"):
                out.extend([c[1], c[2]])
            else:
                for x in c[1:]:
                    walk(x)
        walk(a[0])
        return out, []
    return [], []


def number(stmts, state, loops):
    for st in stmts:
        st.pos = state[0]
        state[0] += 1
        if st.op == "if":
            number(st.a[1], state, loops)
            number(st.a[2], state, loops)
        elif st.op == "loop":
            number(st.a[0], state, loops)
            loops.append(st)
        st.end = state[0] - 1


def occurrences(stmts, depth, news):
    for st in stmts:
        r, w = reads_writes(st)
        for v in r:
            v.times.append(2 * st.pos)
        for v in w:
            v.times.append(2 * st.pos + 1)
        if st.op == "new":
            news.append((st, depth))
        if st.op == "if":
            occurrences(st.a[1], depth, news)
            occurrences(st.a[2], depth, news)
        elif st.op == "loop":
            occurrences(st.a[0], depth + 1, news)


def allocate(prog, allvars, pool, nflagregs):
    loops = []
    number(prog, [0], loops)
    news = []
    occurrences(prog, 0, news)
    used = [v for v in allvars if v.times and v is not NULL]
    for v in used:
        v.times.sort()
        v.first, v.last = v.times[0], v.times[-1]
    for lp in loops:
        s, e = 2 * lp.pos, 2 * lp.end + 1
        for v in used:
            if v.first < s and v.last < e and any(s <= t <= e for t in v.times):
                v.last = e
    free, active = list(pool), []
    for v in sorted(used, key=lambda x: (x.first, x.line)):
        for w in [w for w in active if w.last < v.first]:
            active.remove(w)
            free.append(w.reg)
        free.sort()
        if not free:
            live = ", ".join(sorted(w.name for w in active if not w.name.startswith("_t")))
            raise LangError("line %d: out of registers (%d for variables, %d kept for flags); live now: %s. Free a variable sooner, "
                            "or reach the node through a field instead of naming it" % (v.line, len(pool), nflagregs, live))
        v.reg = free.pop(0)
        active.append(v)
    return news


# ---------------------------------------------------------------- code

class Gen:
    def __init__(self):
        self.items, self.n = [], 0
        self.loops = []

    def lab(self):
        self.n += 1
        return "L%d" % self.n

    def ins(self, text, line):
        self.items.append(("I", text, line))

    def at(self, name):
        self.items.append(("L", name))

    @staticmethod
    def r(v):
        return "r0" if v is NULL else "r%d" % v.reg

    def cond(self, c, T, F, nxt, line):
        k = c[0]
        if k == "eq":
            self.ins("JEQ %s %s %s" % (self.r(c[1]), self.r(c[2]), T), line)
            if nxt != F:
                self.ins("JMP %s" % F, line)
        elif k == "ne":
            self.ins("JEQ %s %s %s" % (self.r(c[1]), self.r(c[2]), F), line)
            if nxt != T:
                self.ins("JMP %s" % T, line)
        elif k == "not":
            self.cond(c[1], F, T, {T: F, F: T}.get(nxt), line)
        else:
            mid = self.lab()
            if k == "and":
                self.cond(c[1], mid, F, mid, line)
            else:
                self.cond(c[1], T, mid, mid, line)
            self.at(mid)
            self.cond(c[2], T, F, nxt, line)

    def stmts(self, sts):
        for st in sts:
            self.stmt(st)

    def stmt(self, st):
        op, a, line, r = st.op, st.a, st.line, self.r
        if op == "new":
            self.ins("NEW %s" % r(a[0]), line)
        elif op == "get":
            self.ins("GET %s %s %d" % (r(a[0]), r(a[1]), a[2]), line)
        elif op == "set":
            self.ins("SET %s %d %s" % (r(a[0]), a[1], r(a[2])), line)
        elif op == "copy":
            self.ins("COPY %s %s" % (r(a[0]), r(a[1])), line)
        elif op == "halt":
            self.ins("HALT", line)
        elif op == "raise":
            reg, lab = a[0]
            self.ins("SET r%d %d r%d" % (reg, lab, reg), line)
        elif op == "break":
            if not self.loops:
                raise LangError("line %d: 'break' outside a loop" % line)
            self.ins("JMP %s" % self.loops[-1][1], line)
        elif op == "loop":
            top, end = self.lab(), self.lab()
            self.loops.append((top, end))
            self.at(top)
            self.stmts(a[0])
            self.ins("JMP %s" % top, line)
            self.at(end)
            self.loops.pop()
        elif op == "if":
            c, then, els = a
            end = self.lab()
            if len(then) == 1 and then[0].op == "break" and not els and self.loops:
                cont = end
                self.cond(c, self.loops[-1][1], cont, cont, line)
                self.at(end)
                return
            lt, lf = self.lab(), (self.lab() if els else end)
            self.cond(c, lt, lf, lt, line)
            self.at(lt)
            self.stmts(then)
            if els:
                self.ins("JMP %s" % end, line)
                self.at(lf)
                self.stmts(els)
            self.at(end)


def peephole(items):
    changed = True
    while changed:
        changed = False
        target = {}
        for i, it in enumerate(items):
            if it[0] == "L":
                j = i + 1
                while j < len(items) and items[j][0] == "L":
                    j += 1
                if j < len(items) and items[j][0] == "I" and items[j][1].startswith("JMP "):
                    target[it[1]] = items[j][1].split()[1]
        for i, it in enumerate(items):
            if it[0] == "I":
                p = it[1].split()
                if p[0] in ("JMP", "JEQ") and p[-1] in target and target[p[-1]] != p[-1]:
                    p[-1] = target[p[-1]]
                    items[i] = ("I", " ".join(p), it[2])
                    changed = True
        out = []
        for i, it in enumerate(items):
            if it[0] == "I" and it[1].split()[0] in ("JMP", "JEQ"):
                tgt, j = it[1].split()[-1], i + 1
                hit = False
                while j < len(items) and items[j][0] == "L":
                    if items[j][1] == tgt:
                        hit = True
                    j += 1
                if hit:
                    changed = True
                    continue
            out.append(it)
        items = out
    return items


# ---------------------------------------------------------------- the entry point

def scan_names(toks):
    """Flags (in order) and field names (in order) of the expanded program."""
    flags, fields, first = {}, [], {}
    pinned = []
    for k, (t, line) in enumerate(toks):
        if t in ("flag", "fields"):
            j = k + 1
            while j < len(toks) and is_ident(toks[j][0]):
                if t == "flag":
                    if toks[j][0] not in flags:
                        flags[toks[j][0]] = len(flags)
                else:
                    pinned.append((toks[j][0], toks[j][1]))
                j += 1
                if j < len(toks) and toks[j][0] == ",":
                    j += 1
                else:
                    break
        elif is_ident(t) and ((k and toks[k - 1][0] == ".") or (k + 1 < len(toks) and toks[k + 1][0] == ":")):
            fields.append((t, line))
    return flags, pinned, fields


def label_fields(pinned, fields):
    names = []
    for n, line in pinned + fields:
        if n not in [x[0] for x in names]:
            names.append((n, line))
    fixed = {n: int(n[1]) for n, _ in names if re.fullmatch(r"d[0-3]", n)}
    taken = set(fixed.values())
    labels = dict(fixed)
    nxt = 0
    for n, line in names:
        if n in labels:
            continue
        while nxt in taken:
            nxt += 1
        if nxt > 3:
            raise LangError("line %d: more than four field names (the core has four labels): %s" % (line, ", ".join(x[0] for x in names)))
        labels[n] = nxt
        taken.add(nxt)
    return labels


def compile(source):
    lines = source.splitlines()
    table = {}
    split_macros(tokenize(_prelude()), table, True)
    nprelude = set(table)
    user = split_macros(tokenize(source), table)
    toks = Expander(table).expand(user)
    flags, pinned, fields = scan_names(toks)
    nreg = (len(flags) + 3) // 4
    if len(flags) > 16:
        raise LangError("line 1: more than 16 flags")
    flagpos = {n: (15 - i // 4, i % 4) for n, i in flags.items()}
    labels = label_fields(pinned, fields)
    ps = Parser(toks, labels, flagpos)
    prog = ps.program()
    pool = ["r%d" % k for k in range(1, 16 - nreg)]
    news = allocate(prog, ps.allvars, list(range(1, 16 - nreg)), nreg)
    static = nreg + sum(1 for st, d in news if d == 0)
    if static > 32:
        raise LangError("line 1: %d entities are created in straight-line code; the core holds 32" % static)
    g = Gen()
    for i in range(nreg):
        g.ins("NEW r%d" % (15 - i), 0)
    g.stmts(prog)
    g.ins("HALT", 0)
    items = peephole(g.items)
    text = "\n".join(("%s:" % it[1]) if it[0] == "L" else it[1] for it in items) + "\n"
    try:
        asm.assemble(text)
    except asm.AsmError as e:
        raise LangError("internal: %s" % e)
    # the report: instructions per source line
    per, order = {}, []
    for it in items:
        if it[0] == "I":
            if it[2] not in per:
                per[it[2]] = []
                order.append(it[2])
            per[it[2]].append(it[1])
    total = sum(len(v) for v in per.values())
    rep = ["K2: %d instructions; %d entities made in straight-line code (%d of them hold flags); %d NEW inside loops" %
           (total, static, nreg, sum(1 for st, d in news if d > 0))]
    regs = sorted((v.reg, v.name) for v in ps.allvars if v.reg is not None and not v.name.startswith("_t"))
    rep.append("registers (a register is reused when its variable is dead): " + ", ".join("r%d=%s" % x for x in regs))
    for line in sorted(per):
        label = "line %d: %s" % (line, lines[line - 1].strip()) if line else "(flag result entities, final HALT)"
        rep.append("%s -> %d instruction(s)" % (label, len(per[line])))
        for x in per[line]:
            rep.append("    " + x)
    outputs = {n: [r, l] for n, (r, l) in flagpos.items()}
    return {"rel": text, "outputs": outputs, "report": "\n".join(rep)}
