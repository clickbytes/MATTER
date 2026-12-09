"""Helpers shared by the nodes: judging, running an existing analysis with its output redirected, sizes."""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)
RESULTS = os.path.join(HERE, "results")
sys.path.insert(0, HERE)
import host


def judge(agree, core_score, base_score, higher_is_better=True):
    """The one rule of the tree. 'differ' if the answers differ; else compare the stated score, equal is a tie."""
    if not agree:
        return "differ"
    if core_score == base_score:
        return "tie"
    better = core_score > base_score if higher_is_better else core_score < base_score
    return "core_better" if better else "baseline_better"


def tokens(text):
    body = "\n".join(l.split(";", 1)[0].strip() for l in text.splitlines() if l.split(";", 1)[0].strip())
    return len(body.split())


_cache = {}


def load(qname):
    """The run module of an analysis, loaded and not run."""
    path = os.path.join(ROOT, "analysis", qname, "run.py")
    spec = importlib.util.spec_from_file_location("legacy_" + qname, path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(m)
    return m


def legacy(qname):
    """Run analysis/<qname>/run.py as it is, with its result file redirected into playground/results, and return the result dict."""
    if qname in _cache:
        return _cache[qname]
    m = load(qname)
    out = os.path.join(RESULTS, "legacy_%s.json" % qname)
    m.OUT = out
    code = m.main()
    with open(out, encoding="utf-8") as f:
        res = json.load(f)
    res["_exit"] = code
    _cache[qname] = res
    return res


def checks_ok(res):
    ok = sum(1 for c in res["checks"] if c["ok"])
    return {"checks": len(res["checks"]), "ok": ok, "all_as_predicted": res["all_as_predicted"]}


def rec(title, outcome, rule, core, base, agree, host_ledger=None, notes=""):
    return {"title": title, "outcome": outcome, "rule": rule, "core": core, "baseline": base, "agree": agree,
            "host": host_ledger.as_dict() if host_ledger else None, "notes": notes}
