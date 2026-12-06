"""Q-0002 / CTX-B: ordered tuples on the pinned core. The evidence of claims C-0003 to C-0006.

The case needs Linux x86-64, gcc and the submodule vendor/NOVA at its pinned revision, because the core's second
executor is written in x86-64 assembly. Where one of them is missing the tests are skipped, not passed.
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
RUN = os.path.join(ROOT, "analysis", "q0002", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0002.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0002_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0002(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0002-")
        cls.out = os.path.join(cls.tmp, "q0002.json")
        cls.module = load_run(cls.out)
        cls.code = cls.module.main()
        with open(cls.out, encoding="utf-8") as f:
            cls.result = json.load(f)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def check_group(self, prefix):
        group = [c for c in self.result["checks"] if c["check"].startswith(prefix)]
        self.assertTrue(group, "no check starts with %r" % prefix)
        bad = [c for c in group if not c["ok"]]
        self.assertEqual(bad, [], "checks that differ from the frozen manifest: %s" % bad)

    def test_every_tuple_round_trips_and_is_distinct(self):
        self.check_group("independent:")

    def test_holding_every_tuple_at_once_fails_on_the_entity_limit(self):
        self.check_group("residency:")

    def test_arity_five_is_refused_by_the_loader(self):
        self.check_group("over-arity:")

    def test_the_direct_encoding_collapses_null_into_a_shorter_tuple(self):
        self.check_group("null probe:")

    def test_the_whole_case_is_as_predicted(self):
        self.assertEqual(self.code, 0)
        self.assertTrue(self.result["all_as_predicted"])

    def test_the_saved_result_is_what_the_script_writes(self):
        with open(SAVED, encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual(saved, self.result)

    def test_a_broken_encoder_is_reported(self):
        """The check has been seen to fail: arguments written in reverse order are caught."""
        module = load_run(os.path.join(self.tmp, "broken.json"))
        original = module.tuple_instructions
        module.tuple_instructions = lambda tup, allocate_identities=True: original(list(reversed(tup)))
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = json.load(f)
        self.assertFalse(broken["all_as_predicted"])
        # 31 tuples, of which the 13 palindromes survive the reversal: 18 fail.
        self.assertIsNotNone(broken["smallest_counterexample"])
        failed = [c for c in broken["checks"] if c["check"] == "independent: round-trip failures"][0]
        self.assertEqual(failed["observed"], 18)


if __name__ == "__main__":
    unittest.main()
