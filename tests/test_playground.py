"""The playground's host side: the assembler, the generators and the locked predictions. No core is run here."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "playground"))
import asm, gen, predict   # noqa: E402


class AssemblerTest(unittest.TestCase):
    def test_a_program_assembles_with_labels_and_macros(self):
        ins = asm.assemble("CHAIN r1 3 r2\nloop: GET r1 r1 0\nJEQ r1 r0 end\nJMP loop\nend: HALT")
        self.assertEqual(ins[-1], (6,))
        self.assertEqual(len(asm.to_bytes(ins)), 20 + 16 * len(ins))

    def test_each_mistake_is_named_with_its_line(self):
        for text, part in [("SET r1 7 r1", "line 1"), ("FOO r1", "unknown instruction"), ("NEW r16", "register"),
                           ("JEQ r1 r1 nowhere", "jump target"), ("NEW r1 r2", "operand"), ("a: NEW r1\na: HALT", "twice"), ("", "empty")]:
            with self.assertRaises(asm.AsmError) as cm:
                asm.assemble(text)
            self.assertIn(part, str(cm.exception))

    def test_the_bytes_are_those_of_the_analysis_driver(self):
        sys.path.insert(0, os.path.join(ROOT, "analysis", "q0002"))
        import importlib.util
        spec = importlib.util.spec_from_file_location("q2run", os.path.join(ROOT, "analysis", "q0002", "run.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        ins = [(1, 1), (1, 2), (3, 2, 0, 1), (6,)]
        self.assertEqual(asm.to_bytes(ins), m.program_bytes(ins))


class GeneratorTest(unittest.TestCase):
    def test_every_generated_program_assembles_and_stays_under_the_loader_limit(self):
        for k in ("simultaneous", "sequential"):
            self.assertLess(len(asm.assemble(gen.closed_world(k))), 1000)
        for p in gen.PARTS:
            self.assertLess(len(asm.assemble(gen.parity_program(p))), 1000)
            self.assertLess(len(asm.assemble(gen.ghz_program(p))), 1000)

    def test_const_is_a_chain_and_refuses_the_scratch_register(self):
        self.assertEqual(asm.assemble("CONST r1 3"), asm.assemble("CHAIN r1 3 r15"))
        with self.assertRaises(asm.AsmError):
            asm.assemble("CONST r15 3")

    def test_the_generators_give_the_counts_of_the_analyses(self):
        self.assertEqual(len(gen.sequences("ABDS")), 65)
        self.assertEqual(len(gen.tuples("AB", 4)), 31)
        self.assertEqual(len(gen.tuples("AB0", 4)), 121)
        self.assertEqual(len(asm.assemble(gen.const_program(5))), 14)

    def test_the_checked_in_examples_assemble(self):
        d = os.path.join(ROOT, "playground", "examples")
        for name in sorted(os.listdir(d)):
            if name.endswith(".rel") and name != "bad.rel":
                asm.assemble(open(os.path.join(d, name), encoding="utf-8").read())
        with self.assertRaises(asm.AsmError):
            asm.assemble(open(os.path.join(d, "bad.rel"), encoding="utf-8").read())


class PredictionTest(unittest.TestCase):
    def test_every_prediction_has_a_known_outcome_and_a_reason(self):
        nodes = predict.all_nodes()
        for k, v in nodes.items():
            self.assertIn(v["expect"], ("core_better", "tie", "baseline_better", "differ", "info"), k)
            self.assertTrue(v["why"], k)

    def test_the_predictions_are_unchanged_since_the_lock(self):
        status = predict.status()
        self.assertNotIn("CHANGED", status)
        self.assertNotIn("not locked", status)
        self.assertEqual(status.count("unchanged since"), len(predict.files()))


if __name__ == "__main__":
    unittest.main()
