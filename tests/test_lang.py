"""The language tournament (playground/lang): the lock, the score, and a live run of one expert program per candidate. Needs a C compiler for the live part."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = os.path.join(ROOT, "playground", "lang")
HAVE_CC = any(shutil.which(c) for c in ("gcc", "clang", "cc")) and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.c"))


def load(name):
    spec = importlib.util.spec_from_file_location("lang_" + name, os.path.join(LANG, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, LANG)
    spec.loader.exec_module(m)
    return m


class Locked(unittest.TestCase):
    def test_the_rule_the_tasks_and_the_prediction_are_unchanged_since_the_lock(self):
        status = load("lock").status()
        self.assertEqual(len(status), 1, status)
        self.assertTrue(status[0].startswith("unchanged since"), status)

    def test_the_expected_answers_are_what_the_task_script_computes(self):
        tasks = load("tasks")
        for t in tasks.TASKS:
            with open(os.path.join(LANG, "tasks", t["id"] + ".json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["expected"], t["expected"], t["id"])
        self.assertEqual(len(tasks.TASKS), 16)

    def test_the_saved_results_give_the_reported_numbers(self):
        with open(os.path.join(LANG, "results.json"), encoding="utf-8") as f:
            res = json.load(f)
        passes = lambda k, kind: sum(v["outcome"] == "pass" for v in res[k][kind].values())
        self.assertEqual({k: passes(k, "expert") for k in res}, {k: 16 for k in ("k0", "k1", "k2", "k3", "k4")})
        self.assertEqual({k: passes(k, "programs") for k in sorted(res)}, {"k0": 16, "k1": 15, "k2": 15, "k3": 16, "k4": 13})
        tokens = {k: sum(v["tokens"] for v in res[k]["expert"].values()) for k in res}
        self.assertEqual(min(tokens, key=tokens.get), "k3")
        executed = {k: sum(v["executed"] for v in res[k]["expert"].values()) for k in res}
        self.assertEqual(min(executed, key=executed.get), "k0")
        self.assertEqual([k for k in res if res[k]["scale"]["list"]["largest_n"] > 8], ["k4"])
        runs = [v for k in res for kind in ("programs", "expert") for v in res[k][kind].values()]
        self.assertEqual(sum(v.get("opcodes_beyond_the_six", 0) for v in runs), 0)


@unittest.skipUnless(HAVE_CC, "needs a C compiler and the submodule vendor/NOVA")
class Live(unittest.TestCase):
    def test_one_expert_program_of_each_candidate_runs_to_the_expected_flags_and_a_changed_answer_is_caught(self):
        harness = load("harness")
        import chunks
        import runner
        tasks = harness.tasks()
        with chunks.Chunks() as core:
            for k in ("k0", "k1", "k2", "k3", "k4"):
                with open(os.path.join(LANG, "candidates", k, "meta.json")) as f:
                    meta = json.load(f)
                comp = runner.load_compiler(k)
                for tid in ("T45", "X3"):
                    with open(os.path.join(LANG, "candidates", k, "expert", tid + meta["ext"]), encoding="utf-8") as f:
                        src = f.read()
                    self.assertEqual(harness.one(comp, src, tasks[tid]["expected"], core, meta["comment"])["outcome"], "pass", (k, tid))
                    flipped = dict(tasks[tid]["expected"])
                    first = sorted(flipped)[0]
                    flipped[first] = not flipped[first]
                    self.assertEqual(harness.one(comp, src, flipped, core, meta["comment"])["outcome"], "wrong", (k, tid))

    def test_the_candidates_own_tests_pass(self):
        for k in ("k1", "k2", "k3", "k4"):
            done = subprocess.run([sys.executable, "-m", "unittest", "test_compiler"], cwd=os.path.join(LANG, "candidates", k), capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, (k, done.stderr[-400:]))


if __name__ == "__main__":
    unittest.main()
