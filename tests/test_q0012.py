"""Q-0012: two encodings of tuples with an explicit null on the pinned core. The evidence of claims C-0007 to C-0009.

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
RUN = os.path.join(ROOT, "analysis", "q0012", "run.py")
SAVED = os.path.join(ROOT, "analysis", "results", "q0012.json")

CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64")
           and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))
WHY = "needs Linux x86-64, gcc and the submodule vendor/NOVA (git submodule update --init)"


def load_run(out):
    spec = importlib.util.spec_from_file_location("q0012_run", RUN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = out
    return module


@unittest.skipUnless(CAN_RUN, WHY)
class Q0012(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="q0012-")
        cls.module = load_run(os.path.join(cls.tmp, "q0012.json"))
        cls.code = cls.module.main()
        with open(cls.module.OUT, encoding="utf-8") as f:
            cls.result = json.load(f)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def check_group(self, prefix):
        group = [c for c in self.result["checks"] if c["check"].startswith(prefix)]
        self.assertTrue(group, "no check starts with %r" % prefix)
        bad = [c for c in group if not c["ok"]]
        self.assertEqual(bad, [], "checks that differ from the frozen manifest: %s" % bad)

    def test_the_marker_keeps_null_apart_in_all_121_tuples(self):
        self.check_group("marker:")

    def test_the_marker_costs_one_tuple_of_room(self):
        self.check_group("marker residency:")

    def test_the_tree_holds_all_31_tuples_in_31_entities_and_finds_each(self):
        self.check_group("trie_31:")

    def test_the_tree_keeps_null_apart_where_it_fits(self):
        self.check_group("trie_13_with_null:")

    def test_the_tree_of_all_121_does_not_fit(self):
        self.check_group("trie 121:")

    def test_the_count_encoding_cannot_write_arity_four(self):
        self.check_group("count encoding:")

    def test_the_whole_case_is_as_predicted(self):
        self.assertEqual(self.code, 0)
        self.assertTrue(self.result["all_as_predicted"])

    def test_the_saved_result_is_what_the_script_writes(self):
        with open(SAVED, encoding="utf-8") as f:
            self.assertEqual(json.load(f), self.result)

    def test_a_marker_that_drops_null_is_reported(self):
        """The check has been seen to fail: a marker encoder that writes no marker collapses null again."""
        module = load_run(os.path.join(self.tmp, "broken-marker.json"))
        original = module.marker_instructions
        module.marker_instructions = lambda tup: original([x for x in tup if x != "N"])
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = {c["check"]: c for c in json.load(f)["checks"]}
        self.assertFalse(broken["marker: distinct encodings"]["ok"])
        self.assertFalse(broken["marker: round-trip failures"]["ok"])

    def test_a_tree_with_swapped_labels_is_reported(self):
        """A tree encoder that swaps the labels of A and B no longer equals the reference table."""
        module = load_run(os.path.join(self.tmp, "broken-tree.json"))
        original = module.tree_build

        def swapped(order):
            return [(i[0], i[1], {0: 1, 1: 0}.get(i[2], i[2]), i[3]) if i[0] == module.SET else i
                    for i in original(order)]
        module.tree_build = swapped
        self.assertEqual(module.main(), 1)
        with open(module.OUT, encoding="utf-8") as f:
            broken = {c["check"]: c for c in json.load(f)["checks"]}
        self.assertFalse(broken["trie_31: final relation table equals the reference"]["ok"])


if __name__ == "__main__":
    unittest.main()
