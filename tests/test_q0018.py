"""Q-0018: the hydrogen levels in a bit-chain encoding, on the pinned core. The evidence of claims C-0047 to C-0049.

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
RUN = os.path.join(ROOT, "analysis", "q0018", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0018.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0018_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0008(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0018-")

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
            saved = json.load(f)
        self.assertEqual(result, saved)

    def test_the_limits_are_where_the_demand_puts_them(self):
        _, result = self.run_with("limits")
        obs = result["observed"]
        for key in ("GB:5", "GB:6", "SB:5", "SB:6", "TB:all"):
            self.assertEqual((obs[key]["status"], obs[key]["error"], obs[key]["entities"]), ("FAILED", "OOM", 32))
        for key in ("GB:4", "SB:4", "TB:levels", "TB:one"):
            self.assertEqual(obs[key]["status"], "HALTED")

    def test_a_sum_that_drops_its_carry_is_seen(self):
        code, result = self.run_with("nocarry", DROP_CARRY=True)
        self.assertNotEqual(code, 0)
        bad = [c["check"] for c in result["checks"] if not c["ok"]]
        self.assertIn("line LB:1,3,4 checks", bad)

    def test_an_equality_that_always_says_yes_is_seen(self):
        code, result = self.run_with("allyes", ALWAYS_YES=True)
        self.assertNotEqual(code, 0)
        bad = [c["check"] for c in result["checks"] if not c["ok"]]
        self.assertIn("a wrong line is refused", bad)


if __name__ == "__main__":
    unittest.main()
