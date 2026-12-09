"""The compiler of playground/relc.py: a .rel program becomes an executable that runs it on the core's C backend. Needs a C compiler (gcc or clang)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "playground"))
import asm  # noqa: E402

HAVE_CC = any(shutil.which(c) for c in ("gcc", "clang", "cc")) and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.c"))


@unittest.skipUnless(HAVE_CC, "needs a C compiler and the submodule vendor/NOVA")
class Relc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import relc
        cls.relc, cls.tmp = relc, tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def build(self, name):
        out = os.path.join(self.tmp.name, name + (".exe" if os.name == "nt" else ""))
        self.relc.compile_rel(os.path.join(ROOT, "playground", "examples", name + ".rel"), out)
        return out

    def test_the_chain_runs_to_a_halt_with_the_counts_of_the_core(self):
        r = json.loads(subprocess.run([self.build("chain"), "--json"], capture_output=True, text=True, check=True).stdout)
        self.assertEqual((r["status"], r["error"], r["executed"], r["entities"]), ("HALTED", "none", 15, 3))
        self.assertEqual(r["relations"][0][0], 2)
        self.assertEqual(r["relations"][1][0], 3)

    def test_the_executable_answers_like_the_program_assembled(self):
        for name in ("tuple", "const", "ghz_whole"):
            ins = asm.assemble(open(os.path.join(ROOT, "playground", "examples", name + ".rel"), encoding="utf-8").read())
            r = json.loads(subprocess.run([self.build(name), "--json"], capture_output=True, text=True, check=True).stdout)
            self.assertEqual(r["instructions"], len(ins), name)
            self.assertEqual(r["status"], "HALTED", name)

    def test_a_program_the_assembler_refuses_is_not_compiled(self):
        with self.assertRaises(asm.AsmError):
            self.relc.compile_rel(os.path.join(ROOT, "playground", "examples", "bad.rel"), os.path.join(self.tmp.name, "bad"))


if __name__ == "__main__":
    unittest.main()
