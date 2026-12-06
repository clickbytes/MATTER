"""Q-0020: the orbital counts with a sum done in place, on the pinned core. The evidence of claims C-0052 to C-0054.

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
RUN = os.path.join(ROOT, "analysis", "q0020", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0020.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0020_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0008(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0020-")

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

    def test_the_saved_result_is_what_the_script_writes(self):
        code, result = self.run_with("clean")
        self.assertEqual(code, 0)        # since 0.22: the four runs of levels 63 and 64 are loaded (the driver's buffer was enlarged)
        with open(SAVED, encoding="utf-8") as f:
            self.assertEqual(json.load(f), result)

    def test_the_levels_reached_are_those_of_the_formulas(self):
        _, result = self.run_with("levels")
        obs = result["observed"]
        b = lambda m: m.bit_length()
        ip1 = lambda n: 1 + 2 * b(n * n) + sum(b(2 * l + 1) for l in range(1, n))
        ip2 = lambda n: 1 + 2 * b(n * n) + (b(2 * n - 1) if n > 1 else 0)
        ip3 = lambda n: 1 + 2 * b(n * n) + 2 * b(2 * n - 1) + 2
        for op, f, ns in (("IP1", ip1, range(1, 9)), ("IP2", ip2, (1, 2, 3, 4, 5, 6, 7, 8, 16, 24)), ("IP3", ip3, (8, 16, 17))):
            for n in ns:
                got = obs["%s:%d" % (op, n)]
                if f(n) <= 32:
                    self.assertEqual((got["status"], got["allocations"], got["value"]), ("HALTED", f(n), True), (op, n))
                else:
                    self.assertEqual((got["status"], got["error"]), ("FAILED", "OOM"), (op, n))

    def test_the_limit_at_level_64_is_where_the_formula_puts_it(self):
        _, result = self.run_with("level64")
        obs = result["observed"]
        self.assertEqual((obs["IP2:63"]["status"], obs["IP2:63"]["allocations"], obs["IP2:63"]["value"]), ("HALTED", 32, True))
        self.assertEqual((obs["IP2:64"]["status"], obs["IP2:64"]["error"]), ("FAILED", "OOM"))
        for key in ("IP1:63", "IP1:64"):
            self.assertEqual(obs[key]["status"], "FAILED")

    def test_a_rewrite_that_leaves_old_bits_is_seen(self):
        _, result = self.run_with("stale", STALE_BITS=True)
        self.assertFalse(result["observed"]["IP2:3"]["value"])

    def test_a_sum_that_drops_its_carry_is_seen(self):
        _, result = self.run_with("nocarry", NO_CARRY=True)
        self.assertFalse(result["observed"]["IP1:3"]["value"])


if __name__ == "__main__":
    unittest.main()
