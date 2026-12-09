"""K4: a Python library of generators. A program is Python source that defines `def program(b)` and drives a builder `b`; Python is the macro language
(host loops and comprehensions emit many instructions, all counted in the report) and the core is the only place an answer is computed: the builder never
hands a core value back to Python, and a flag can only be raised under a core test (see SYNTAX.md for what cannot be enforced).

The builder emits instructions on VIRTUAL values; a linear-scan allocator then gives them registers r1..r15 by live range (a value dies after its last use,
a value used inside a loop lives to the end of the loop), and refuses with LangError when more than 15 are live at once.
"""
import ast, builtins, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
import asm  # noqa: E402

USER = "<k4>"
MAX_INS, MAX_STEPS, ENTITIES, REGS = 20000, 3000000, 32, 15
INF = 1 << 30


class LangError(Exception):
    pass


class _Null:
    pass


NULL = _Null()


class Var:
    """A core value (an entity or null) held in a register chosen later. Python cannot look inside it."""
    __slots__ = ("_id", "_name", "_block", "_first", "_last", "_reg", "_taint", "_dead", "_line")

    def __init__(self, i, name, block, line):
        self._id, self._name, self._block, self._line = i, name, block, line
        self._first, self._last, self._reg, self._taint, self._dead = INF, -1, None, False, False

    def __bool__(self):
        raise LangError("a core value cannot be tested by Python: use b.if_null / b.if_same / b.if_differ")

    def __eq__(self, other):
        raise LangError("a core value cannot be compared by Python: use b.if_same / b.if_differ")

    __hash__ = object.__hash__


def _site():
    """(line of the program text that called the library, name of the library function it called)."""
    f, prev = sys._getframe(1), None
    while f is not None:
        if f.f_code.co_filename == USER:
            return f.f_lineno, prev
        prev, f = f.f_code.co_name, f.f_back
    return 0, prev


class _Cond:
    def __init__(self, b, kind, x, y, taint):
        self.b, self.kind, self.x, self.y, self.taint = b, kind, x, y, taint
        self.closed, self.elsed, self.endpos = False, False, None

    def __enter__(self):
        b = self.b
        b._pending = None
        self.Le, self.Lend = b._lab(), b._lab()
        if self.kind == "same":
            Lt = b._lab()
            b._emit("JEQ", self.x, self.y, Lt)
            b._emit("JMP", self.Le)
            b._place(Lt)
        else:
            b._emit("JEQ", self.x, self.y, self.Le)
        b._open(self.taint)
        return self

    def __exit__(self, et, ev, tb):
        if et is not None:
            return False
        b = self.b
        b._close()
        b._place(self.Le)
        b._place(self.Lend)
        self.closed, self.endpos = True, len(b._ins)
        return False

    def otherwise(self):
        if not self.closed:
            self.b._err("otherwise() belongs after the `with` block of its condition")
        e = _Else(self.b, self)
        self.b._pending = e
        return e


class _Else:
    def __init__(self, b, cond):
        self.b, self.cond = b, cond

    def __enter__(self):
        b, c = self.b, self.cond
        b._pending = None
        if c.elsed or len(b._ins) != c.endpos:
            b._err("otherwise() must directly follow the block of its condition, once")
        c.elsed = True
        b._ins.pop()
        b._ins.pop()
        b._emit("JMP", c.Lend)
        b._place(c.Le)
        b._open(c.taint)
        return self

    def __exit__(self, et, ev, tb):
        if et is not None:
            return False
        self.b._close()
        self.b._place(self.cond.Lend)
        return False


class Loop:
    """What `with b.loop() as L` gives: the ways out of this loop (also available on b for the innermost loop)."""

    def __init__(self, b, top, cont, end):
        self._b, self._top, self._cont, self._end = b, top, cont, end

    def break_(self):
        self._b._leave(self, "jump", None, None)

    def continue_(self):
        self._b._leave(self, "cont", None, None)

    def break_if_null(self, v):
        self._b._leave(self, "same", v, None)

    def break_if_not_null(self, v):
        self._b._leave(self, "differ", v, None)

    def break_if_same(self, x, y):
        self._b._leave(self, "same", x, y)

    def break_if_differ(self, x, y):
        self._b._leave(self, "differ", x, y)


class _LoopForm:
    """`with b.loop() as L`, `with b.walk(head, f) as cur`, `with b.walk_pair(h1, h2, f) as (x, y)`."""

    def __init__(self, b, kind, args):
        self.b, self.kind, self.args = b, kind, args

    def __enter__(self):
        b, k, a = self.b, self.kind, self.args
        b._pending = None
        self.top, self.cont, self.end = b._lab(), b._lab(), b._lab()
        self.ctl = Loop(b, self.top, self.cont, self.end)
        res = self.ctl
        if k == "walk":
            cur = b._mk("cursor")
            cur._taint = True
            b._emit("COPY", cur, a[0])
            self.curs, res = [cur], cur
        elif k == "pair":
            x, y = b._mk("cursor1"), b._mk("cursor2")
            x._taint = y._taint = True
            b._emit("COPY", x, a[0])
            b._emit("COPY", y, a[1])
            self.curs, res = [x, y], (x, y)
        b._place(self.top)
        self.start = len(b._ins)
        b._nloop += 1
        b._loops.append(self.ctl)
        if k != "loop":
            b._structural += 1
            for c in self.curs:
                b._emit("JEQ", c, NULL, self.end)
        b._open(None)
        return res

    def __exit__(self, et, ev, tb):
        if et is not None:
            return False
        b = self.b
        b._close()
        b._place(self.cont)
        if self.kind != "loop":
            for c in self.curs:
                b._emit("GET", c, c, self.args[-1])
            b._structural -= 1
        b._emit("JMP", self.top)
        b._spans.append((self.start, len(b._ins) - 1))
        b._place(self.end)
        b._loops.pop()
        b._nloop -= 1
        return False


class _Reach:
    def __init__(self, b, root, via, mark, clear):
        self.b, self.root, self.via, self.mark, self.clear = b, root, via, mark, clear

    def __enter__(self):
        b = self.b
        b._pending = None
        n = len(self.via)
        self.cur, self.nx, self.t, self.frm = b._mk("node"), b._mk("next"), b._mk("tmp"), b._mk("from")
        for v in (self.cur, self.nx, self.t, self.frm):
            v._taint = True
        self.enter, self.back, self.down, self.done = b._lab(), b._lab(), b._lab(), b._lab()
        self.try_ = [b._lab() for _ in range(n + 1)]
        b._emit("COPY", self.cur, self.root)
        b._emit("JEQ", self.cur, NULL, self.done)
        b._emit("SET", self.cur, self.mark, self.cur)
        b._place(self.enter)
        self.start = len(b._ins)
        b._nloop += 1
        b._structural += 1
        b._reaches.append(self)
        b._open(None)
        return self.cur

    def __exit__(self, et, ev, tb):
        if et is not None:
            return False
        b, n, cur, nx, t, frm, mark, via = self.b, len(self.via), self.cur, self.nx, self.t, self.frm, self.mark, self.via
        b._close()
        b._reaches.pop()
        for i in range(n):
            b._place(self.try_[i])
            b._emit("GET", nx, cur, via[i])
            b._emit("JEQ", nx, NULL, self.try_[i + 1] if i + 1 < n else self.back)
            b._emit("GET", t, nx, mark)
            b._emit("JEQ", t, NULL, self.down)
        b._place(self.back)
        b._emit("GET", t, cur, mark)
        b._emit("JEQ", t, cur, self.done)
        b._emit("COPY", frm, cur)
        b._emit("COPY", cur, t)
        for i in range(n - 1):
            b._emit("GET", t, cur, via[i])
            b._emit("JEQ", t, frm, self.try_[i + 1])
        b._emit("JMP", self.back)
        b._place(self.down)
        b._emit("SET", nx, mark, cur)
        b._emit("COPY", cur, nx)
        b._emit("JMP", self.enter)
        b._spans.append((self.start, len(b._ins) - 1))
        b._place(self.done)
        b._nloop -= 1
        b._structural -= 1
        if self.clear:
            self._clear()
        return False

    def _clear(self):
        """A second pass over the tree edges of the first (a child is a tree child when its mark is this node), wiping every mark."""
        b, n, cur, nx, t, frm, mark, via = self.b, len(self.via), self.cur, self.nx, self.t, self.frm, self.mark, self.via
        tr = [b._lab() for _ in range(n + 1)]
        cand = [b._lab() for _ in range(n)]
        back, down, done = b._lab(), b._lab(), b._lab()
        b._emit("JEQ", cur, NULL, done)
        b._place(tr[0])
        start = len(b._ins)
        b._nloop += 1
        for i in range(n):
            if i:
                b._place(tr[i])
            b._emit("GET", nx, cur, via[i])
            b._emit("JEQ", nx, NULL, tr[i + 1] if i + 1 < n else back)
            b._emit("GET", t, nx, mark)
            b._emit("JEQ", t, cur, cand[i])
        b._place(back)
        b._emit("GET", t, cur, mark)
        b._emit("JEQ", t, cur, done)
        b._emit("SET", cur, mark, NULL)
        b._emit("COPY", frm, cur)
        b._emit("COPY", cur, t)
        for i in range(n - 1):
            b._emit("GET", t, cur, via[i])
            b._emit("JEQ", t, frm, tr[i + 1])
        b._emit("JMP", back)
        for i in range(n):
            b._place(cand[i])
            b._emit("JEQ", nx, cur, tr[i + 1] if i + 1 < n else back)
            b._emit("JMP", down)
        b._place(tr[n])
        b._place(down)
        b._emit("COPY", cur, nx)
        b._emit("JMP", tr[0])
        b._spans.append((start, len(b._ins) - 1))
        b._place(done)
        b._nloop -= 1
        b._emit("SET", cur, mark, NULL)


class Builder:
    """The API of a program. Every public method here is a construct of the language (see SYNTAX.md)."""

    def __init__(self):
        self._ins, self._spans, self._vars = [], [], []
        self._fieldnames, self._flags, self._atom_of = [], [], {}
        self._stack, self._nblock, self._condstack, self._loops, self._reaches = [0], 0, [], [], []
        self._nloop = self._structural = 0
        self._tested = False
        self._pending = None
        self._nlab = 0
        self._chunknew, self._newcounts = 0, []
        self._resvars = []

    # ---- internals ----
    def _err(self, msg):
        raise LangError("line %d: %s" % (_site()[0], msg))

    def _lab(self):
        self._nlab += 1
        return "L%d" % self._nlab

    def _check_pending(self):
        if self._pending is not None:
            p, self._pending = self._pending, None
            raise LangError("line %d: a %s was made but not used in a `with` (it must be written `with b....:`)" % (_site()[0], type(p).__name__.strip("_").lower()))

    def _emit(self, op, *args):
        self._check_pending()
        if len(self._ins) >= MAX_INS:
            self._err("more than %d instructions emitted" % MAX_INS)
        line, cons = _site()
        if op == "NEW" and self._nloop == 0:
            self._chunknew += 1
            if self._chunknew > ENTITIES:
                self._err("more than %d entities are made outside loops in one chunk (use b.cut(keep=[...]) or fewer nodes)" % ENTITIES)
        self._ins.append((op, args, line, cons))

    def _place(self, name):
        self._ins.append(("LABEL", (name,), 0, None))

    def _mk(self, name=None):
        self._check_pending()
        v = Var(len(self._vars), name, self._stack[-1], _site()[0])
        self._vars.append(v)
        return v

    def _use(self, v, what="value"):
        if v is None:
            return NULL
        if not isinstance(v, Var):
            self._err("%s must be a value made by the builder (or None for null), got %s" % (what, type(v).__name__))
        if v._dead:
            self._err("%s was freed" % (v._name or "a value"))
        if v._block not in self._stack:
            self._err("%s was made inside a block that has ended (line %d); make it before the block with b.var() and use b.assign inside" % (v._name or "a value", v._line))
        return v

    def _lbl(self, f):
        if not isinstance(f, str):
            self._err("a field is named by a string, got %r" % (f,))
        if f not in self._fieldnames:
            if len(self._fieldnames) >= 4:
                self._err("field %r would be the fifth distinct field name; the core has 4 labels (%s)" % (f, ", ".join(self._fieldnames)))
            self._fieldnames.append(f)
        return self._fieldnames.index(f)

    def _open(self, taint):
        self._nblock += 1
        self._stack.append(self._nblock)
        self._condstack.append(bool(taint))

    def _close(self):
        self._stack.pop()
        self._condstack.pop()

    def _leave(self, ctl, kind, x, y):
        if not any(ctl is l for l in self._loops):
            self._err("break/continue outside the loop it belongs to")
        if kind == "jump":
            self._emit("JMP", ctl._end)
            return
        if kind == "cont":
            self._emit("JMP", ctl._cont)
            return
        x, y = self._use(x), self._use(y)
        if (isinstance(x, Var) and x._taint) or (isinstance(y, Var) and y._taint):
            self._tested = True
        if kind == "same":
            self._emit("JEQ", x, y, ctl._end)
        else:
            skip = self._lab()
            self._emit("JEQ", x, y, skip)
            self._emit("JMP", ctl._end)
            self._place(skip)

    def _innermost(self):
        if not self._loops:
            self._err("break/continue outside a loop")
        return self._loops[-1]

    def _cond(self, kind, x, y, then, otherwise):
        x, y = self._use(x, "operand"), self._use(y, "operand")
        taint = (isinstance(x, Var) and x._taint) or (isinstance(y, Var) and y._taint)
        c = _Cond(self, kind, x, y, taint)
        if then is None and otherwise is None:
            self._check_pending()
            self._pending = c
            return c
        if then is None:
            self._err("otherwise= needs then=")
        with c:
            then()
        if otherwise is not None:
            with c.otherwise():
                otherwise()
        return None

    # ---- values ----
    def new(self, name=None):
        """A new entity (all fields null)."""
        v = self._mk(name)
        self._emit("NEW", v)
        return v

    def node(self, **fields):
        """A new entity with some fields set: b.node(value=a, next=c). A field given as None stays null."""
        v = self._mk()
        self._emit("NEW", v)
        for k, y in fields.items():
            if y is not None:
                self._emit("SET", v, self._lbl(k), self._use(y))
        return v

    def nodes(self, *names):
        """A dict name -> new entity, one NEW each."""
        return {n: self.new(n) for n in names}

    def atom(self, name):
        """The atom NAME: one entity made the first time, the same value on every call; compared by identity. Only at top level, not in a block."""
        if self._stack != [0]:
            self._err("atoms are made at top level, outside any block or loop")
        if name not in self._atom_of:
            self._atom_of[name] = self.new(name)
        return self._use(self._atom_of[name])

    def atoms(self, *names):
        return {n: self.atom(n) for n in names}

    def var(self, x=None):
        """A value that starts as a copy of x (null if None) and can be changed with b.assign."""
        v = self._mk()
        self._emit("COPY", v, self._use(x))
        v._taint = isinstance(x, Var) and x._taint
        return v

    def assign(self, dst, src):
        """dst := src (dst is a value made by b.var, b.get, b.new ...)."""
        dst, s = self._use(dst), self._use(src)
        if dst is NULL:
            self._err("cannot assign to null")
        self._emit("COPY", dst, s)
        dst._taint = dst._taint or (isinstance(s, Var) and s._taint)

    def get(self, x, *fields):
        """A new value: the field of x; with several names, follow them one after another (null stays null)."""
        if not fields:
            self._err("b.get needs at least one field name")
        x = self._use(x)
        labs = [self._lbl(f) for f in fields]
        v = self._mk()
        self._emit("GET", v, x, labs[0])
        for l in labs[1:]:
            self._emit("GET", v, v, l)
        v._taint = True
        return v

    def get_into(self, dst, x, field):
        """dst := field of x (dst made earlier with b.var())."""
        dst, x = self._use(dst), self._use(x)
        if dst is NULL:
            self._err("cannot assign to null")
        self._emit("GET", dst, x, self._lbl(field))
        dst._taint = True

    def set(self, x, field, y=None):
        """Field of x := y (None sets it to null). x must hold an entity at run time (the core fails on a null x)."""
        x = self._use(x)
        if x is NULL:
            self._err("cannot set a field of null")
        self._emit("SET", x, self._lbl(field), self._use(y))

    def free(self, x):
        """Optional: say a value is not used again (registers are given by live range anyway); later use is refused."""
        v = self._use(x)
        if v is not NULL:
            v._dead = True

    def fields(self, *names):
        """Optional: fix the numbering of field names (the first is label 0). Names are otherwise numbered by first use."""
        for n in names:
            self._lbl(n)

    # ---- conditions ----
    def if_same(self, x, y, then=None, otherwise=None):
        return self._cond("same", x, y, then, otherwise)

    def if_differ(self, x, y, then=None, otherwise=None):
        return self._cond("differ", x, y, then, otherwise)

    def if_null(self, x, then=None, otherwise=None):
        return self._cond("same", x, None, then, otherwise)

    def if_not_null(self, x, then=None, otherwise=None):
        return self._cond("differ", x, None, then, otherwise)

    # ---- loops ----
    def _form(self, f):
        self._check_pending()
        self._pending = f
        return f

    def loop(self):
        """with b.loop() as L: the body repeats until a break_* of L (or of b) leaves it."""
        self._check_pending()
        return self._form(_LoopForm(self, "loop", ()))

    def walk(self, head, field):
        """with b.walk(head, "next") as cur: the body runs for each cell from head along `field` until null. cur is the cell."""
        h = self._use(head)
        return self._form(_LoopForm(self, "walk", (h, self._lbl(field))))

    def walk_pair(self, head1, head2, field):
        """with b.walk_pair(h1, h2, "next") as (x, y): both lists in step, until either ends (x or y is then null after the block)."""
        h1, h2 = self._use(head1), self._use(head2)
        return self._form(_LoopForm(self, "pair", (h1, h2, self._lbl(field))))

    def reach(self, root, via, mark, clear=True):
        """with b.reach(root, via=["d0","d1"], mark="m") as node: the body runs once for every entity reachable from root (root included) along the
        fields in via, with a visited mark in field `mark` (a field name no data uses). The marks are wiped afterwards unless clear=False."""
        r = self._use(root)
        if isinstance(via, str) or not via:
            self._err("via is a non-empty list of field names")
        labs = [self._lbl(f) for f in via]
        m = self._lbl(mark)
        if m in labs or len(set(labs)) != len(labs):
            self._err("via fields must be distinct and different from the mark field")
        return self._form(_Reach(self, r, labs, m, clear))

    def skip_children(self):
        """Inside b.reach: do not go below the current node."""
        if not self._reaches:
            self._err("skip_children outside b.reach")
        self._emit("JMP", self._reaches[-1].back)

    def break_(self):
        self._leave(self._innermost(), "jump", None, None)

    def continue_(self):
        self._leave(self._innermost(), "cont", None, None)

    def break_if_null(self, v):
        self._leave(self._innermost(), "same", v, None)

    def break_if_not_null(self, v):
        self._leave(self._innermost(), "differ", v, None)

    def break_if_same(self, x, y):
        self._leave(self._innermost(), "same", x, y)

    def break_if_differ(self, x, y):
        self._leave(self._innermost(), "differ", x, y)

    # ---- answers ----
    def out(self, *names):
        """Declare flags (outputs)."""
        for n in names:
            if not isinstance(n, str) or n in self._flags:
                self._err("flag names are distinct strings; %r" % (n,))
            self._flags.append(n)
            if (len(self._flags) - 1) % 4 == 0:
                r = Var(len(self._vars), "result", 0, _site()[0])
                r._first, r._last = -1, INF
                self._vars.append(r)
                self._resvars.append(r)

    def raise_flag(self, name):
        """Raise a declared flag. Allowed only under a core test: inside b.if_*, inside walk/reach, or after a loop that broke on a value read with b.get."""
        if name not in self._flags:
            self._err("flag %r was not declared with b.out" % (name,))
        if not (any(self._condstack) or self._structural or self._tested):
            self._err("raise_flag %r is not under a core test (put it inside b.if_* on a value read with b.get)" % (name,))
        i = self._flags.index(name)
        r = self._resvars[i // 4]
        self._emit("SET", r, i % 4, r)

    def cut(self, keep=()):
        """End a chunk: the host keeps only what the values in keep (and the flags) reach, and the next chunk starts from that. Top level only."""
        if self._stack != [0] or self._loops:
            self._err("b.cut only at top level")
        ks = [self._use(k, "keep entry") for k in keep]
        self._emit("CUT", *[k for k in ks if k is not NULL])
        self._newcounts.append(self._chunknew)
        self._chunknew = 0


def _check_ast(source):
    try:
        tree = ast.parse(source, USER)
    except SyntaxError as e:
        raise LangError("line %s: syntax error: %s" % (e.lineno, e.msg))
    for n in ast.walk(tree):
        line = getattr(n, "lineno", 0)
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            raise LangError("line %d: no imports; the library is `b`" % line)
        if isinstance(n, ast.While):
            raise LangError("line %d: no `while` in the host language; use `for` over a range or a list (a core loop is `with b.loop()`)" % line)
        if isinstance(n, (ast.ClassDef, ast.Try, ast.Global, ast.Nonlocal)):
            raise LangError("line %d: %s is not available" % (line, type(n).__name__))
        if isinstance(n, ast.Attribute) and n.attr.startswith("_"):
            raise LangError("line %d: attribute %r is not available" % (line, n.attr))
        if isinstance(n, ast.Name) and n.id.startswith("__"):
            raise LangError("line %d: name %r is not available" % (line, n.id))
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and "__" in n.value:
            raise LangError("line %d: a string with a double underscore is not available" % line)
    return tree


SAFE = {k: getattr(builtins, k) for k in ("range", "len", "enumerate", "zip", "list", "dict", "set", "tuple", "sorted", "min", "max", "sum", "str", "int",
                                           "bool", "abs", "reversed", "any", "all", "isinstance", "map", "filter", "repr", "divmod", "round")}


def _tb_line(tb):
    line = 0
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == USER:
            line = tb.tb_lineno
        tb = tb.tb_next
    return line


def _run_program(source):
    code = compile_ast(_check_ast(source))
    ns = {"__builtins__": dict(SAFE), "__name__": "program"}
    steps = [0]

    def local(frame, event, arg):
        steps[0] += 1
        if steps[0] > MAX_STEPS:
            raise LangError("line %d: the program runs too long on the host" % frame.f_lineno)
        return local

    def trace(frame, event, arg):
        return local if frame.f_code.co_filename == USER else None

    b = Builder()
    old = sys.gettrace()
    try:
        sys.settrace(trace)
        exec(code, ns)
        if not callable(ns.get("program")):
            raise LangError("the source must define `def program(b):`")
        ns["program"](b)
    except LangError as e:
        if str(e).startswith(("line ", "the source")):
            raise
        raise LangError("line %d: %s" % (_tb_line(sys.exc_info()[2]), e))
    except RecursionError:
        raise LangError("the program recurses too deeply on the host")
    except Exception as e:
        raise LangError("line %d: %s: %s" % (_tb_line(sys.exc_info()[2]), type(e).__name__, e))
    finally:
        sys.settrace(old)
    return b


def compile_ast(tree):
    return builtins.compile(tree, USER, "exec")


def _touches(op, a):
    if op == "NEW":
        return [a[0]]
    if op in ("GET", "COPY"):
        return [a[1], a[0]]
    if op == "SET":
        return [a[0], a[2]]
    if op == "JEQ":
        return [a[0], a[1]]
    return []


def _allocate(b, ins, spans):
    for i, (op, a, line, cons) in enumerate(ins):
        for v in _touches(op, a):
            if isinstance(v, Var):
                v._first, v._last = min(v._first, i), max(v._last, i)
    for _ in range(3):
        for s, e in spans:
            for v in b._vars:
                if v._first < s <= v._last < e:
                    v._last = e
    for c, x in enumerate(ins):
        if x[0] != "CUT":
            continue
        keep = {id(v) for v in x[1]}
        for v in b._vars:
            if v._first < c < v._last < INF and id(v) not in keep:
                raise LangError("line %d: %s (made on line %d) is used after this cut but is not in keep" % (x[2], v._name or "a value", v._line))
    vs = sorted((v for v in b._vars if v._last >= 0), key=lambda v: (v._first, v._id))
    active, free = [], list(range(1, REGS + 1))
    for v in vs:
        done = [u for u in active if u._last <= v._first]
        active = [u for u in active if u._last > v._first]
        free += [u._reg for u in done]
        if not free:
            live = ", ".join("%s (line %d)" % (u._name or "a value", u._line) for u in active)
            line = ins[v._first][2] if 0 <= v._first < len(ins) else 0
            raise LangError("line %d: out of registers: more than %d values are live at once: %s" % (line, REGS, live))
        free.sort()
        v._reg = free.pop(0)
        active.append(v)


def _text(x):
    return "r0" if x is NULL else "r%d" % x._reg


def compile(source):  # noqa: A001
    b = _run_program(source)
    b._check_pending()
    b._emit("HALT")
    b._newcounts.append(b._chunknew)
    nres = len(b._resvars)
    if b._newcounts[0] + nres > ENTITIES:
        raise LangError("line 0: more than %d entities are made outside loops in the first chunk (with %d result entities for the flags)" % (ENTITIES, nres))
    ins = [("NEW", (r,), 0, "flags") for r in b._resvars] + b._ins
    spans = [(s + nres, e + nres) for s, e in b._spans]
    _allocate(b, ins, spans)
    resregs = {r._reg for r in b._resvars}
    chunks, keeps, cur, counts, order, listing = [], [], [], {}, [], []
    for i, (op, a, line, cons) in enumerate(ins):
        if op == "LABEL":
            cur.append("%s:" % a[0])
            continue
        if op == "CUT":
            cur.append("    HALT")
            listing.append("  HALT   ; end of chunk (cut, line %d)" % line)
            chunks.append(cur)
            keeps.append(sorted({v._reg for v in a if v._last > i} | resregs))
            cur = []
            continue
        if op == "NEW":
            s = "NEW %s" % _text(a[0])
        elif op == "GET":
            s = "GET %s %s %d" % (_text(a[0]), _text(a[1]), a[2])
        elif op == "SET":
            s = "SET %s %d %s" % (_text(a[0]), a[1], _text(a[2]))
        elif op == "COPY":
            s = "COPY %s %s" % (_text(a[0]), _text(a[1]))
        elif op == "JEQ":
            s = "JEQ %s %s %s" % (_text(a[0]), _text(a[1]), a[2])
        elif op == "JMP":
            s = "JMP %s" % a[0]
        else:
            s = "HALT"
        cur.append("    " + s)
        key = (line, cons or "")
        if key not in counts:
            counts[key] = 0
            order.append(key)
        counts[key] += 1
        listing.append("  %s   ; line %d %s" % (s, line, cons or ""))
    chunks.append(cur)
    keeps.append(sorted(resregs))
    texts = ["\n".join(c) + "\n" for c in chunks]
    n_ins = 0
    for t in texts:
        try:
            n_ins += len(asm.assemble(t))
        except asm.AsmError as e:
            raise LangError("internal: %s" % e)
    outputs = {n: [b._resvars[i // 4]._reg, i % 4] for i, n in enumerate(b._flags)}
    top = max([v._reg for v in b._vars if v._reg] or [0])
    rep = ["K4: the host ran the program and emitted %d instructions in %d chunk(s) (all counted as host work); highest register r%d; %d flags in %d result entities"
           % (n_ins, len(texts), top, len(b._flags), nres),
           "fields: " + (", ".join("%s=%d" % (n, i) for i, n in enumerate(b._fieldnames)) or "none"),
           "instructions per source line (line 0 = result entities and the final HALT):"]
    for key in sorted(order):
        rep.append("  line %d  %-14s %d" % (key[0], key[1], counts[key]))
    rep.append("listing:")
    rep += listing
    result = {"outputs": outputs, "report": "\n".join(rep)}
    if len(texts) == 1:
        result["rel"] = texts[0]
    else:
        result["chunks"] = [{"rel": t, "keep": k} for t, k in zip(texts, keeps)]
    return result
