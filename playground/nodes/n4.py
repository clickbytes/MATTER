"""Level 4: quantities with dimension, unit and frame (Q-0006). 21 cases, refusals included. The baseline is a small units layer written for
the case (analysis/q0024), once without the rules the core's program also had to be given and once with them."""
import json, os
from fractions import Fraction as F
from .common import judge, rec, legacy, load, checks_ok, ROOT
import host

RULE = "score = cases of the subset whose outcome equals the manifest (higher is better); the baseline is the layer WITH the three rules the host also gave the core"
SUBSETS = {
    "4.1": ("a sum or a comparison across yards and feet, and across dimensions", lambda k: "yd" in k or "ft" in k or "length" in k),
    "4.2": ("absolute temperature against a difference, and frames that are missing or differ", lambda k: "absolute" in k or "difference" in k or "frame" in k),
    "4.3": ("all 21 cases", lambda k: True),
}


def manifest():
    return json.load(open(os.path.join(ROOT, "analysis", "q0006", "manifest.json"), encoding="utf-8"))["cases"]


def layer_with_rules(q24, case):
    """The minimal layer plus the three rules: frames, the kind of a temperature, which quotients exist."""
    a, b, op = case["a"], case["b"], case["op"]
    if op in ("add", "eq"):
        if a["f"] is None or b["f"] is None:
            return ("refused", "MISSING_FRAME")
        if a["f"] != b["f"]:
            return ("refused", "FRAME")
        if q24.DIM[a["d"]] != q24.DIM[b["d"]]:
            return ("refused", "DIM")
        if op == "add" and a["d"] == "TABS" and b["d"] == "TABS":
            return ("refused", "KIND")
        return q24.units_layer(case)
    if b["v"] == 0:
        return ("refused", "ZERO")
    if (a["d"], b["d"]) != ("LEN", "TIME"):
        return ("refused", "DIM")
    return ("value", q24.base(a) / q24.base(b))


def make(node):
    title, pick = SUBSETS[node]

    def run(c):
        q6 = legacy("q0006")
        q24 = load("q0024")
        cases = {k: v for k, v in manifest().items() if pick(k)}
        plain = sum(q24.matches(v, q24.units_layer(v)) for v in cases.values())
        ruled = sum(q24.matches(v, layer_with_rules(q24, v)) for v in cases.values())
        core_ok = len(cases) if q6["all_as_predicted"] else None
        agree = bool(q6["all_as_predicted"])
        led = host.ledger().count("law", 3).count("encode", len(cases)).count("compare", len(cases))
        return rec(title, judge(agree, core_ok or 0, ruled), RULE,
                   {"equal_to_manifest": core_ok, "of": len(cases), "legacy": checks_ok(q6)},
                   {"minimal_layer": plain, "layer_with_three_rules": ruled, "of": len(cases)}, agree, led,
                   "the three rules (frames, the kind of a temperature, which quotients exist) are the host's in both")
    return run


NODES = {k: make(k) for k in SUBSETS}
