"""tools/gate.py: the one command before a commit. Its path conversion for WSL is tested here; the gate itself is run by hand."""

import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    spec = importlib.util.spec_from_file_location("gate", os.path.join(ROOT, "tools", "gate.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Gate(unittest.TestCase):
    def test_a_windows_path_becomes_the_mount_path(self):
        gate = load()
        self.assertEqual(gate.wsl_path(r"D:\Git\matter"), "/mnt/d/Git/matter")
        self.assertEqual(gate.wsl_path(r"C:\Users\x"), "/mnt/c/Users/x")


if __name__ == "__main__":
    unittest.main()
