"""Level 3: a change of the system against a change of what is known about it (CTX-E, Q-0007).
The core side is the run of analysis/q0007, which compares each of its 65 runs with the manifest written before it; the baseline side is
a plain list of worlds with an 'excluded' flag, written here and compared with the same manifest."""
import json, os
from .common import judge, rec, legacy, checks_ok, ROOT
import host

RULE = "score = sequences (of those in the node) whose result equals the manifest, in every field but the entity count (higher is better)"


def manifest():
    return json.load(open(os.path.join(ROOT, "analysis", "q0007", "manifest.json"), encoding="utf-8"))


def say(values):
    values = sorted(set(values))
    if not values:
        return "CONTRADICTION"
    return ("EXACT:" if len(values) == 1 else "UNKNOWN:") + ",".join(str(x) for x in values)


def baseline(seq, led=None):
    worlds = [{"x0": x0, "v": v, "x": None, "out": False} for v in (1, 2) for x0 in (0, 1)]
    clock = 0
    for op in seq:
        if op == "S":
            for w in worlds:
                w["x"] = w["x0"] + 3 * w["v"]
            clock = 1
        else:
            for w in worlds:
                pos = w["x"] if clock else w["x0"]
                if not {"A": w["v"] == 2, "B": pos == 6, "D": pos == 0}[op]:
                    w["out"] = True
        if led:
            led.count("search", len(worlds))
    alive = [w for w in worlds if not w["out"]]
    return {"worlds": len(alive), "x0": say(w["x0"] for w in alive), "x": say((w["x"] if clock else w["x0"]) for w in alive),
            "v": say(w["v"] for w in alive), "clock": clock}


def _same(a, b):
    return {k: v for k, v in a.items() if k != "entities"} == {k: v for k, v in b.items() if k != "entities"}


def _score(keys, led):
    exp = manifest()["expected"]
    got = {k: baseline([] if k == "-" else k.split(","), led) for k in keys}
    return sum(_same(got[k], exp[k]) for k in keys), got


def _node(title, keys, legacy_ok_needed=True):
    led = host.ledger()
    q7 = legacy("q0007")
    equal, got = _score(keys, led)
    exp = manifest()["expected"]
    # the core side: its run compared each of the 65 with the manifest; "differ from the manifest" is an empty list when all agree
    core_equal = len(keys) if q7["all_as_predicted"] else None
    agree = equal == len(keys) and q7["all_as_predicted"]
    return rec(title, judge(agree, core_equal or 0, equal), RULE,
               {"equal_to_manifest": core_equal, "legacy": checks_ok(q7)}, {"equal_to_manifest": equal, "of": len(keys)}, agree, led,
               "first baseline of this case; the core's entities are 14 (25 after a step), the list of worlds has 4 records"), got


def n31(c):
    return _node("a step alone", ["S"])[0]


def n32(c):
    return _node("an observation alone: speed, position now (6), position now (0)", ["A", "B", "D"])[0]


def n33(c):
    keys = ["A,S", "S,A", "B,S", "S,B", "D,S", "S,D"]
    r, got = _node("a step and one observation, in both orders", keys)
    exp = manifest()["expected"]
    r["core"]["note"] = "A commutes with S; B and D do not (as in the manifest swaps)"
    r["baseline"]["order_matters"] = {o: got["%s,S" % o] != got["S,%s" % o] for o in "ABD"}
    r["agree"] = r["agree"] and r["baseline"]["order_matters"] == {"A": False, "B": True, "D": True}
    return r


def n34(c):
    import gen
    man = manifest()
    keys = list(man["expected"])
    assert sorted(keys) == sorted(",".join(s) or "-" for s in gen.sequences("ABDS")), "the generator and the manifest disagree on the 65 sequences"
    r, got = _node("all 65 sequences of A, B, D and S", keys)
    oo, os_ = [0, 0], {"A": [0, 0], "B": [0, 0], "D": [0, 0]}
    for k in keys:
        s = [] if k == "-" else k.split(",")
        for i in range(len(s) - 1):
            a, b = s[i], s[i + 1]
            t = s[:i] + [b, a] + s[i + 2:]
            same = got[k] == got[",".join(t) or "-"]
            if "S" not in (a, b):
                oo[0] += 1
                oo[1] += same
            else:
                o = a if b == "S" else b
                os_[o][0] += 1
                os_[o][1] += not same
    r["baseline"]["swaps"] = {"obs_obs": oo, "obs_step": os_}
    swaps_ok = oo == man["swaps"]["obs_obs"] and all(os_[o] == man["swaps"]["obs_step"][o] for o in "ABD")
    r["agree"] = r["agree"] and swaps_ok
    r["outcome"] = judge(r["agree"], len(keys), len(keys) if swaps_ok else 0)
    return r


NODES = {"3.1": n31, "3.2": n32, "3.3": n33, "3.4": n34}
