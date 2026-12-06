"""Q-0004: exact naturals, integers and positive rationals on the pinned core. The evidence of claims C-0013 to C-0015.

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
RUN = os.path.join(ROOT, "analysis", "q0004", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0004.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0004_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0004(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0004-")
        cls.module = load_run(os.path.join(cls.tmp, "q0004.json"))
        cls.code = cls.module.main()
        with open(cls.module.OUT, encoding="utf-8") as f:
            cls.result = json.load(f)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def check_group(self, *prefixes):
        group = [c for c in self.result["checks"] if c["check"].startswith(prefixes)]
        self.assertTrue(group, "no check starts with %r" % (prefixes,))
        bad = [c for c in group if not c["ok"]]
        self.assertEqual(bad, [], "checks that differ from the frozen manifest: %s" % bad)

    def test_naturals_are_added_multiplied_and_compared_exactly_by_the_core(self):
        self.check_group("N-")

    def test_integers_as_differences_are_exact_by_the_core(self):
        self.check_group("Z-")

    def test_positive_rationals_are_exact_by_the_core(self):
        self.check_group("Q-")

    def test_no_run_gives_a_wrong_value_and_every_failure_is_out_of_memory(self):
        for op, t in self.result["totals"].items():
            self.assertEqual((t["wrong_value"], t["other_failure"], t["backend_divergences"]), (0, 0, 0), op)

    def test_the_limits_of_the_range(self):
        self.check_group("probe ")
        t = self.result["totals"]
        self.assertEqual((t["N-mul"]["halted"], t["N-mul"]["oom"]), (77, 92))
        self.assertEqual((t["Q-add"]["halted"], t["Q-add"]["oom"]), (172, 84))

    def test_the_whole_case_is_as_predicted(self):
        self.assertEqual(self.code, 0)
        self.assertTrue(self.result["all_as_predicted"])
        self.assertEqual(self.result["runs_in_all"], 2212)

    def test_the_saved_result_is_what_the_script_writes(self):
        with open(SAVED, encoding="utf-8") as f:
            self.assertEqual(json.load(f), self.result)

    def test_a_multiplier_that_loses_an_entity_is_reported(self):
        """The check has been seen to fail: a product that drops its head gives a value one short."""
        module = load_run(os.path.join(self.tmp, "broken-mul.json"))
        original = module.emit_mul

        def short(p, dst, x, y, ca, cb, t):
            original(p, dst, x, y, ca, cb, t)
            p.emit(module.GET, dst, dst, 0)
        module.emit_mul = short
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = json.load(f)
        self.assertGreater(broken["totals"]["N-mul"]["wrong_value"], 0)

    def test_a_comparison_the_wrong_way_round_is_reported(self):
        """An order that reports y <= x instead of x <= y no longer equals the reference."""
        module = load_run(os.path.join(self.tmp, "broken-le.json"))
        original = module.emit_le
        module.emit_le = lambda p, dst, x, y, cx, cy, tok: original(p, dst, y, x, cx, cy, tok)
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = json.load(f)
        self.assertGreater(broken["totals"]["N-le"]["wrong_value"], 0)


if __name__ == "__main__":
    unittest.main()
