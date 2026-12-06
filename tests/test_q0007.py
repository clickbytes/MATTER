"""Q-0007: a step and an observation, kept apart on the pinned core. The evidence of claims C-0016 to C-0018.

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
RUN = os.path.join(ROOT, "analysis", "q0007", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0007.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0007_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0007(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0007-")
        cls.module = load_run(os.path.join(cls.tmp, "q0007.json"))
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

    def test_observations_commute_with_one_another(self):
        self.check_group("observations swapped with one another")

    def test_a_step_does_not_commute_with_an_observation_of_the_position(self):
        self.check_group("observation A swapped", "observation B swapped", "observation D swapped")

    def test_a_step_and_an_observation_are_kept_apart(self):
        self.check_group("B alone", "S then B", "B then S")

    def test_every_sequence_holds_the_predicted_state(self):
        self.check_group("sequences", "backend divergences", "entities are")

    def test_the_cut_encoding_fails_for_a_step_after_an_observation(self):
        self.check_group("first encoding")

    def test_the_whole_case_is_as_predicted(self):
        self.assertEqual(self.code, 0)
        self.assertTrue(self.result["all_as_predicted"])

    def test_the_saved_result_is_what_the_script_writes(self):
        with open(SAVED, encoding="utf-8") as f:
            self.assertEqual(json.load(f), self.result)

    def test_an_observation_that_always_reads_the_position_after_a_step_is_reported(self):
        """The check has been seen to fail: an observation that ignores the clock reads the wrong layer."""
        module = load_run(os.path.join(self.tmp, "broken-layer.json"))
        original = module.observe
        module.observe = lambda p, op, clock, mode: original(p, op, 1, mode)
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = {c["check"]: c for c in json.load(f)["checks"]}
        self.assertFalse(broken["sequences that differ from the manifest in any field"]["ok"])

    def test_a_step_that_does_not_set_the_clock_is_reported(self):
        """A step without its record on the root cannot be told from no step."""
        module = load_run(os.path.join(self.tmp, "broken-clock.json"))
        original = module.step

        def forgetful(p):
            original(p)
            p.ins.pop()                     # the last instruction of the step is the clock
        module.step = forgetful
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = {c["check"]: c for c in json.load(f)["checks"]}
        self.assertFalse(broken["S then B keeps the prior state and the new position"]["ok"])


if __name__ == "__main__":
    unittest.main()
