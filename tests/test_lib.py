"""analysis/lib: the pinned door to the routines, and the counter of the host's work. Runs everywhere; no core is run."""

import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    spec = importlib.util.spec_from_file_location("lib_" + name, os.path.join(ROOT, "analysis", "lib", name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Routines(unittest.TestCase):
    def test_no_source_of_a_routine_has_changed_since_it_was_pinned(self):
        self.assertEqual(load("routines").changed(), [],
                         "a source of the routines changed: regenerate and compare every saved result, then run analysis/lib/routines.py --pin and raise VERSION")

    def test_every_routine_is_there_and_a_program_resolves_its_jumps(self):
        api = load("routines").api()
        for name in ("Prog", "build", "emit_add", "emit_mul", "emit_eq", "emit_le", "bbuild", "badd", "beq",
                     "iadd", "setchain", "bmul", "shl", "bdecode", "core"):
            self.assertIn(name, api)
        p = api["Prog"]()
        loop = p.label()
        p.here(loop)
        p.jump(loop)
        self.assertEqual(p.code(), [(api["core"].JEQ, 0, 0, 0)])

    def test_a_changed_source_is_named(self):
        routines = load("routines")
        routines.PINS["q0022"] = "0" * 64
        self.assertEqual(routines.changed(), ["q0022"])


class HostWork(unittest.TestCase):
    def test_counts_by_kind_and_a_total(self):
        ledger = load("hostwork").HostLedger()
        ledger.count("law").count("law", 2).count("decode", 5)
        self.assertEqual(ledger.as_dict(), {"law": 3, "encode": 0, "decode": 5, "compare": 0, "search": 0, "total": 8})

    def test_an_unknown_kind_and_a_fractional_count_are_refused(self):
        ledger = load("hostwork").HostLedger()
        with self.assertRaises(KeyError):
            ledger.count("magic")
        with self.assertRaises(ValueError):
            ledger.count("law", 1.5)
        with self.assertRaises(ValueError):
            ledger.count("law", -1)

    def test_ledgers_add(self):
        hostwork = load("hostwork")
        a, b = hostwork.HostLedger().count("law", 2), hostwork.HostLedger().count("law", 1).count("search", 4)
        self.assertEqual(a.merged(b).as_dict()["total"], 7)
        self.assertEqual(a.as_dict()["total"], 2)


if __name__ == "__main__":
    unittest.main()
