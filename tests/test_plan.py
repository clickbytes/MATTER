"""The plan is computed from the records: it is what `tools/plan.py` writes, and it shows every open question and
every blocking edge."""

import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import plan as P  # noqa: E402
import records as R  # noqa: E402


class Plan(unittest.TestCase):
    def setUp(self):
        self.text = P.build()
        self.recs = R.load_all()

    def test_the_saved_plan_is_what_the_records_produce(self):
        self.assertEqual(R.read_text(R.path(P.OUT)), self.text, "run `python tools/plan.py`")

    def test_every_open_question_is_a_node(self):
        for i, r in self.recs.items():
            if r["kind"] == "question" and r["fields"].get("status") in P.OPEN:
                self.assertIn(i.replace("-", "") + "[", self.text, "%s is not in the graph" % i)

    def test_every_blocking_edge_between_open_questions_is_drawn(self):
        open_ids = {i for i, r in self.recs.items() if r["kind"] == "question" and r["fields"].get("status") in P.OPEN}
        for i in open_ids:
            for b in R.aslist(self.recs[i], "blocks"):
                if b in open_ids:
                    self.assertIn("%s --> %s" % (i.replace("-", ""), b.replace("-", "")), self.text)

    def test_the_recommended_question_is_ready_and_open(self):
        m = re.search(r"\*\*Recommended next:\*\* (Q-\d{4})", self.text)
        self.assertIsNotNone(m)
        rec = self.recs[m.group(1)]
        self.assertIn(rec["fields"].get("status"), P.OPEN)
        for b in R.aslist(rec, "blocked_by"):
            self.assertNotIn(self.recs[b]["fields"].get("status"), P.OPEN, "%s is still blocked by %s" % (m.group(1), b))


if __name__ == "__main__":
    unittest.main()
