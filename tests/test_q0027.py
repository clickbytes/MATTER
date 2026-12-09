"""Q-0027: 'searched within a scope and not found', by three methods that exist and by the core. Evidence of claims C-0070 to C-0073.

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
RUN = os.path.join(ROOT, "analysis", "q0027", "run.py")
PREDICT = os.path.join(ROOT, "analysis", "q0027", "predict.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0027.json")
MANIFEST = os.path.join(ROOT, "analysis", "q0027", "manifest.json")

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
        predict = load(PREDICT, "predict_q0027")
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            predict.HERE = tmp
            predict.main()
            with open(os.path.join(tmp, "manifest.json"), encoding="utf-8") as f:
                self.assertEqual(f.read(), on_disk)

    def test_the_baselines_are_what_the_saved_result_holds(self):
        res = load(RUN, "run_q0027_b").run(with_core=False)
        s = saved()
        for m in ("SQL-record", "PY-dict", "SQL-searches"):
            self.assertEqual(res["outputs"][m], s["outputs"][m])
            self.assertEqual(res["host_work"][m], s["host_work"][m])
        self.assertEqual(res["vocabularies"], s["vocabularies"])

    def test_the_record_and_the_dict_collapse_three_pairs_and_the_schema_with_searches_none(self):
        res = load(RUN, "run_q0027_c").run(with_core=False)
        self.assertEqual({m: res["collapsed_pairs"][m] for m in ("SQL-record", "PY-dict", "SQL-searches")},
                         {"SQL-record": 3, "PY-dict": 3, "SQL-searches": 0})
        self.assertEqual(res["collapsed_which"]["SQL-record"],
                         ["inapplicable~not_searched", "inapplicable~searched_not_found", "not_searched~searched_not_found"])

    def test_a_schema_that_never_reads_the_sensitivity_collapses_the_searched_with_the_measured_negative(self):
        run = load(RUN, "run_q0027_ctl")
        run.CASE_SQL = run.CASE_SQL.replace("WHEN s.sensitivity IS NULL THEN 'searched_not_found'", "WHEN 1 THEN 'searched_not_found'")
        res = run.run(with_core=False)
        self.assertEqual(res["collapsed_which"]["SQL-searches"], ["measured_negative~searched_not_found"])

    def test_the_saved_result_is_as_predicted(self):
        self.assertTrue(saved()["all_as_predicted"])


@unittest.skipUnless(CAN_RUN, WHY)
class Core(unittest.TestCase):
    def test_the_core_keeps_the_six_apart_with_the_same_program_in_both_domains(self):
        res = load(RUN, "run_q0027_core").run(with_core=True)
        s = saved()
        self.assertEqual(res["collapsed_pairs"]["CORE"], 0)
        self.assertEqual(res["core"], s["core"])
        self.assertEqual(res["host_work"]["CORE"], s["host_work"]["CORE"])
        self.assertTrue(res["core"]["same_program_text_in_both_domains"])
        self.assertEqual(res["core"]["opcodes_beyond_the_six"], 0)

    def test_the_register_of_41_queries_does_not_fit_as_entities_and_30_do(self):
        core = load(RUN, "run_q0027_lim").run(with_core=True)["core"]
        self.assertEqual(core["limits"], {"chain_30": "HALTED", "chain_31": "FAILED/OOM", "chain_41": "FAILED/OOM"})

    def test_a_reader_that_never_looks_at_the_sensitivity_collapses_two_situations(self):
        run = load(RUN, "run_q0027_ctl_core")
        run.READER_IGNORES_SENSITIVITY = True
        res = run.run(with_core=True)
        self.assertEqual(res["outputs"]["CORE"]["measured_negative"], res["outputs"]["CORE"]["searched_not_found"])
        self.assertEqual(res["collapsed_pairs"]["CORE"], 1)


if __name__ == "__main__":
    unittest.main()
