"""Q-0023: the audit of the claims against criterion 4. The evidence of claim C-0061 and C-0062. Runs everywhere: it reads records only."""

import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(ROOT, "analysis", "q0023", "audit.py")
SAVED = os.path.join(ROOT, "analysis", "q0023", "audit.tsv")


def load():
    spec = importlib.util.spec_from_file_location("audit_q0023", AUDIT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Audit(unittest.TestCase):
    def test_the_saved_table_is_what_the_script_writes(self):
        rows = load().audit()
        saved = open(SAVED, encoding="utf-8").read().splitlines()[1:]
        self.assertEqual(saved, ["\t".join(str(x) for x in r) for r in rows])

    def test_thirteen_claims_qualify_and_none_is_in_part_two(self):
        q = [r for r in load().audit() if r[10]]
        self.assertEqual(len(q), 13)
        self.assertEqual(sorted({r[3] for r in q}), [1, 3])
        self.assertEqual(sum(1 for r in q if r[3] == 1), 8)
        self.assertEqual(sum(1 for r in q if r[3] == 3), 5)

    def test_every_qualifying_claim_is_tested_and_can_end(self):
        for r in load().audit():
            if r[10]:
                self.assertIn(r[1], {"checked", "computed", "reproduced", "derived"}, r[0])
                self.assertEqual(r[8], 1, r[0])

    def test_none_of_them_is_marked_new(self):
        self.assertEqual([r[0] for r in load().audit() if r[10] and r[2] == "new"], [])

    def test_only_one_hydrogen_claim_qualifies(self):
        self.assertEqual([r[0] for r in load().audit() if r[10] and int(r[0][2:]) >= 44], ["C-0046"])

    def test_the_rule_is_not_too_weak(self):
        self.assertLessEqual(len([r for r in load().audit() if r[10]]), 25)

    def test_a_claim_that_is_not_tested_cannot_qualify(self):
        audit = load()
        original = audit.J[10]
        try:
            audit.J[10] = (1, 1, 1, 0, "sharpening", "forced")
            row = [r for r in audit.audit() if r[0] == "C-0010"][0]
            self.assertEqual(row[10], 1)
            audit.J[1] = (1, 1, 1, 0, "sharpening", "forced: an assumption")
            row = [r for r in audit.audit() if r[0] == "C-0001"][0]
            self.assertEqual(row[10], 0)
        finally:
            audit.J[10] = original


if __name__ == "__main__":
    unittest.main()
