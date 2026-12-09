"""playground/chunks.py: a state carried from one run to the next, and a state kept small by the host. Needs a C compiler and the submodule vendor/NOVA."""
import os
import shutil
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "playground"))
import asm  # noqa: E402

HAVE = any(shutil.which(c) for c in ("gcc", "clang", "cc")) and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.c"))


def prog(text):
    return asm.to_bytes(asm.assemble(text))


def chain(n, head="r1", tail="r2"):
    """NEW HEAD; then N more entities each linked from the one before at label 0; the last in TAIL. Uses r3 as scratch."""
    lines = ["NEW %s" % head, "COPY %s %s" % (tail, head)]
    for _ in range(n):
        lines += ["NEW r3", "SET %s 0 r3" % tail, "COPY %s r3" % tail]
    return "\n".join(lines + ["HALT"]) + "\n"


def extend(n, tail="r2"):
    lines = []
    for _ in range(n):
        lines += ["NEW r3", "SET %s 0 r3" % tail, "COPY %s r3" % tail]
    return "\n".join(lines + ["HALT"]) + "\n"


def walk(st, reg, limit=100):
    e, steps = st["regs"][reg], 0
    while e and steps < limit:
        e, steps = st["relations"][e - 1][0], steps + 1
    return steps


@unittest.skipUnless(HAVE, "needs a C compiler and the submodule vendor/NOVA")
class Chunked(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import chunks
        cls.m = chunks
        cls.ch = chunks.Chunks().__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.ch.__exit__()

    def test_a_computation_cut_in_two_gives_the_state_of_the_whole(self):
        whole = self.ch.run(prog(chain(10)))
        first = self.ch.run(prog(chain(4)))
        second = self.ch.run(prog(extend(6)), first)
        self.assertEqual(whole["relations"], second["relations"])
        self.assertEqual(whole["regs"], second["regs"])
        self.assertEqual(second["executed"], first["executed"] + 19)   # 6 entities x 3 instructions and a HALT; the cut costs one HALT
        self.assertEqual(whole["executed"] + 1, second["executed"])
        self.assertEqual(second["status"], "HALTED")

    def test_one_run_of_forty_entities_fails_and_four_chunks_with_compaction_do_not(self):
        self.assertEqual(self.ch.run(prog(chain(39)))["error"], "OOM")
        st = self.ch.run(prog(chain(9)))
        made = len(st["relations"])
        for _ in range(3):
            st = self.m.compact(st, keep=[2])
            self.assertLessEqual(len(st["relations"]), 32)
            st = self.ch.run(prog(extend(9)), st)
            self.assertEqual(st["status"], "HALTED")
            made += 9
        self.assertGreater(made, 32)

    def test_compaction_keeps_the_chain_and_drops_what_is_unreachable(self):
        st = self.ch.run(prog("NEW r1\nNEW r2\nNEW r3\nSET r1 0 r2\nHALT\n"))
        self.assertEqual(len(st["relations"]), 3)
        small = self.m.compact(st, keep=[1])
        self.assertEqual(len(small["relations"]), 2)
        self.assertEqual(walk(small, 1), 2)   # r1 and the entity it points to
        self.assertEqual(small["regs"][3], 0)

    def test_compaction_is_counted_as_host_work(self):
        sys.path.insert(0, os.path.join(ROOT, "analysis", "lib"))
        import hostwork
        led = hostwork.HostLedger()
        st = self.ch.run(prog(chain(5)))
        small = self.m.compact(st, keep=[2], ledger=led)
        self.assertEqual(led.counts["search"], small["ops"])
        self.assertGreater(led.counts["search"], 0)

    def test_a_state_of_the_wrong_kind_is_refused_by_the_core_not_by_us(self):
        st = self.ch.run(prog("NEW r1\nHALT\n"))
        st["regs"][5] = 9
        out = self.ch.run(prog("GET r6 r5 0\nHALT\n"), st)
        self.assertEqual((out["status"], out["error"]), ("FAILED", "BAD_ENTITY"))


if __name__ == "__main__":
    unittest.main()
