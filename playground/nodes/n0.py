"""Level 0: warm-up. The core is expected to lose on length; this level checks the tool, not the claim."""
import os
from .common import judge, tokens, rec, HERE
import core as corelib, host

RULE = "score = tokens of the description (lower is better); the answers must agree"


def _rel(name):
    return open(os.path.join(HERE, "examples", name), encoding="utf-8").read()


def n01(c):
    import asm
    text = _rel("tuple.rel")
    r = c.run([("tuple", asm.assemble(text))])[0]
    s = corelib.summary(r)
    rows = r["c"]["relations"]
    led = host.ledger().count("decode", 1).count("compare", 1)
    agree = s["status"] == "HALTED" and rows[2][:2] == [1, 2]
    base = ("A", "B")
    base_text = open(os.path.join(HERE, "examples", "tuple.python.txt"), encoding="utf-8").read()
    core_t, base_t = tokens(text), len(base_text.split())
    return rec("the tuple (A, B)", judge(agree, core_t, base_t, False), RULE,
               dict(s, tokens=core_t), {"value": list(base), "tokens": base_t}, agree, led)


def n02(c):
    import asm
    text = _rel("chain.rel")
    r = c.run([("chain", asm.assemble(text))])[0]
    s = corelib.summary(r)
    agree = s["status"] == "HALTED" and s["entities"] == 3 and r["c"]["regs"][4] == 0
    base_text = "n = [3]\nwhile n: n = next(n)"
    core_t = tokens(text)
    base_t = len("class N: pass\na=N();b=N();c=N();a.next=b;b.next=c\nx=a\nwhile x: x=x.next".split())
    led = host.ledger().count("decode", 1)
    return rec("a chain of three and a walk along it", judge(agree, core_t, base_t, False), RULE,
               dict(s, tokens=core_t), {"tokens": base_t}, agree, led)


NODES = {"0.1": n01, "0.2": n02}
