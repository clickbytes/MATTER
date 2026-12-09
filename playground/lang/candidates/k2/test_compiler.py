import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LANG = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, LANG)
import runner, chunks  # noqa: E402

K2 = runner.load_compiler("k2")
SEEN = []


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = chunks.Chunks().__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.core.__exit__(None, None, None)

    def go(self, src):
        compiled = K2.compile(src)
        r = runner.run(compiled, self.core)
        self.assertEqual(r["status"], "HALTED", r)
        self.assertEqual(r["opcodes_beyond_the_six"], 0)
        SEEN.append(r)
        return {k for k, v in r["flags"].items() if v}


class Tests(Base):
    def test_field_null_and_same(self):
        got = self.go("""
            atom A, B
            node x { d0: A }
            node y { }
            flag x_has, y_has, x_is_A, x_is_B, differ
            if x.d0 != null { raise x_has }
            if y.d0 != null { raise y_has }
            if x.d0 == A { raise x_is_A }
            if x.d0 == B { raise x_is_B }
            if x.d0 != B { raise differ }
        """)
        self.assertEqual(got, {"x_has", "x_is_A", "differ"})

    def test_if_else_and_or_not(self):
        got = self.go("""
            atom A, B
            flag f1, f2, f3, f4
            if A == B { raise f1 } else { raise f2 }
            if A != B and not A == B { raise f3 }
            if A == B or B == B { raise f4 }
            if A == B and B == B { raise f1 }
        """)
        self.assertEqual(got, {"f2", "f3", "f4"})

    def test_loop_over_a_list(self):
        got = self.go("""
            node a0 { next: a1 } node a1 { next: a2 } node a2 { next: a3 } node a3 { next: a4 } node a4 { }
            flag at_end, hit_a2
            c = a0
            loop {
                if c == a2 { raise hit_a2 }
                n = c.next
                if n == null { raise at_end  break }
                c = n
            }
        """)
        self.assertEqual(got, {"at_end", "hit_a2"})

    def test_while_with_a_path_condition(self):
        got = self.go("""
            node a { next: b } node b { next: c } node c { next: d } node d { }
            flag last_is_d
            p = a
            while p.next != null { p = p.next }
            if p == d { raise last_is_d }
        """)
        self.assertEqual(got, {"last_is_d"})

    def test_walk_macro(self):
        got = self.go("""
            node a { next: b } node b { next: c } node c { }
            node z { }
            flag saw_c, saw_z
            walk(a, next, p) { if p == c { raise saw_c } if p == z { raise saw_z } }
        """)
        self.assertEqual(got, {"saw_c"})

    def test_cycle_in_the_data_with_reach(self):
        got = self.go("""
            atom FS, FS1, U
            node w1 { d0: w2, d1: FS }
            node w2 { d0: w1, d1: FS1 }
            node s { d0: s, d1: w1 }
            flag w1_FS, w1_FS1, w1_U, s_FS, s_U, w1_w1
            reach2(w1, FS, d0, d1, d2) { raise w1_FS }
            reach2(w1, FS1, d0, d1, d2) { raise w1_FS1 }
            reach2(w1, U, d0, d1, d2) { raise w1_U }
            reach2(s, FS, d0, d1, d2) { raise s_FS }
            reach2(s, U, d0, d1, d2) { raise s_U }
            reach2(w1, w1, d0, d1, d2) { raise w1_w1 }
        """)
        self.assertEqual(got, {"w1_FS", "w1_FS1", "s_FS", "w1_w1"})

    def test_marks_are_cleared_so_queries_can_repeat(self):
        src = """
            atom G
            node a { d0: b, d1: c } node b { d0: d } node c { d0: d } node d { d0: G }
            flag first, again
            reach2(a, G, d0, d1, d2) { raise first }
            reach2(a, G, d0, d1, d2) { raise again }
        """
        self.assertEqual(self.go(src), {"first", "again"})

    def test_macro_with_parameters_and_a_block(self):
        got = self.go("""
            node x { f: y } node y { }
            flag r1, r2
            macro check(n, .fld, fl) { if n.fld != null { raise fl } }
            check(x, f, r1)
            check(y, f, r2)
        """)
        self.assertEqual(got, {"r1"})

    def test_node_groups_with_a_cycle_and_a_self_loop(self):
        got = self.go("""
            node a { d0: b } node b { d0: a, d1: b }
            flag ok1, ok2, ok3
            if a.d0.d0 == a { raise ok1 }
            if b.d1 == b { raise ok2 }
            if a.d0.d1.d1 == b { raise ok3 }
        """)
        self.assertEqual(got, {"ok1", "ok2", "ok3"})

    def test_more_than_four_flags_and_registers_reused(self):
        names = ["f%d" % i for i in range(10)]
        body = "\n".join("v%d = new\nif v%d != null { raise f%d }" % (i, i, i) for i in range(10))
        got = self.go("flag " + ", ".join(names) + "\n" + body)
        self.assertEqual(got, set(names))

    def test_else_if_and_fields_statement(self):
        got = self.go("""
            fields value, next
            atom A, B
            node x { value: B, next: x }
            flag fa, fb, fc
            if x.value == A { raise fa } else if x.value == B { raise fb } else { raise fc }
            if x.next.next.value == B { raise fa }
        """)
        self.assertEqual(got, {"fa", "fb"})

    def test_two_marks_and_clear(self):
        got = self.go("""
            node a { d0: x } node b { d0: y } node c { d0: x, d1: z } node x { } node y { } node z { }
            flag ab, ac
            mark_reach2(a, d0, d1, d2)
            mark_reach2(b, d0, d1, d3)
            if x.d2 != null and x.d3 != null { raise ab }
            clear_reach2(a, d0, d1, d2)
            clear_reach2(b, d0, d1, d3)
            mark_reach2(a, d0, d1, d2)
            mark_reach2(c, d0, d1, d3)
            if x.d2 != null and x.d3 != null { raise ac }
            if y.d2 != null { raise ab }
        """)
        self.assertEqual(got, {"ac"})

    def test_refusals(self):
        bad = {
            "recursion": "macro m(a) { m(a) }\nnode x { }\nm(x)",
            "five fields": "node x { a: x, b: x, c: x, d: x, e: x }",
            "33 entities": "\n".join("node n%d { }" % i for i in range(33)),
            "undefined": "flag f\nif q == null { raise f }",
            "undeclared flag": "raise nothing",
            "registers": "\n".join("v%d = new" % i for i in range(16)) + "\n" + "\n".join("v%d.d0 = v0" % i for i in range(16)),
            "number": "x = 5",
        }
        for why, src in bad.items():
            with self.assertRaises(K2.LangError, msg=why) as cm:
                K2.compile(src)
            self.assertIn("line", str(cm.exception), why)

    def test_report_and_determinism(self):
        src = "atom A\nnode x { d0: A }\nflag f\nif x.d0 == A { raise f }\n"
        a, b = K2.compile(src), K2.compile(src)
        self.assertEqual(a, b)
        self.assertIn("line 4", a["report"])
        self.assertIn("instruction(s)", a["report"])

    def test_zz_nothing_beyond_the_six(self):
        self.assertTrue(SEEN)
        self.assertEqual(sum(r["opcodes_beyond_the_six"] for r in SEEN), 0)


if __name__ == "__main__":
    unittest.main()
