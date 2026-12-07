"""Q-0024: the baselines. Evidence of claims C-0066 to C-0069. Runs everywhere: the standard library only, and no core."""

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(ROOT, "analysis", "q0024", "run.py")
PREDICT = os.path.join(ROOT, "analysis", "q0024", "predict.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0024.json")
MANIFEST = os.path.join(ROOT, "analysis", "q0024", "manifest.json")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Baselines(unittest.TestCase):
    def test_the_saved_result_is_what_the_script_produces_and_is_as_predicted(self):
        with open(SAVED, encoding="utf-8") as f:
            saved = json.load(f)
        res = load(RUN, "run_q0024").run()
        self.assertEqual(res, saved)
        self.assertTrue(res["all_as_predicted"])

    def test_the_manifest_is_what_the_prediction_script_writes(self):
        with open(MANIFEST, encoding="utf-8") as f:
            on_disk = f.read()
        predict = load(PREDICT, "predict_q0024")
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            predict.HERE = tmp
            predict.main()
            with open(os.path.join(tmp, "manifest.json"), encoding="utf-8") as f:
                self.assertEqual(f.read(), on_disk)

    def test_the_record_and_the_dict_collapse_three_pairs_and_the_worlds_none(self):
        a = load(RUN, "run_q0024_a").case_a()
        self.assertEqual(a["collapsed_pairs"], {"SQL-record": 3, "PY-dict": 3, "SQL-worlds": 0, "PY-worlds": 0})
        self.assertEqual(a["core_collapsed_pairs"], 0)

    def test_an_sql_record_that_reads_null_as_zero_collapses_the_unknown_and_the_exact_zero(self):
        run = load(RUN, "run_q0024_ctl_a")
        run.COALESCE_NULL = True
        res = run.run()
        self.assertIn("exact_zero~unknown", res["A"]["collapsed_which"]["SQL-record"])
        self.assertFalse(res["all_as_predicted"])

    def test_the_units_layer_matches_14_of_21_and_misses_the_frames_and_the_kind(self):
        b = load(RUN, "run_q0024_b").case_b()
        self.assertEqual(b["matches"], 14)
        self.assertTrue(b["core_21_of_21"])
        self.assertEqual(b["by_code"]["MISSING_FRAME"], [3, 3])
        self.assertEqual(b["by_code"]["KIND"], [1, 1])

    def test_the_partition_check_gives_the_core_verdicts_and_the_shortest_word(self):
        c = load(RUN, "run_q0024_c").case_c()
        for name, row in c.items():
            self.assertEqual(row["lossless"], row["core_lossless"], name)
            self.assertEqual(row["pair"], row["core_pair"], name)
        self.assertEqual([c[n]["word"] for n in ("start with its successors", "accepting with the sink", "one successor to the sink")], ["a", "", "a"])
        self.assertTrue(all(c[n]["baseline_word_carries_the_core_reason"] for n in c if not c[n]["lossless"]))

    def test_a_check_that_never_compares_acceptance_misses_the_loss(self):
        run = load(RUN, "run_q0024_ctl_c")
        run.NO_ACCEPT = True
        res = run.run()
        self.assertTrue(res["C"]["accepting with the sink"]["lossless"])
        self.assertFalse(res["all_as_predicted"])


if __name__ == "__main__":
    unittest.main()
