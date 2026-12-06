"""Q-0006: quantities with a dimension, a unit and a frame, on the pinned core. The evidence of claims C-0025 to C-0027.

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
RUN = os.path.join(ROOT, "analysis", "q0006", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0006.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0006_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0006(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0006-")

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

    def test_every_case_is_as_predicted(self):
        code, result = self.run_with("clean")
        self.assertEqual(code, 0)
        self.assertEqual([c for c in result["checks"] if not c["ok"]], [])
        with open(SAVED, encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual(result, saved)

    def test_a_missing_dimension_check_is_seen(self):
        code, result = self.run_with("nodim", SKIP_DIMENSION_CHECK=True)
        self.assertNotEqual(code, 0)
        bad = next(c for c in result["checks"] if c["check"].startswith("cases that the manifest refuses"))
        self.assertTrue(bad["observed"])

    def test_a_defaulted_missing_frame_is_seen(self):
        code, result = self.run_with("noframe", DEFAULT_MISSING_FRAME=True)
        self.assertNotEqual(code, 0)
        bad = next(c for c in result["checks"] if c["check"].startswith("cases whose outcome differs"))
        self.assertTrue(any("missing" in k for k in bad["observed"]))


if __name__ == "__main__":
    unittest.main()
