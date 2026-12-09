"""Q-0029: evidence counted twice through a shared lineage (NICEIL). The baselines run everywhere (the standard library only); the core where it can."""

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(ROOT, "analysis", "q0029", "run.py")
PREDICT = os.path.join(ROOT, "analysis", "q0029", "predict.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0029.json")
MANIFEST = os.path.join(ROOT, "analysis", "q0029", "manifest.json")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def saved():
    with open(SAVED, encoding="utf-8") as f:
        return json.load(f)


class SharedLineage(unittest.TestCase):
    def test_the_manifest_is_what_the_prediction_script_writes(self):
        with open(MANIFEST, encoding="utf-8") as f:
            on_disk = f.read()
        predict = load(PREDICT, "predict_q0029")
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            predict.HERE = tmp
            predict.main()
            with open(os.path.join(tmp, "manifest.json"), encoding="utf-8") as f:
                self.assertEqual(f.read(), on_disk)

    def test_both_baselines_answer_all_84_items(self):
        res = load(RUN, "run_q0029_b").run(with_core=False)
        for m in ("SQL-recursive", "datalog"):
            self.assertEqual(res["right"][m], {"Q1": 66, "Q3": 12, "Q4": 6}, m)
            self.assertEqual(res["right"][m], saved()["right"][m])

    def test_the_ensemble_of_two_mass_models_shares_the_input_of_ame2003(self):
        with open(MANIFEST, encoding="utf-8") as f:
            man = json.load(f)
        self.assertEqual(man["items"]["Q1"]["FRDM2012|HFB24"], ["M03"])
        self.assertEqual(man["items"]["Q1"]["E00|FRDM2012"], [])
        self.assertEqual(man["counted_twice_pairs"], 56)

    def test_an_sql_query_without_recursion_misses_the_double_counts(self):
        run = load(RUN, "run_q0029_ctl")
        run.RECURSE = False
        res = run.run(with_core=False)
        self.assertEqual(res["right"]["SQL-recursive"], {"Q1": 10, "Q3": 2, "Q4": 1})
        self.assertIn("FRDM2012|HFB24", res["wrong"]["SQL-recursive"]["Q1"])

    def test_the_saved_result_differs_from_the_prediction_only_in_the_host_work(self):
        s = saved()
        self.assertFalse(s["all_as_predicted"])
        failed = [c["check"] for c in s["comparison_with_the_prediction"] if not c["ok"]]
        self.assertEqual(failed, ["core host work at least ten times each baseline"])
        self.assertEqual(s["right"]["core-dfs"], {"Q1": 66, "Q3": 12, "Q4": 6})
        self.assertEqual(s["right"]["core-depth3"], {"Q1": 26, "Q3": 7, "Q4": 4})

    def test_the_core_reproduces_the_saved_result_where_it_can_run(self):
        run = load(RUN, "run_q0029_core")
        if not run.can_run_core():
            self.skipTest("the core needs Linux x86-64 and gcc")
        self.assertEqual(run.run(with_core=True), {k: v for k, v in saved().items() if k not in ("comparison_with_the_prediction", "all_as_predicted")})


if __name__ == "__main__":
    unittest.main()
