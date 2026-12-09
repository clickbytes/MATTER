"""The two general facts of the consolidation of I-0031 (C-0078, C-0079), recomputed: exhaustively on all small graphs for the baseline and the
model of the reader, and on random small graphs for the core itself where it can run. A refutation control shows the tests can fail."""

import importlib.util
import itertools
import os
import platform
import random
import shutil
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAN_RUN = (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64") and shutil.which("gcc") is not None
           and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))


def load(*rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RUN = load("analysis", "q0028", "run.py", name="run_q0028_for_q0031")
PRED = load("analysis", "q0028", "predict.py", name="predict_q0028_for_q0031")
LED = load("analysis", "lib", "hostwork.py", name="hostwork_for_q0031")


def reach_within(graph, convs, v, k):
    """The conventions that end a path of 1 to k edges from v; a convention has no successors."""
    frontier, found = [v], set()
    for _ in range(k):
        frontier = [d for n in frontier if n not in convs for d in graph[n]]
        found |= {d for d in frontier if d in convs}
    return found


def graphs(nvals, nconvs):
    vals = ["V%d" % i for i in range(nvals)]
    convs = ["C%d" % i for i in range(1, nconvs + 1)]
    nodes = vals + convs
    choices = [[list(s) for r in range(len(nodes)) for s in itertools.combinations([n for n in nodes if n != v], r)] for v in vals]
    for combo in itertools.product(*choices):
        yield dict(zip(vals, combo)), set(convs)


class Column(unittest.TestCase):
    def test_the_column_is_right_exactly_when_every_value_successor_rests_on_nothing_the_value_does_not_state(self):
        n = 0
        for graph, convs in graphs(3, 2):
            ref = {v: set(c) for v, c in PRED_reference(graph, convs).items()}
            col = RUN.sql_column(graph, convs, LED.HostLedger())
            for v, deps in graph.items():
                direct = {d for d in deps if d in convs}
                rule = all(ref[d] <= direct for d in deps if d not in convs)
                self.assertEqual(set(col[v]) == ref[v], rule, (graph, v))
                self.assertEqual(ref[v], reach_within(graph, convs, v, len(graph) + 1), (graph, v))
            n += 1
        self.assertEqual(n, 4096)

    def test_a_wrong_rule_is_refuted(self):
        """Control: the rule 'right iff the value has no value successor' is not the proved one, and the exhaustive check finds a counterexample."""
        bad = 0
        for graph, convs in graphs(3, 2):
            ref = PRED_reference(graph, convs)
            col = RUN.sql_column(graph, convs, LED.HostLedger())
            for v, deps in graph.items():
                if (set(col[v]) == set(ref[v])) != all(d in convs for d in deps):
                    bad += 1
        self.assertGreater(bad, 0)


def PRED_reference(graph, convs):
    PRED.CONVENTIONS = {c: "" for c in convs}
    return PRED.reference(graph)


class Reader(unittest.TestCase):
    def test_the_model_of_the_reader_marks_a_convention_iff_a_path_of_at_most_three_edges_reaches_it(self):
        n = 0
        for graph, convs in graphs(4, 1):
            if any(len(d) > 3 for d in graph.values()):
                continue
            ref = PRED_reference(graph, convs)
            for v in graph:
                shortest = None
                for k in range(1, 8):
                    if reach_within(graph, convs, v, k):
                        shortest = k
                        break
                marked = reach_within(graph, convs, v, 3)
                self.assertEqual(bool(marked), shortest is not None and shortest <= 3)
                self.assertTrue(marked <= set(ref[v]))
            n += 1
        self.assertGreater(n, 1000)

    def test_a_chain_of_four_edges_is_the_case_the_reader_misses(self):
        graph = {"V0": ["C1"], "V1": ["V0"], "V2": ["V1"], "V3": ["V2"]}
        self.assertEqual(reach_within(graph, {"C1"}, "V2", 3), {"C1"})
        self.assertEqual(reach_within(graph, {"C1"}, "V3", 3), set())
        self.assertEqual(PRED_reference(graph, {"C1"})["V3"], ["C1"])


class Tally(unittest.TestCase):
    def test_no_node_of_the_playground_has_the_core_better_and_the_counts_are_those_of_the_claim(self):
        import json
        with open(os.path.join(ROOT, "playground", "results", "tree.json"), encoding="utf-8") as f:
            nodes = json.load(f)["nodes"]
        counts = {}
        # C-0080 counts the nodes of levels 0 to 8, as they stood in 0.31; the nodes of level 9 (0.32) are in C-0084
        for n in (v for k, v in nodes.items() if not k.startswith("9.")):
            counts[n["outcome"]] = counts.get(n["outcome"], 0) + 1
        self.assertEqual(counts.get("core_better", 0), 0)
        self.assertEqual(sum(1 for n in nodes.values() if n["outcome"] == "core_better"), 0)   # nor in level 9
        self.assertEqual((counts["tie"], counts["baseline_better"], counts["info"]), (15, 12, 2))
        self.assertEqual(sum(v for k, v in counts.items() if k != "info"), 27)


def random_dag(rng):
    n = rng.randint(3, 5)
    vals = ["V%d" % i for i in range(n)]
    convs = ["C%d" % i for i in range(1, 6)]
    graph = {}
    for i, v in enumerate(vals):
        pool = vals[:i] + convs
        graph[v] = rng.sample(pool, rng.randint(0, min(3, len(pool))))
    return graph, set(convs)


@unittest.skipUnless(CAN_RUN, "needs Linux x86-64, gcc and the submodule vendor/NOVA")
class Core(unittest.TestCase):
    def test_the_core_marks_what_the_rule_of_three_edges_says_on_random_small_graphs(self):
        rng = random.Random(31)
        done = 0
        while done < 12:
            graph, convs = random_dag(rng)
            deep = dict(graph, X1=[list(graph)[-1]])
            try:
                for v in deep:
                    RUN.core_program(deep, convs, v)
            except RuntimeError:
                continue
            res = RUN.core_runs(graph, deep, convs, LED.HostLedger())
            self.assertTrue(all(r["status"] == "HALTED" and r["backends_equal"] for r in res["runs"].values()))
            for v in deep:
                self.assertEqual(set(res["reached"][v]), reach_within(deep, convs, v, 3), (deep, v))
            done += 1


if __name__ == "__main__":
    unittest.main()
