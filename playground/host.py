"""The host-work ledger of the repository (analysis/lib/hostwork.py), loaded here so that every node can count what the host does."""
import importlib.util, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ledger():
    spec = importlib.util.spec_from_file_location("hostwork", os.path.join(ROOT, "analysis", "lib", "hostwork.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.HostLedger()
