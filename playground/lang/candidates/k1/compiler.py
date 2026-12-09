"""K1, names and schemas: a thin layer over the assembly of playground/asm.py.

Named variables (registers are allocated by the compiler from the live ranges of the whole program, loops included), schemas that name the labels
of an entity, named atoms, named outputs placed on result entities. Control flow is that of the assembly: labels, goto, if a == b goto.
Nothing is computed here: every statement becomes the instructions that do it on the core. See SYNTAX.md.
"""
import math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
import asm  # noqa: E402


class LangError(Exception):
    pass


ID = r"[A-Za-z_][A-Za-z0-9_]*"
FLD = r"(?:%s|[0-3])" % ID
KEYWORDS = {"schema", "atom", "let", "drop", "new", "null", "out", "raise", "goto", "if", "halt"}
MAX_ENTITIES, MAX_LABELS, FIRST_REG, LAST_REG = 32, 4, 1, 15

PATTERNS = [
    ("schema", re.compile(r"^schema\s+(%s)\s*\{(.*)\}$" % ID)),
    ("label", re.compile(r"^(%s)\s*:$" % ID)),
    ("goto", re.compile(r"^goto\s+(%s)$" % ID)),
    ("if", re.compile(r"^if\s+(%s)\s*==\s*(%s)\s+goto\s+(%s)$" % (ID, ID, ID))),
    ("atom", re.compile(r"^atom\s+(%s(?:\s*,\s*%s)*)$" % (ID, ID))),
    ("drop", re.compile(r"^drop\s+(%s(?:\s*,\s*%s)*)$" % (ID, ID))),
    ("out", re.compile(r"^out\s+(%s(?:\s*,\s*%s)*)$" % (ID, ID))),
    ("raise", re.compile(r"^raise\s+(%s)$" % ID)),
    ("halt", re.compile(r"^halt$")),
    ("let", re.compile(r"^let\s+(%s)\s*=\s*(.+)$" % ID)),
    ("setf", re.compile(r"^(%s)\s*\.\s*(%s)\s*=\s*(%s)$" % (ID, FLD, ID))),
    ("assign", re.compile(r"^(%s)\s*=\s*(.+)$" % ID)),
]
RHS_FIELD = re.compile(r"^(%s)\s*\.\s*(%s)$" % (ID, FLD))
RHS_NAME = re.compile(r"^%s$" % ID)


def _names(text):
    return [n.strip() for n in text.split(",")]


def parse(source):
    stmts = []
    for no, raw in enumerate(source.splitlines(), 1):
        s = raw.split("#", 1)[0].strip()
        if not s:
            continue
        for kind, rx in PATTERNS:
            m = rx.match(s)
            if m:
                stmts.append((no, kind, m.groups(), s))
                break
        else:
            raise LangError("line %d: cannot read %r" % (no, s))
    return stmts


class Var:
    def __init__(self, name, line):
        self.name, self.line, self.id = name, line, None


def compile(source):
    stmts = parse(source)
    lines = source.splitlines()

    # ---- schemas: one global table, a field name has one label
    fields, schemas = {}, {}
    for no, kind, g, s in stmts:
        if kind != "schema":
            continue
        name, body = g[0], g[1]
        if name in KEYWORDS or name in schemas:
            raise LangError("line %d: schema name %r is reserved or already defined" % (no, name))
        parts = _names(body) if body.strip() else []
        if not parts or len(parts) > MAX_LABELS:
            raise LangError("line %d: a schema names 1 to %d labels" % (no, MAX_LABELS))
        schemas[name] = parts
        seen = set()
        for lab, f in enumerate(parts):
            if f == "_":
                continue
            if not re.match("^%s$" % ID, f) or f in KEYWORDS or f in seen:
                raise LangError("line %d: bad or repeated field name %r" % (no, f))
            seen.add(f)
            if fields.setdefault(f, lab) != lab:
                raise LangError("line %d: field %r is label %d in another schema and %d here (one label per field name)" % (no, f, fields[f], lab))

    def label_of(no, f):
        if f.isdigit():
            return int(f)
        if f not in fields:
            raise LangError("line %d: unknown field %r (name it in a schema, or write a label 0..3)" % (no, f))
        return fields[f]

    # ---- flags
    flags = []
    for no, kind, g, s in stmts:
        if kind == "out":
            for n in _names(g[0]):
                if n in KEYWORDS or n in flags:
                    raise LangError("line %d: output name %r is reserved or declared twice" % (no, n))
                flags.append(n)
    k_results = int(math.ceil(len(flags) / float(MAX_LABELS)))

    # ---- intermediate code
    ir = []      # dicts: op, d, u (uses), line, plus operands
    results = [Var("%%res%d" % i, 0) for i in range(k_results)]

    def emit(op, line, d=None, **kw):
        ir.append(dict(op=op, d=d, line=line, **kw))

    for v in results:
        emit("new", 0, d=v)
    scope, all_vars, labels_def, label_uses = {}, [], {}, []

    def declare(no, name, v=None):
        if name in KEYWORDS:
            raise LangError("line %d: %r is a reserved word" % (no, name))
        if name in scope:
            raise LangError("line %d: %r is already declared (assign with '%s = ...', or drop it first)" % (no, name, name))
        v = v or Var(name, no)
        scope[name] = v
        all_vars.append(v)
        return v

    def use(no, name):
        if name == "null":
            return None
        if name not in scope:
            raise LangError("line %d: %r is not a declared variable (let %s = ..., or it was dropped)" % (no, name, name))
        return scope[name]

    def rhs(no, d, text):
        text = text.strip()
        if text == "new":
            emit("new", no, d=d)
        elif text == "null":
            emit("copy", no, d=d, s=None)
        elif RHS_NAME.match(text):
            emit("copy", no, d=d, s=use(no, text))
        else:
            m = RHS_FIELD.match(text)
            if not m:
                raise LangError("line %d: cannot read the right side %r (new, null, x or x.field)" % (no, text))
            b = use(no, m.group(1))
            emit("get", no, d=d, b=b, lab=label_of(no, m.group(2)))

    for no, kind, g, s in stmts:
        if kind in ("schema", "out"):
            continue
        if kind == "atom":
            for n in _names(g[0]):
                emit("new", no, d=declare(no, n))
        elif kind == "let":
            d = Var(g[0], no)
            rhs(no, d, g[1])              # the right side is read in the scope before the declaration
            declare(no, g[0], d)
        elif kind == "assign":
            if g[0] not in scope:
                raise LangError("line %d: %r is not declared (use 'let %s = ...')" % (no, g[0], g[0]))
            rhs(no, scope[g[0]], g[1])
        elif kind == "setf":
            b, lab, t = use(no, g[0]), label_of(no, g[1]), use(no, g[2])
            if b is None:
                raise LangError("line %d: cannot set a field of null" % no)
            emit("set", no, b=b, lab=lab, t=t)
        elif kind == "drop":
            for n in _names(g[0]):
                if n not in scope:
                    raise LangError("line %d: cannot drop %r, it is not declared" % (no, n))
                emit("drop", no, v=scope.pop(n))
        elif kind == "label":
            if g[0] in labels_def:
                raise LangError("line %d: label %r defined twice" % (no, g[0]))
            labels_def[g[0]] = len(ir)
        elif kind == "goto":
            label_uses.append((no, g[0]))
            emit("jmp", no, to=g[0])
        elif kind == "if":
            a, b = use(no, g[0]), use(no, g[1])
            label_uses.append((no, g[2]))
            emit("jeq", no, a=a, b=b, to=g[2])
        elif kind == "raise":
            if g[0] not in flags:
                raise LangError("line %d: %r is not declared with 'out'" % (no, g[0]))
            i = flags.index(g[0])
            r = results[i // MAX_LABELS]
            emit("set", no, b=r, lab=i % MAX_LABELS, t=r)
        elif kind == "halt":
            emit("halt", no)
    for no, name in label_uses:
        if name not in labels_def:
            raise LangError("line %d: label %r is not defined" % (no, name))
    emit("halt", 0)                       # the end of the program (labels at the end land here)
    n = len(ir)

    # ---- entities known at compile time
    news = [i for i, x in enumerate(ir) if x["op"] == "new"]

    def succ(i):
        x = ir[i]
        if x["op"] == "halt":
            return []
        if x["op"] == "jmp":
            return [labels_def[x["to"]]]
        out = [i + 1] if i + 1 < n else []
        if x["op"] == "jeq":
            out.append(labels_def[x["to"]])
        return out

    for i in news:
        seen, stack = set(), list(succ(i))
        while stack:
            j = stack.pop()
            if j == i:
                raise LangError("line %d: 'new' (or atom) inside a loop: the number of entities would not be known (at most %d)" % (ir[i]["line"], MAX_ENTITIES))
            if j not in seen:
                seen.add(j)
                stack += succ(j)
    if len(news) > MAX_ENTITIES:
        raise LangError("line %d: %d entities are made (new, atom, and %d result entities); the core holds %d" % (ir[news[MAX_ENTITIES]]["line"], len(news), k_results, MAX_ENTITIES))

    # ---- liveness
    def uses_of(x):
        op = x["op"]
        if op == "get":
            u = [x["b"]]
        elif op == "set":
            u = [x["b"], x["t"]]
        elif op == "copy":
            u = [x["s"]]
        elif op == "jeq":
            u = [x["a"], x["b"]]
        elif op == "halt":
            u = list(results)
        else:
            u = []
        return {v for v in u if v is not None}

    use_sets = [uses_of(x) for x in ir]
    def_sets = [{x["d"]} if x["d"] is not None else set() for x in ir]
    live_in, live_out = [set() for _ in ir], [set() for _ in ir]
    changed = True
    while changed:
        changed = False
        for i in range(n - 1, -1, -1):
            out = set()
            for j in succ(i):
                out |= live_in[j]
            inn = use_sets[i] | (out - def_sets[i])
            if out != live_out[i] or inn != live_in[i]:
                live_out[i], live_in[i], changed = out, inn, True
    if live_in[0]:
        v = sorted(live_in[0], key=lambda q: q.line)[0]
        first = next(x["line"] for i, x in enumerate(ir) if v in use_sets[i])
        raise LangError("line %d: %r may be read before it is set on some path (give it a value first, for instance 'let %s = null')" % (first, v.name, v.name))
    for i, x in enumerate(ir):
        if x["op"] == "drop" and x["v"] in live_out[i]:
            raise LangError("line %d: %r is dropped but is read again afterwards (a loop goes back to a use)" % (x["line"], x["v"].name))

    # ---- registers: colouring of the interference graph
    vars_all = results + all_vars
    for k, v in enumerate(vars_all):
        v.id = k
    edges = {v: set() for v in vars_all}
    partners = {v: [] for v in vars_all}
    for i, x in enumerate(ir):
        d = x["d"]
        if d is None:
            continue
        src = x.get("s") if x["op"] == "copy" else None
        if src is not None:
            partners[d].append(src)
            partners[src].append(d)
        for v in live_out[i]:
            if v is not d and v is not src:
                edges[d].add(v)
                edges[v].add(d)
    first_def = {}
    for i, x in enumerate(ir):
        if x["d"] is not None and x["d"] not in first_def:
            first_def[x["d"]] = i
    order = sorted(vars_all, key=lambda v: first_def.get(v, n))

    def colour(prefer):
        reg = {}
        for v in order:
            taken = {reg[w] for w in edges[v] if w in reg}
            choice = None
            if prefer:
                for p in partners[v]:
                    if p in reg and reg[p] not in taken:
                        choice = reg[p]
                        break
            if choice is None:
                choice = next((r for r in range(FIRST_REG, LAST_REG + 1) if r not in taken), None)
            if choice is None:
                return None, v
            reg[v] = choice
        return reg, None

    reg, bad = colour(True)
    if reg is None:
        reg, bad = colour(False)
    if reg is None:
        pts = sorted(range(n), key=lambda i: -len(live_in[i] | live_out[i]))
        live = sorted((v for v in live_in[pts[0]] | live_out[pts[0]]), key=lambda v: v.line)
        raise LangError("line %d: more registers are needed than the %d available (r1..r15; %d held by result entities). Live together near line %d: %s. Drop variables or reorder."
                        % (bad.line, LAST_REG, k_results, ir[pts[0]]["line"], ", ".join(v.name for v in live)))

    def R(v):
        return "r0" if v is None else "r%d" % reg[v]

    # ---- assembly
    at = {}
    for name, i in labels_def.items():
        at.setdefault(i, []).append(name)
    out_lines, per_line = [], {}
    for i, x in enumerate(ir):
        for name in at.get(i, []):
            out_lines.append("L_%s:" % name)
        op = x["op"]
        if op == "new":
            t = "NEW %s" % R(x["d"])
        elif op == "get":
            t = "GET %s %s %d" % (R(x["d"]), R(x["b"]), x["lab"])
        elif op == "set":
            t = "SET %s %d %s" % (R(x["b"]), x["lab"], R(x["t"]))
        elif op == "copy":
            t = None if R(x["d"]) == R(x["s"]) else "COPY %s %s" % (R(x["d"]), R(x["s"]))
        elif op == "jeq":
            t = "JEQ %s %s L_%s" % (R(x["a"]), R(x["b"]), x["to"])
        elif op == "jmp":
            t = "JMP L_%s" % x["to"]
        elif op == "halt":
            t = "HALT"
        else:
            t = None
        per_line.setdefault(x["line"], 0)
        if t:
            per_line[x["line"]] += 1
            out_lines.append("%s    ; line %d" % (t, x["line"]) if x["line"] else t)
    rel = "\n".join(out_lines) + "\n"
    try:
        total = len(asm.assemble(rel))
    except asm.AsmError as e:
        raise LangError("internal: %s" % e)

    outputs = {f: [reg[results[i // MAX_LABELS]], i % MAX_LABELS] for i, f in enumerate(flags)}
    rep = ["K1: %d instructions in all; %d variables; %d result entities for %d flags" % (total, len(all_vars), k_results, len(flags))]
    if k_results:
        rep.append("result entities (prologue, %d NEW): %s; flag -> (register, label): %s" % (k_results, ", ".join("r%d" % reg[v] for v in results),
                                                                                                 ", ".join("%s (r%d,%d)" % (f, o[0], o[1]) for f, o in outputs.items())))
    rep.append("registers: " + (", ".join("%s=r%d" % (v.name, reg[v]) for v in all_vars) or "none"))
    for no in sorted(per_line):
        if no == 0:
            rep.append("prologue and end: %d instruction(s)" % per_line[0])
        else:
            rep.append("line %d: %d instruction(s)   %s" % (no, per_line[no], lines[no - 1].split("#", 1)[0].strip()))
    rep.append("end of program: HALT (counted in 'prologue and end')")
    return {"rel": rel, "outputs": outputs, "report": "\n".join(rep)}
