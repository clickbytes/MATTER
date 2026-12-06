"""Q-0022: a product on bit chains and the Kramers relations of hydrogen, on the pinned core. The evidence of claims C-0058 to C-0060.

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
RUN = os.path.join(ROOT, "analysis", "q0022", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0022.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0022_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0008(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0022-")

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
        self.assertEqual(code, 1)        # the prediction was wrong for K2b of the state 1s: the result file says so
        with open(SAVED, encoding="utf-8") as f:
            self.assertEqual(json.load(f), result)

    def test_the_products_are_right_and_cost_what_the_ledger_says(self):
        _, result = self.run_with("products")
        for key, want in (("M:1,1", (4, 1)), ("M:3,5", (11, 15)), ("M:7,9", (16, 63)), ("M:12,13", (20, 156)), ("M:45,45", (29, 2025))):
            got = result["observed"][key]
            self.assertEqual((got["status"], got["entities"], got["value"]), ("HALTED", want[0], want[1]), key)

    def test_k1_and_k2a_hold_for_the_six_states_and_k2b_only_for_the_first(self):
        _, result = self.run_with("relations")
        obs = result["observed"]
        for st in ("1,0", "2,0", "2,1", "3,0", "3,1", "3,2"):
            for k in ("K1", "K2a"):
                self.assertEqual((obs["%s:%s" % (k, st)]["status"], obs["%s:%s" % (k, st)]["value"]), ("HALTED", True), (k, st))
            if st != "1,0":
                self.assertEqual(obs["K2b:" + st]["status"], "FAILED")
        self.assertEqual((obs["K2b:1,0"]["status"], obs["K2b:1,0"]["entities"], obs["K2b:1,0"]["value"]), ("HALTED", 30, True))

    def test_a_product_that_never_shifts_is_seen(self):
        _, result = self.run_with("noshift", NO_SHIFT=True)
        self.assertNotEqual(result["observed"]["M:3,5"]["value"], 15)

    def test_a_wrong_expectation_is_refused(self):
        _, result = self.run_with("perturb", PERTURB=1)
        self.assertFalse(result["observed"]["K1:1,0"]["value"])


if __name__ == "__main__":
    unittest.main()
