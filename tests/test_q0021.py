"""Q-0021: the orbital count by a loop that ends on the answer, on the pinned core. The evidence of claims C-0055 to C-0057.

Needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision; skipped, not passed, elsewhere.
"""

import importlib.util
import json
import os
import platform
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(ROOT, "analysis", "q0021", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0021.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0021_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0008(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0021-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_with(self, name, **flags):
        module = load_run(os.path.join(self.tmp, name + ".json"))
        for k, v in flags.items():
            setattr(module, k, v)
        code = module.main()
        with open(module.OUT, encoding="utf-8") as f:
            return code, json.load(f)

    def test_every_run_is_as_predicted(self):
        code, result = self.run_with("clean")
        self.assertEqual(code, 0)
        self.assertEqual([c for c in result["checks"] if not c["ok"]], [])
        with open(SAVED, encoding="utf-8") as f:
            self.assertEqual(json.load(f), result)

    def test_the_limit_is_where_the_formula_puts_it(self):
        _, result = self.run_with("limit")
        b = lambda m: m.bit_length()
        for n in (1, 2, 3, 4, 8, 16, 40, 44, 45, 46, 47):
            d = 1 + 2 * b(n * n) + b(2 * n - 1) + 2
            got = result["observed"]["IP4:%d" % n]
            if d <= 32:
                self.assertEqual((got["status"], got["allocations"], got["value"]), ("HALTED", d, True), n)
            else:
                self.assertEqual((got["status"], got["error"], got["entities"]), ("FAILED", "OOM", 32), n)

    def test_the_driver_loads_a_program_that_the_old_buffer_refused(self):
        """The unrolled count of level 32 has 2,182 instructions; with a 64 KiB line it was refused, and it is not a limit of the core."""
        module = load_run(os.path.join(self.tmp, "long.json"))
        key = "IP2:32"
        code = module.R20.program(key)
        self.assertGreater(len(code), 2046)
        exe = module.Q.build_driver(self.tmp)
        r = module.Q.run_driver(exe, [("long", code)])[0]
        self.assertIn("c", r)
        self.assertEqual(module.STATUS[r["c"]["status"]], "HALTED")

    def test_a_sum_that_drops_its_carry_is_seen(self):
        code, result = self.run_with("nocarry", NO_CARRY=True)
        self.assertNotEqual(code, 0)
        self.assertNotEqual(result["observed"]["IP4:8"]["status"], "HALTED")


if __name__ == "__main__":
    unittest.main()
