"""Tests of K4. Run from this directory: python -m unittest test_compiler"""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LANG = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, LANG)
sys.path.insert(0, os.path.dirname(LANG))
import chunks, runner  # noqa: E402
import compiler  # noqa: E402
from compiler import LangError, compile  # noqa: E402

RAN = []  # every run result, for the check that no program uses an opcode beyond the six


class K4Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = chunks.Chunks().__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.core.__exit__(None, None, None)

    def run_src(self, src):
        r = runner.run(compile(src), self.core)
        RAN.append(r)
        self.assertEqual(r["status"], "HALTED", r)
        return {k for k, v in r["flags"].items() if v}

    def test_get_set_and_null(self):
        src = """
def program(b):
    A = b.atom("A")
    x = b.node(d0=A)
    y = b.new()
    b.out("x_has", "y_has")
    with b.if_not_null(b.get(x, "d0")):
        b.raise_flag("x_has")
    with b.if_not_null(b.get(y, "d0")):
        b.raise_flag("y_has")
"""
        self.assertEqual(self.run_src(src), {"x_has"})

    def test_same_differ_and_otherwise(self):
        src = """
def program(b):
    A, B = b.atom("A"), b.atom("B")
    x = b.node(f=A, g=A)
    y = b.node(f=A, g=B)
    b.out("same", "differ", "else_ran", "then_ran")
    with b.if_same(b.get(x, "f"), b.get(x, "g")):
        b.raise_flag("same")
    with b.if_differ(b.get(y, "f"), b.get(y, "g")):
        b.raise_flag("differ")
    fx, fy = b.get(x, "f"), b.get(y, "g")
    with b.if_same(fx, fy) as c:
        b.raise_flag("then_ran")
    with c.otherwise():
        b.raise_flag("else_ran")
"""
        self.assertEqual(self.run_src(src), {"same", "differ", "else_ran"})

    def test_callable_branches(self):
        src = """
def program(b):
    x = b.new()
    b.out("a", "b")
    v = b.get(x, "f")
    b.if_null(v, then=lambda: b.raise_flag("a"), otherwise=lambda: b.raise_flag("b"))
"""
        self.assertEqual(self.run_src(src), {"a"})

    def test_walk_a_list(self):
        src = """
def program(b):
    cells = [b.new() for _ in range(6)]
    for i in range(5):
        b.set(cells[i], "next", cells[i + 1])
    z = b.new()
    tail = cells[5]
    head = cells[0]
    mid = cells[3]
    for c in (cells[1], cells[2], cells[4]):
        b.free(c)
    b.out("on_mid", "on_z", "last_is_tail")
    with b.walk(head, "next") as cur:
        with b.if_same(cur, mid):
            b.raise_flag("on_mid")
        with b.if_same(cur, z):
            b.raise_flag("on_z")
        with b.if_null(b.get(cur, "next")):
            with b.if_same(cur, tail):
                b.raise_flag("last_is_tail")
"""
        self.assertEqual(self.run_src(src), {"on_mid", "last_is_tail"})

    def test_reach_with_a_cycle_and_repeated_roots(self):
        src = """
def program(b):
    C = b.atoms("C1", "C2")
    w1, w2, u = b.new(), b.new(), b.new()
    b.set(w1, "d0", w2); b.set(w1, "d1", C["C1"])
    b.set(w2, "d0", w1)
    b.set(u, "d0", C["C2"])
    roots = {"w1": w1, "w2": w2, "u": u}
    for n in roots:
        for c in C:
            b.out(n + "_on_" + c)
    for n, r in roots.items():
        with b.reach(r, via=["d0", "d1"], mark="m") as node:
            for c in C:
                with b.if_same(node, C[c]):
                    b.raise_flag(n + "_on_" + c)
"""
        self.assertEqual(self.run_src(src), {"w1_on_C1", "w2_on_C1", "u_on_C2"})

    def test_reach_prune(self):
        src = """
def program(b):
    A = b.atom("A")
    r, m, leaf = b.new(), b.new(), b.new()
    b.set(r, "d0", m); b.set(m, "d0", leaf); b.set(leaf, "d0", A)
    b.out("saw_a", "saw_leaf")
    with b.reach(r, via=["d0"], mark="m") as node:
        with b.if_same(node, A):
            b.raise_flag("saw_a")
        with b.if_same(node, m):
            b.skip_children()
        with b.if_same(node, leaf):
            b.raise_flag("saw_leaf")
"""
        self.assertEqual(self.run_src(src), set())

    def test_walk_pair_compare_lists(self):
        src = """
def program(b):
    A = b.atoms("x", "y", "z")
    def build(vs):
        nxt = None
        for v in reversed(vs):
            nxt = b.node(value=A[v], next=nxt)
        return nxt
    p, q = build(["x", "y", "z"]), build(["x", "z", "z"])
    b.out("differ_at_1", "differ_at_2")
    pos = b.var()
    with b.walk_pair(p, q, "next") as (u, v):
        with b.if_differ(b.get(u, "value"), b.get(v, "value")):
            b.raise_flag("differ_at_1")
            b.break_()
"""
        self.assertEqual(self.run_src(src), {"differ_at_1"})

    def test_loop_with_break_and_assign(self):
        src = """
def program(b):
    A = b.atom("A")
    n = b.node(next=b.node(next=b.node(next=b.node(v=A))))
    cur = b.var(n)
    b.out("found", "steps_ok")
    with b.loop() as L:
        L.break_if_null(cur)
        with b.if_not_null(b.get(cur, "v")):
            b.raise_flag("found")
            L.break_()
        b.get_into(cur, cur, "next")
"""
        self.assertEqual(self.run_src(src), {"found"})

    def test_chunks_with_a_cut(self):
        src = """
def program(b):
    C = b.atom("C")
    x = b.node(mark=C)
    b.out("carried")
    for i in range(10):
        y = b.node(mark=b.get(x, "mark"))
        x = b.var(y)
        if i % 3 == 2:
            b.cut(keep=[x, C])
    with b.if_same(b.get(x, "mark"), C):
        b.raise_flag("carried")
"""
        c = compile(src)
        self.assertIn("chunks", c)
        self.assertGreater(len(c["chunks"]), 2)
        r = runner.run(c, self.core)
        RAN.append(r)
        self.assertEqual(r["status"], "HALTED")
        self.assertTrue(r["flags"]["carried"])

    def test_refusals(self):
        bad = {
            "import": "import os\ndef program(b):\n    pass\n",
            "while": "def program(b):\n    while True:\n        pass\n",
            "dunder": "def program(b):\n    x = b.__class__\n",
            "flag outside a core test": "def program(b):\n    b.out('f')\n    b.raise_flag('f')\n",
            "python tests a core value": "def program(b):\n    x = b.new()\n    if x:\n        pass\n",
            "undeclared flag": "def program(b):\n    x = b.new()\n    with b.if_null(b.get(x, 'f')):\n        b.raise_flag('g')\n",
            "five fields": "def program(b):\n    x = b.new()\n    for f in 'abcde':\n        b.set(x, f, x)\n",
            "no with": "def program(b):\n    x = b.new()\n    b.if_null(x)\n    b.new()\n",
            "value out of its block": "def program(b):\n    x = b.new()\n    with b.if_null(b.get(x, 'f')):\n        y = b.new()\n    b.set(y, 'f', x)\n",
            "too many entities": "def program(b):\n    for i in range(40):\n        b.new()\n",
            "no program": "x = 1\n",
        }
        for name, src in bad.items():
            with self.subTest(name):
                with self.assertRaises(LangError) as cm:
                    compile(src)
                if name != "no program":
                    self.assertIn("line", str(cm.exception))

    def test_out_of_registers_is_refused(self):
        src = "def program(b):\n    xs = [b.new() for _ in range(16)]\n    for x in xs:\n        b.set(x, 'f', xs[0])\n"
        with self.assertRaises(LangError) as cm:
            compile(src)
        self.assertIn("registers", str(cm.exception))

    def test_registers_are_reused_after_last_use(self):
        src = "def program(b):\n    for i in range(25):\n        x = b.new()\n        b.set(x, 'f', x)\n        b.free(x)\n" \
              "    b.out('f')\n"
        compile(src)  # 25 entities, never more than 2 live: the registers are reused

    def test_report_names_source_lines(self):
        c = compile("def program(b):\n    x = b.new()\n    b.set(x, 'f', x)\n")
        self.assertIn("line 2", c["report"])
        self.assertIn("line 3", c["report"])

    def test_the_worked_example_of_syntax_md(self):
        text = open(os.path.join(HERE, "SYNTAX.md")).read()
        src = text.split("```python\n")[1].split("```")[0]
        self.assertEqual(self.run_src(src), {"has_done", "t2_all_done", "under_ceo_ann"})
        self.assertLessEqual(len(text.splitlines()), 120)

    def test_only_the_six_operations(self):
        self.assertTrue(RAN)
        for r in RAN:
            self.assertEqual(r["opcodes_beyond_the_six"], 0)


if __name__ == "__main__":
    unittest.main()
