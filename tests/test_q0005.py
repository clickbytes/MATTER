"""Q-0005: the four states of knowledge on the 18 worlds of CTX-C. The evidence of claims C-0010 to C-0012.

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
RUN = os.path.join(ROOT, "analysis", "q0005", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0005.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0005_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0005(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0005-")
        cls.module = load_run(os.path.join(cls.tmp, "q0005.json"))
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

    def test_the_worlds_remaining_after_each_observation_are_as_enumerated(self):
        self.check_group("prefix ", "subsets:")

    def test_the_answer_does_not_depend_on_the_order_of_the_observations(self):
        self.check_group("orders:")

    def test_unknown_is_not_read_as_zero(self):
        self.check_group("unknown is not zero")

    def test_inapplicable_and_absent_are_not_moved_by_any_observation(self):
        self.check_group("inapplicable and absent")

    def test_the_cost_of_the_whole_run_is_as_predicted(self):
        self.check_group("full run:", "instructions executed", "length of the program")

    def test_the_whole_case_is_as_predicted(self):
        self.assertEqual(self.code, 0)
        self.assertTrue(self.result["all_as_predicted"])

    def test_the_saved_result_is_what_the_script_writes(self):
        with open(SAVED, encoding="utf-8") as f:
            self.assertEqual(json.load(f), self.result)

    def test_reading_a_world_with_nothing_left_as_zero_is_reported(self):
        """The check has been seen to fail: if a field with no world remaining were read as exact zero, the empty state
        would no longer be a contradiction."""
        module = load_run(os.path.join(self.tmp, "broken-zero.json"))
        original = module.describe
        module.describe = lambda values: original(values) if values else "EXACT:0"
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = {c["check"]: c for c in json.load(f)["checks"]}
        self.assertFalse(broken["prefix 4: q"]["ok"])
        self.assertFalse(broken["orders: classification mismatches against the enumeration"]["ok"])

    def test_an_observation_that_cuts_too_little_is_reported(self):
        """An encoding of 'speed is 2' that forgets the speed-1 nodes leaves worlds that the enumeration removes."""
        module = load_run(os.path.join(self.tmp, "broken-cut.json"))
        original = module.observe

        def forgetful(name, start):
            ins = original(name, start)
            return [i for i in ins if not (name == "v=2" and i[2] == 1)]
        module.observe = forgetful
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = {c["check"]: c for c in json.load(f)["checks"]}
        self.assertFalse(broken["prefix 1: worlds"]["ok"])


if __name__ == "__main__":
    unittest.main()
