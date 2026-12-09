"""Q-0028: a value depends on a convention and what is derived from it inherits the dependence. Evidence of claims C-0074 to C-0077.

The baselines run everywhere (standard library only). The core's side needs Linux x86-64, gcc and the submodule vendor/NOVA; those tests are
skipped, not passed, elsewhere.
"""

import contextlib
import importlib.util
import io
import json
import os
import platform
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(ROOT, "analysis", "q0028", "run.py")
PREDICT = os.path.join(ROOT, "analysis", "q0028", "predict.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0028.json")
MANIFEST = os.path.join(ROOT, "analysis", "q0028", "manifest.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64") and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def saved():
    with open(SAVED, encoding="utf-8") as f:
        return json.load(f)


class Baselines(unittest.TestCase):
    def test_the_manifest_is_what_the_prediction_script_writes(self):
        with open(MANIFEST, encoding="utf-8") as f:
            on_disk = f.read()
        predict = load(PREDICT, "predict_q0028")
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            predict.HERE = tmp
            predict.main()
            with open(os.path.join(tmp, "manifest.json"), encoding="utf-8") as f:
                self.assertEqual(f.read(), on_disk)

    def test_the_baselines_are_what_the_saved_result_holds(self):
        res = load(RUN, "run_q0028_b").run(with_core=False)
        s = saved()
        for m in ("SQL-column", "SQL-recursive", "TOML-script"):
            self.assertEqual(res["reached"][m], s["reached"][m])
            self.assertEqual(res["host_work"][m], s["host_work"][m])

    def test_the_column_answers_five_of_ten_and_the_recursive_query_and_the_script_ten(self):
        res = load(RUN, "run_q0028_c").run(with_core=False)
        self.assertEqual({m: res["values_answered_right"][m] for m in ("SQL-column", "SQL-recursive", "TOML-script")},
                         {"SQL-column": 5, "SQL-recursive": 10, "TOML-script": 10})
        self.assertEqual(res["deep_value_right"], {"SQL-column": False, "SQL-recursive": True, "TOML-script": True})

    def test_a_query_that_does_not_recurse_answers_like_the_column(self):
        run = load(RUN, "run_q0028_ctl")
        run.RECURSIVE = "SELECT DISTINCT e.depends_on FROM edges e JOIN kinds k ON k.id = e.depends_on WHERE e.value = ? AND k.kind = 'convention' ORDER BY e.depends_on"
        res = run.run(with_core=False)
        self.assertEqual(res["values_answered_right"]["SQL-recursive"], 5)

    def test_the_saved_result_is_as_predicted(self):
        self.assertTrue(saved()["all_as_predicted"])


@unittest.skipUnless(CAN_RUN, WHY)
class Core(unittest.TestCase):
    def test_the_core_answers_ten_of_ten_with_one_reader_text_and_misses_the_deep_value(self):
        res = load(RUN, "run_q0028_core").run(with_core=True)
        s = saved()
        self.assertEqual(res["values_answered_right"]["CORE"], 10)
        self.assertEqual(res["deep_value_right"]["CORE"], False)
        self.assertEqual(res["core"], s["core"])
        self.assertEqual(res["host_work"]["CORE"], s["host_work"]["CORE"])
        self.assertTrue(res["core"]["same_reader_text_for_every_value"])
        self.assertEqual(res["core"]["opcodes_beyond_the_six"], 0)

    def test_a_reader_that_never_reads_the_dependencies_of_a_dependency_answers_like_the_column(self):
        run = load(RUN, "run_q0028_ctl_core")
        run.SKIP_LEVEL_TWO = True
        res = run.run(with_core=True)
        self.assertEqual(res["values_answered_right"]["CORE"], 5)


if __name__ == "__main__":
    unittest.main()
