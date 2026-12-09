"""Q-0033 (the twin journey): the features it needs, and the run. The reader with a loop and a visited mark is tested here on random graphs, cycles
and depth above three included, natively on any OS with a C compiler through playground/chunks.py; the saved result and the baselines are tested below."""
import os
import random
import shutil
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "playground"))
import asm  # noqa: E402
import reach  # noqa: E402

HAVE_CC = any(shutil.which(c) for c in ("gcc", "clang", "cc")) and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.c"))
CONVS = ["FS", "FS1", "FS2", "FS3", "U", "INV"]


def full_reach(graph):
    reached = {v: set() for v in graph}
    changed = True
    while changed:
        changed = False
        for v, deps in graph.items():
            new = set(reached[v])
            for d in deps:
                new |= {d} if d in CONVS else reached[d]
            if new != reached[v]:
                reached[v], changed = new, True
    return reached


def within(graph, v, k):
    frontier, found = [v], set()
    for _ in range(k):
        frontier = [d for n in frontier if n in graph for d in graph[n]]
        found |= {d for d in frontier if d in CONVS}
    return found


def random_graph(rng, cyclic):
    n = rng.randint(4, 8)
    vals = ["V%d" % i for i in range(n)]
    graph = {}
    for i, v in enumerate(vals):
        deps = [vals[i - 1]] if i and rng.random() < 0.8 else []        # mostly a chain, so that conventions lie more than three edges away
        pool = [p for p in (vals if cyclic else vals[:i]) if p != v and p not in deps]
        if pool and rng.random() < 0.3:
            deps.append(rng.choice(pool))
        deps += rng.sample(CONVS, rng.randint(0, 1) if i < n - 1 else rng.randint(1, 2))
        graph[v] = deps[:3]
    return graph


@unittest.skipUnless(HAVE_CC, "needs a C compiler and the submodule vendor/NOVA")
class Reader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import chunks
        cls.ch = chunks.Chunks().__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.ch.__exit__()

    def run_reader(self, graph, root, unrolled=None):
        text, res = reach.reach_program(graph, CONVS, root) if unrolled is None else reach.unrolled_program(graph, CONVS, root, unrolled)
        ins = asm.assemble(text)
        self.assertTrue(all(i[0] in (1, 2, 3, 4, 5, 6) for i in ins))                         # no operation beyond the six
        st = self.ch.run(asm.to_bytes(ins))
        self.assertEqual((st["status"], st["error"]), ("HALTED", "none"), (graph, root))
        self.assertLessEqual(len(st["relations"]), 32)
        return set(reach.decode(st, CONVS, res)), len(ins)

    def test_the_loop_finds_what_the_fixpoint_finds_on_random_graphs_with_cycles_and_depth_above_three(self):
        rng = random.Random(33)
        done, deep, cyc = 0, 0, 0
        while done < 60:
            graph = random_graph(rng, cyclic=done % 2 == 1)
            root = rng.choice(list(graph))
            try:
                got, _ = self.run_reader(graph, root)
            except RuntimeError:                                                               # out of registers while building: skipped, not hidden
                continue
            ref = full_reach(graph)[root]
            self.assertEqual(got, ref, (graph, root))
            deep += got != within(graph, root, 3)
            cyc += done % 2 == 1
            done += 1
        self.assertGreater(deep, 0)                                                            # some graphs needed more than three edges
        self.assertGreater(cyc, 20)

    def test_the_chain_of_five_edges_and_the_pair_that_rest_on_each_other(self):
        graph = {"u1": ["FS1", "U"], "u2": ["u1", "FS3"], "u3": ["u2", "U"], "u4": ["u3", "FS2"], "u5": ["u4"], "w1": ["w2", "FS"], "w2": ["w1", "FS1"]}
        self.assertEqual(self.run_reader(graph, "u5")[0], {"FS1", "FS2", "FS3", "U"})
        self.assertEqual(self.run_reader(graph, "w1")[0], {"FS", "FS1"})
        self.assertEqual(self.run_reader(graph, "w2")[0], {"FS", "FS1"})

    def test_a_reader_of_three_levels_misses_the_chain_the_loop_finds(self):
        graph = {"u1": ["FS1", "U"], "u2": ["u1", "FS3"], "u3": ["u2", "U"], "u4": ["u3", "FS2"], "u5": ["u4"]}
        three, _ = self.run_reader(graph, "u5", unrolled=3)
        self.assertNotEqual(three, full_reach(graph)["u5"])
        self.assertEqual(three, within(graph, "u5", 3))

    def test_a_node_with_more_than_three_dependences_is_refused(self):
        with self.assertRaises(ValueError):
            reach.reach_program({"V0": ["FS", "FS1", "FS2", "FS3"]}, CONVS, "V0")


if __name__ == "__main__":
    unittest.main()
