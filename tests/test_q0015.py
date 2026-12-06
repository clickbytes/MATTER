"""Q-0015: a reduction of a finite automaton that states its loss, on the pinned core. The evidence of claims C-0037 to C-0039.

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
RUN = os.path.join(ROOT, "analysis", "q0015", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0015.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0015_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0015(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0015-")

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

    def test_every_candidate_is_as_predicted(self):
        code, result = self.run_with("clean")
        self.assertEqual(code, 0)
        self.assertEqual([c for c in result["checks"] if not c["ok"]], [])
        with open(SAVED, encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual(result, saved)

    def test_a_scan_without_the_acceptance_comparison_is_seen(self):
        code, result = self.run_with("noacc", SKIP_ACCEPTANCE=True)
        self.assertNotEqual(code, 0)
        bad = [c["check"] for c in result["checks"] if not c["ok"]]
        self.assertIn("candidate accepting with the sink: outcome", bad)

    def test_a_scan_that_never_follows_the_letter_a_is_seen(self):
        code, result = self.run_with("noa", SKIP_LETTER_A=True)
        self.assertNotEqual(code, 0)
        bad = [c["check"] for c in result["checks"] if not c["ok"]]
        self.assertIn("candidate start with its successors: outcome", bad)


if __name__ == "__main__":
    unittest.main()
