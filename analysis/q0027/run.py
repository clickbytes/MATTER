#!/usr/bin/env python3
"""Q-0027: 'searched within a scope and not found', kept apart from four other situations, by three methods that exist and by the core.

    python3 analysis/q0027/run.py            writes analysis/results/q0027.json and prints the checks; exit 1 if any differs from the prediction

The baselines are the standard library (`sqlite3`) and run anywhere. The core's side needs Linux x86-64, gcc and the submodule vendor/NOVA at its
pinned revision (it uses the driver of analysis/q0002); where that is missing the core's runs are not made and the result says so. The programs of
the core are written in the .rel text of playground/asm.py (host work: assembling, building the situations, reading the class), counted with
analysis/lib/hostwork.py. Every expected value is read from analysis/q0027/manifest.json, written by predict.py before this script existed. No seed.
"""

import hashlib
import importlib.util
import itertools
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "analysis", "results", "q0027.json")
SITUATIONS = ["known", "searched_not_found", "not_searched", "measured_negative", "inapplicable", "absent"]
READER_IGNORES_SENSITIVITY = False      # set by a test: a reader that never looks at the sensitivity
CLASS_OF_TOKEN = {1: "known", 2: "searched_not_found", 3: "not_searched", 4: "measured_negative", 5: "inapplicable", 6: "absent"}


def _load(name, *rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, *rel))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _ledger():
    return _load("hostwork_q0027", "analysis", "lib", "hostwork.py").HostLedger()


def can_run_core():
    return (sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64") and shutil.which("gcc") is not None
            and os.path.isfile(os.path.join(ROOT, "vendor", "NOVA", "native", "rel_vm.S")))


# ---------------------------------------------------------------- the baselines

def canon(x):
    return repr(x)


def sql_record(situation, led):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE obj (value)")
    value = {"known": 12, "measured_negative": 0}.get(situation)      # a measured negative is recorded as the measured value 0
    db.execute("INSERT INTO obj VALUES (?)", (value,))
    led.count("encode")
    col = "other_field" if situation == "absent" else "value"          # an absent field has no column
    try:
        out = canon([r[0] for r in db.execute("SELECT %s FROM obj" % col)])
    except sqlite3.OperationalError:
        out = "ERR:OperationalError"
    led.count("search")
    return out


def py_dict(situation, led):
    d = {} if situation == "absent" else {"value": {"known": 12, "measured_negative": 0}.get(situation)}
    led.count("encode")
    try:
        out = canon(d["value"])
    except KeyError:
        out = "ERR:KeyError"
    led.count("search")
    return out


CASE_SQL = """SELECT CASE
  WHEN o.id IS NULL THEN 'absent'
  WHEN o.value IS NOT NULL THEN 'known'
  WHEN o.applicable = 0 THEN 'inapplicable'
  WHEN s.object IS NULL THEN 'not_searched'
  WHEN s.sensitivity IS NULL THEN 'searched_not_found'
  ELSE 'measured_negative' END
FROM (SELECT 1) LEFT JOIN objects o ON o.id = 1 LEFT JOIN searches s ON s.object = o.id"""


def sql_searches(situation, led):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE objects (id, value, applicable)")
    db.execute("CREATE TABLE searches (object, scope, date, sensitivity)")
    if situation != "absent":
        db.execute("INSERT INTO objects VALUES (1, ?, ?)", (12 if situation == "known" else None, 0 if situation == "inapplicable" else 1))
        led.count("encode", 1)
    if situation in ("searched_not_found", "measured_negative"):
        db.execute("INSERT INTO searches VALUES (1, 'Q41', '2026-12-04', ?)", (0.01 if situation == "measured_negative" else None,))
        led.count("encode", 1)
    out = db.execute(CASE_SQL).fetchone()[0]
    led.count("search")
    return out


BASELINES = {"SQL-record": sql_record, "PY-dict": py_dict, "SQL-searches": sql_searches}


def collapsed(outputs):
    pairs = ["%s~%s" % p for p in itertools.combinations(sorted(SITUATIONS), 2) if outputs[p[0]] == outputs[p[1]]]
    return pairs


# ---------------------------------------------------------------- the core

READER = """; reads one object and leaves the class token in r14 (tokens: r9 known, r10 searched and not found, r11 not searched, r12 measured negative, r13 inapplicable, r15 absent)
JEQ r1 r0 absent
GET r8 r1 0                 ; label 0: the value
JEQ r8 r0 chk_inapp
COPY r14 r9
JMP done
chk_inapp: GET r8 r1 2      ; label 2: the marker of inapplicability
JEQ r8 r0 chk_search
COPY r14 r13
JMP done
chk_search: GET r8 r1 1     ; label 1: the search record
JEQ r8 r0 not_searched
%s
JEQ r8 r0 not_found
COPY r14 r12
JMP done
not_found: COPY r14 r10
JMP done
not_searched: COPY r14 r11
JMP done
absent: COPY r14 r15
done: HALT
"""
TOKENS = "NEW r9\nNEW r10\nNEW r11\nNEW r12\nNEW r13\nNEW r15\n"       # entities 1..6, in this order: the class tokens
BUILD = {
    "known": "NEW r1\nNEW r2\nSET r1 0 r2\n",
    "searched_not_found": "NEW r1\nNEW r3\nNEW r4\nNEW r5\nSET r3 0 r4\nSET r3 1 r5\nSET r1 1 r3\n",
    "not_searched": "NEW r1\n",
    "measured_negative": "NEW r1\nNEW r3\nNEW r4\nNEW r5\nNEW r6\nSET r3 0 r4\nSET r3 1 r5\nSET r3 2 r6\nSET r1 1 r3\n",
    "inapplicable": "NEW r1\nNEW r7\nSET r1 2 r7\n",
    "absent": "",
}


def reader_text():
    # the sensitivity is read from label 2 of the search record; a test may remove that read
    step = "COPY r8 r0" if READER_IGNORES_SENSITIVITY else "GET r8 r8 2"
    return READER % step


def program_text(situation):
    return TOKENS + BUILD[situation] + reader_text()


def limit_text(k):
    return "NEW r1\nNEW r3\nSET r1 1 r3\nCHAIN r4 %d r8\nSET r3 0 r4\nHALT\n" % k


def core_runs(led):
    asm = _load("asm_q0027", "playground", "asm.py")
    q2 = _load("q0002_q0027", "analysis", "q0002", "run.py")
    progs, texts = [], {}
    for domain in ("origins", "astro"):
        for s in SITUATIONS:
            text = program_text(s)
            texts[(domain, s)] = text
            progs.append(("%s/%s" % (domain, s), asm.assemble(text)))
            led.count("encode", len(text.splitlines()))
    for k in (30, 31, 41):
        progs.append(("limit/%d" % k, asm.assemble(limit_text(k))))
        led.count("encode", 1)
    with tempfile.TemporaryDirectory() as tmp:
        exe = q2.build_driver(tmp)
        done = q2.run_driver(exe, progs)
    out = {"runs": {}, "limits": {}, "opcodes_beyond_the_six": 0}
    for (name, ins), r in zip(progs, done):
        c = r["c"]
        status = q2.STATUS[c["status"]]
        if name.startswith("limit/"):
            out["limits"]["chain_" + name.split("/")[1]] = "HALTED" if status == "HALTED" else "%s/%s" % (status, q2.ERROR[c["error"]])
            continue
        cls = CLASS_OF_TOKEN.get(c["regs"][14]) if status == "HALTED" else None
        led.count("decode")
        out["runs"][name] = {"status": status, "class": cls, "executed": c["executed"], "entities": c["entity_count"], "backends_equal": r["backends_equal"]}
        out["opcodes_beyond_the_six"] += sum(1 for i in ins if i[0] not in (1, 2, 3, 4, 5, 6))
    out["same_program_text_in_both_domains"] = all(texts[("origins", s)] == texts[("astro", s)] for s in SITUATIONS)
    out["program_sha256"] = {s: hashlib.sha256(texts[("origins", s)].encode()).hexdigest()[:16] for s in SITUATIONS}
    return out


# ---------------------------------------------------------------- the vocabularies (names only; the core does not read them)

def vocab_fields():
    res = {}
    for name, section in (("origins", "searches"), ("astro", "surveys")):
        path = os.path.join(ROOT, "vocabularies", name + ".toml")
        raw = open(path, "rb").read()
        m = re.search(r"\[%s\]\s*\nfields\s*=\s*\[(.*?)\]" % section, raw.decode("utf-8"), re.S)
        res[name] = {"fields": re.findall(r'"([^"]+)"', m.group(1)) if m else None, "sha256": hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()[:16]}
    return res


# ---------------------------------------------------------------- the comparison with the prediction

def run(with_core=True):
    led = {m: _ledger() for m in BASELINES}
    outputs = {m: {s: fn(s, led[m]) for s in SITUATIONS} for m, fn in BASELINES.items()}
    core = None
    core_led = _ledger()
    if with_core:
        core = core_runs(core_led)
        outputs["CORE"] = {s: core["runs"]["origins/" + s]["class"] for s in SITUATIONS}
    res = {"outputs": outputs, "collapsed_pairs": {m: len(collapsed(o)) for m, o in outputs.items()},
           "collapsed_which": {m: collapsed(o) for m, o in outputs.items()}, "core": core,
           "host_work": dict({m: led[m].as_dict() for m in led}, **({"CORE": core_led.as_dict()} if with_core else {})),
           "vocabularies": vocab_fields()}
    return res


def compare(res, man):
    checks = []

    def chk(name, expected, observed):
        checks.append({"check": name, "expected": expected, "observed": observed, "ok": expected == observed})

    exp = man["expected"]
    for m, pred in exp["outputs"].items():
        if m in res["outputs"]:
            chk("%s: native outputs" % m, pred, res["outputs"][m])
            chk("%s: collapsed pairs" % m, exp["collapsed_pairs"][m], res["collapsed_pairs"][m])
    for m in ("SQL-record", "PY-dict"):
        chk("%s: which pairs" % m, sorted(exp["collapsed_which_for_the_record_and_the_dict"]), sorted(res["collapsed_which"][m]))
    core = res["core"]
    if core is not None:
        er = exp["core_runs"]
        chk("core: runs that halt", 12, sum(1 for r in core["runs"].values() if r["status"] == "HALTED"))
        chk("core: backend divergences", 0, sum(1 for r in core["runs"].values() if not r["backends_equal"]))
        chk("core: the same program text in both domains", er["same_program_text_in_both_domains"], core["same_program_text_in_both_domains"])
        chk("core: opcodes beyond the six", er["opcodes_beyond_the_six"], core["opcodes_beyond_the_six"])
        for k in ("chain_30", "chain_31", "chain_41"):
            chk("core: scope as a chain, %s" % k, exp["limits"][k], core["limits"][k])
        for dom in ("origins", "astro"):
            chk("core: classes in %s equal the situations" % dom, {s: s for s in SITUATIONS}, {s: core["runs"]["%s/%s" % (dom, s)]["class"] for s in SITUATIONS})
    return checks


def main():
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        man = json.load(f)
    if not can_run_core():
        sys.exit("the core's side needs Linux x86-64, gcc and the submodule vendor/NOVA; nothing was written")
    if can_run_core():
        rev = subprocess.run(["git", "-C", os.path.join(ROOT, "vendor", "NOVA"), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        if rev != man["core"]["revision"]:
            sys.exit("vendor/NOVA is at %r, the manifest pins %s" % (rev, man["core"]["revision"]))
    res = run(with_core=can_run_core())
    checks = compare(res, man)
    result = {"case": man["case"], "question": "Q-0027", "core_revision": man["core"]["revision"], "core_run": can_run_core(), "checks": checks, **res,
              "all_as_predicted": all(c["ok"] for c in checks)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    for c in checks:
        print("%s   %s: expected %s, observed %s" % ("ok " if c["ok"] else "DIFF", c["check"], c["expected"], c["observed"]))
    print("as predicted: %s" % result["all_as_predicted"])
    return 0 if result["all_as_predicted"] else 1


if __name__ == "__main__":
    sys.exit(main())
