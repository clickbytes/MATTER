import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))   # playground/lang
import runner  # noqa: E402
import chunks  # noqa: E402

C = runner.load_compiler("k3")
CORE = None


def setUpModule():
    global CORE
    CORE = chunks.Chunks().__enter__()


def tearDownModule():
    CORE.__exit__(None, None, None)


def run(src):
    r = runner.run(C.compile(src), CORE)
    assert r["status"] == "HALTED", r
    return r


def raised(src):
    return sorted(k for k, v in run(src)["flags"].items() if v)


class Fields(unittest.TestCase):
    def test_null_set_same(self):
        src = """
atom A B
node x f=A g=A
node y f=B
flag x_has_f = set(x.f)
flag y_has_g = set(y.g)
flag y_no_g = null(y.g)
flag x_f_is_g = same(x.f, x.g)
flag x_f_is_y_f = same(x.f, y.f)
flag nulls_not_same = same(y.g, y.g)
flag differ = not same(x.f, y.f)
"""
        self.assertEqual(raised(src), ["differ", "x_f_is_g", "x_has_f", "y_no_g"])

    def test_paths_through_null_and_several_steps(self):
        src = """
atom A
node a next=b
node b next=c
node c v=A
node e
flag deep = same(a.next.next.v, A)
flag short = set(a.next.next.next)
flag through_null = set(e.next.next.v)
flag null_path = null(e.next.v)
"""
        self.assertEqual(raised(src), ["deep", "null_path"])

    def test_shared_label_fields_do_not_read_each_other(self):
        # found and designed are on different nodes; reading one on the other's node must give null
        src = """
atom YES S
node c1 search=q1
node c2 search=q2
node q1 designed=YES
node q2 found=YES
flag c1_found = set(c1.search.found)
flag c2_designed = set(c2.search.designed)
flag c1_designed = set(c1.search.designed)
flag c2_found = set(c2.search.found)
"""
        self.assertEqual(raised(src), ["c1_designed", "c2_found"])

    def test_boolean_and_helpers(self):
        src = """
atom A B
node x p=A q=B
let has_p = set(x.p)
let has_r = set(x.r)
flag a = has_p and not has_r
flag b = has_r or null(x.q)
flag c = (has_p or has_r) and (set(x.q) and not null(x.p))
flag d = not (has_p and set(x.q))
node y r=A
"""
        self.assertEqual(raised(src), ["a", "c"])


class Walks(unittest.TestCase):
    def test_loop_over_a_linked_list(self):
        src = "atom END\n" + "".join("node a%d next=%s\n" % (i, "a%d" % (i + 1) if i < 11 else "END") for i in range(12)) + """
node z
flag first_to_end = reach(a0, END, via next)
flag first_to_a7 = reach(a0, a7, via next)
flag last_to_a0 = reach(a11, a0, via next)
flag z_to_end = reach(z, END, via next)
flag a0_self = reach0(a0, a0, via next)
flag a0_not_self = reach(a0, a0, via next)
"""
        self.assertEqual(raised(src), ["a0_self", "first_to_a7", "first_to_end"])

    def test_cycle_in_the_data_ends(self):
        src = """
atom FS U
node w1 d0=w2 d1=FS
node w2 d0=w1
node u d0=w1
for V in w1 w2 u : flag $V_on_FS = reach($V, FS, via d0 d1 d2)
for V in w1 w2 u : flag $V_on_U = reach($V, U, via d0 d1 d2)
for V in w1 w2 : flag $V_loops = reach($V, $V, via d0 d1)
flag u_loops = reach(u, u, via d0 d1)
"""
        self.assertEqual(raised(src), ["u_on_FS", "w1_loops", "w1_on_FS", "w2_loops", "w2_on_FS"])

    def test_marks_are_cleared_between_walks(self):
        # the same walk twice, and a second start after a first walk over the same nodes
        src = """
atom T
node a d0=b d1=c
node b d0=c
node c d0=T
flag one = reach(a, T, via d0 d1)
flag two = reach(a, T, via d0 d1)
flag three = reach(b, T, via d0 d1)
flag four = reach(c, a, via d0 d1)
"""
        self.assertEqual(raised(src), ["one", "three", "two"])

    def test_meet_shares_an_ancestor(self):
        src = """
node A d0=X
node B d0=A
node C d0=Y
node D d0=Z d1=Y
node E
node X
node Y
node Z
flag a_b = meet(A, B, via d0 d1)
flag a_c = meet(A, C, via d0 d1)
flag c_d = meet(C, D, via d0 d1)
flag b_d = meet(B, D, via d0 d1)
flag a_e = meet(A, E, via d0 d1)
flag a_a = meet(A, A, via d0 d1)
"""
        self.assertEqual(raised(src), ["a_a", "a_b", "c_d"])

    def test_walk_from_paths_and_template_quantifiers(self):
        src = """
node cell in=tissue
node tissue in=organ
node organ
node rock
node m1 on=cell
node m2 on=organ
node m3 on=rock
node k1 about=cell by=m1
node k2 about=cell by=m2
node k3 about=cell by=m3
for K in k1 k2 k3 : flag $K_same = same($K.by.on, $K.about)
for K in k1 k2 k3 : flag $K_containing = reach($K.about, $K.by.on, via in)
flag some_containing = any(K in k1 k2 k3 : reach($K.about, $K.by.on, via in))
flag all_same = every(K in k1 k2 k3 : same($K.by.on, $K.about))
"""
        self.assertEqual(raised(src), ["k1_same", "k2_containing", "some_containing"])


class Machine(unittest.TestCase):
    def test_only_the_six_operations_and_a_report(self):
        with open(os.path.join(HERE, "SYNTAX.md"), encoding="utf-8") as f:
            example = f.read().split("```\n")[-2]
        for src in (example, "atom A\nnode x f=A\nflag h = set(x.f)\n"):
            compiled = C.compile(src)
            self.assertIn("instructions", compiled["report"])
            r = runner.run(compiled, CORE)
            self.assertEqual(r["opcodes_beyond_the_six"], 0)
            self.assertEqual(r["status"], "HALTED")

    def test_syntax_example_gives_the_flags_it_states(self):
        with open(os.path.join(HERE, "SYNTAX.md"), encoding="utf-8") as f:
            example = f.read().split("```\n")[-2]
        self.assertEqual(raised(example), ["app_has_alt", "app_needs_libc", "app_ui_share", "base_in_loop", "tool_is_leaf", "ui_uses_libm"])

    def test_many_flags_and_names_use_the_directories(self):
        names = ["n%d" % i for i in range(11)]
        src = "atom T\n" + "".join("node %s d0=%s\n" % (n, names[i + 1] if i < 10 else "T") for i, n in enumerate(names))
        src += "".join("flag f_%s = reach(%s, T, via d0)\n" % (n, n) for n in names)
        src += "".join("flag g_%s = reach(%s, n5, via d0)\n" % (n, n) for n in names)
        compiled = C.compile(src)
        self.assertIn("directory", compiled["report"])
        r = runner.run(compiled, CORE)
        self.assertEqual(r["flags"]["f_n0"], True)
        self.assertEqual([n for n in names if r["flags"]["g_" + n]], ["n0", "n1", "n2", "n3", "n4"])

    def test_the_compiler_does_not_decide(self):
        # the flag follows the data: change one field and the answer changes
        a = "atom T\nnode x d0=y\nnode y d0=T\nflag r = reach(x, T, via d0)\n"
        b = "atom T\nnode x d0=y\nnode y\nflag r = reach(x, T, via d0)\n"
        self.assertEqual(raised(a), ["r"])
        self.assertEqual(raised(b), [])


class Refusals(unittest.TestCase):
    def test_refusals_name_the_line(self):
        cases = {
            "atom A\nflag f = set(zz.f)\n": "line 2",                                  # undeclared name
            "atom A\nnode x f=B\nflag f = set(x.f)\n": "line 2",                       # undeclared value
            "node x a=x b=x c=x d=x e=x\nflag f = set(x.a)\n": "line 1",              # five fields
            "node x f=x\nflag f = set(x.zz)\n": "line 2",                              # no node has the field
            "node x f=x\nflag f = reach(x, x, via f\n": "line 2",                      # unbalanced
        }
        for src, where in cases.items():
            with self.assertRaises(C.LangError) as cm:
                C.compile(src)
            self.assertIn(where, str(cm.exception))

    def test_too_many_entities_is_refused(self):
        src = "".join("node n%d next=n%d\n" % (i, i + 1) for i in range(40)) + "node n40\nflag f = reach(n0, n40, via next)\n"
        with self.assertRaises(C.LangError) as cm:
            C.compile(src)
        self.assertIn("entities", str(cm.exception))

    def test_labels_that_cannot_be_kept_apart_are_refused(self):
        # a walk leaves three labels; four fields on one node cannot be given them
        src = "node x a=x b=x c=x d=x\nflag f = reach(x, x, via a)\n"
        with self.assertRaises(C.LangError):
            C.compile(src)


if __name__ == "__main__":
    unittest.main()
