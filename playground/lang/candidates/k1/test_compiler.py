import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))   # playground/lang
import runner  # noqa: E402
import chunks  # noqa: E402

C = runner.load_compiler("k1")
CORE = None


def setUpModule():
    global CORE
    CORE = chunks.Chunks().__enter__()


def tearDownModule():
    CORE.__exit__(None, None, None)


def run(src):
    return runner.run(C.compile(src), CORE)


def syntax_example():
    with open(os.path.join(HERE, "SYNTAX.md"), encoding="utf-8") as f:
        text = f.read()
    return text.split("```\n")[1]


WALK = """
schema node { d0, d1, d2, parent }
atom FS, U, X
out on_FS, on_U, on_X
let a = new
let b = new
a.d0 = b
a.d1 = FS
b.d0 = a
b.d1 = U
let cur = a
cur.parent = cur
enter:
if cur == FS goto m_FS
if cur == U goto m_U
if cur == X goto m_X
tries:
let t = cur.d0
if t == null goto try1
let n = t.parent
if n == null goto down
try1:
t = cur.d1
if t == null goto try2
n = t.parent
if n == null goto down
try2:
t = cur.d2
if t == null goto back
n = t.parent
if n == null goto down
back:
let p = cur.parent
if p == cur goto done
t = cur
cur = p
n = cur.d0
if n == t goto try1
n = cur.d1
if n == t goto try2
goto back
down:
t.parent = cur
cur = t
goto enter
m_FS:
raise on_FS
goto tries
m_U:
raise on_U
goto tries
m_X:
raise on_X
goto tries
done:
"""


class K1(unittest.TestCase):
    def test_worked_example(self):
        r = run(syntax_example())
        self.assertEqual(r["status"], "HALTED")
        self.assertEqual(r["flags"], {"has_gold": True, "last_gold": False})

    def test_null_and_identity(self):
        r = run("""schema s { f, g }
atom A, B
out f_null, g_null, same, other
let x = new
x.f = A
let y = x.f
let z = x.g
if z == null goto gn
goto t2
gn:
raise g_null
t2:
let w = x.f
if w == null goto skip1
raise f_null
skip1:
if y == A goto s1
goto t3
s1:
raise same
t3:
if y == B goto s2
goto end
s2:
raise other
end:""")
        self.assertEqual(r["flags"], {"f_null": True, "g_null": True, "same": True, "other": False})

    def test_walk_with_a_cycle_ends(self):
        r = run(WALK)
        self.assertEqual(r["status"], "HALTED")
        self.assertEqual(r["flags"], {"on_FS": True, "on_U": True, "on_X": False})

    def test_loop_over_a_linked_list(self):
        r = run("""schema cell { v, next }
atom ONE, TWO
out found_two, found_one
let c = new
c.v = TWO
let b = new
b.v = ONE
b.next = c
let a = new
a.v = ONE
a.next = b
drop b, c
let cur = a
drop a
loop:
let v = cur.v
if v == TWO goto hit
step:
cur = cur.next
if cur == null goto end
goto loop
hit:
raise found_two
goto step
end:""")
        self.assertEqual(r["flags"], {"found_two": True, "found_one": False})

    def test_many_flags_on_several_result_entities(self):
        names = ["f%d" % i for i in range(10)]
        raised = [1, 4, 5, 9]
        src = "out " + ", ".join(names) + "\n" + "\n".join("raise f%d" % i for i in raised)
        c = C.compile(src)
        self.assertEqual(c["rel"].count("NEW"), 3)
        r = runner.run(c, CORE)
        self.assertEqual([i for i, n in enumerate(names) if r["flags"][n]], raised)

    def test_registers_are_reused_after_last_use(self):
        body = "".join("let x%d = new\nx%d.f = x%d\n" % (i, i, i) for i in range(25))
        src = "schema s { f }\nout ok\n" + body + "let y = new\nraise ok\n"
        r = run(src)    # 26 entities and 1 result entity, with no more than 15 registers
        self.assertTrue(r["flags"]["ok"])

    def test_copy_costs_nothing_when_the_source_dies(self):
        c = C.compile("schema s { f }\nout a\nlet x = new\nlet y = x\ndrop x\ny.f = y\nraise a\n")
        self.assertNotIn("COPY", c["rel"])

    def test_assignment_and_set_to_null(self):
        r = run("""schema s { f }
out cleared, linked
let x = new
let y = new
x.f = y
x.f = null
let z = x.f
if z == null goto c
goto n
c:
raise cleared
n:
x.f = y
z = x.f
if z == y goto l
goto e
l:
raise linked
e:""")
        self.assertEqual(r["flags"], {"cleared": True, "linked": True})

    def test_only_six_operations(self):
        for src in (syntax_example(), WALK):
            self.assertEqual(run(src)["opcodes_beyond_the_six"], 0)

    def test_report_counts_every_line(self):
        c = C.compile(syntax_example())
        self.assertIn("instruction(s)", c["report"])
        total = int(c["report"].split(" instructions in all")[0].split()[-1])
        self.assertEqual(total, len([l for l in c["rel"].splitlines() if l.strip() and not l.strip().endswith(":")]))

    def test_refusals(self):
        bad = {
            "new in a loop": "l:\nlet x = new\ngoto l\n",
            "unknown field": "let x = new\nx.zz = x\n",
            "read before set": "goto a\nlet x = new\na:\nlet y = x\n",
            "undeclared label": "goto nowhere\n",
            "field at two labels": "schema a { p, q }\nschema b { q, p }\n",
            "dropped but read again": "let x = new\nl:\nlet y = x.0\ndrop x\ngoto l\n",
            "too many entities": "\n".join("atom a%d" % i for i in range(33)) + "\n",
            "undeclared flag": "raise nope\n",
            "too many registers": "\n".join("let v%d = new" % i for i in range(16)) + "\n" + "\n".join("v%d.0 = v0" % i for i in range(16)) + "\n",
        }
        for why, src in bad.items():
            with self.assertRaises(C.LangError, msg=why):
                C.compile(src)

    def test_refusal_names_the_line(self):
        with self.assertRaises(C.LangError) as e:
            C.compile("let x = new\nx.zz = x\n")
        self.assertIn("line 2", str(e.exception))

    def test_deterministic(self):
        self.assertEqual(C.compile(WALK), C.compile(WALK))


if __name__ == "__main__":
    unittest.main()
