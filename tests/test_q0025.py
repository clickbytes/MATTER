"""Q-0025: the exact check of the hydrogen identities against the Kramers relation of an open source. Evidence of C-0065. Runs everywhere: no core."""

import importlib.util
import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "analysis", "q0025", "check.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0025.json")


def load():
    spec = importlib.util.spec_from_file_location("check_q0025", CHECK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Kramers(unittest.TestCase):
    def test_the_saved_result_is_what_the_script_produces(self):
        with open(SAVED, encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual(load().run(), saved)

    def test_no_identity_fails_in_any_of_the_78_states(self):
        res = load().run()
        self.assertEqual(res["states"], 78)
        self.assertEqual(res["failures"], {"r1": 0, "r2": 0, "K1": 0, "K2a": 0, "K2b": 0})

    def test_a_wrong_expectation_value_is_refused_in_every_state(self):
        check = load()
        check.PERTURB = 1
        res = check.run()
        self.assertEqual(res["failures"]["K1"], 78)
        self.assertEqual(res["failures"]["K2b"], 78)
        self.assertEqual(res["failures"]["K2a"], 0)

    def test_the_two_first_values_are_the_ones_of_the_source_for_1s_and_2p(self):
        res = load().run()
        rows = {(r[0], r[1]): (r[2], r[3]) for r in res["rows"]}
        self.assertEqual(rows[(1, 0)], ("3/2", "3"))       # <r> = 3/2, <r^2> = 3 for 1s
        self.assertEqual(rows[(2, 1)], ("5", "30"))        # <r> = 5, <r^2> = 30 for 2p

    def test_the_host_work_is_counted_and_no_core_ran(self):
        res = load().run()
        self.assertEqual(res["core_runs"], 0)
        self.assertEqual(res["host_work"]["search"], 78)
        self.assertEqual(res["host_work"]["total"], 858)


if __name__ == "__main__":
    unittest.main()
