"""The one door to the routines of the analyses, with a version and the hashes of the sources they come from.

The routines (a program with jumps, unary chains, bit chains, the sum in place, the product) are defined in the run.py of the
analysis that first needed them, and each later run loads the one before it: q0022 loads q0020, which loads q0018, q0004 and
q0002. That chain is not moved here, because moving a definition moves the flags that the tests set on its module and would
move saved results. What this module adds is the single import point for new work and a pin: PINS holds the SHA-256 of each
source (line ends normalised to LF, so a Windows checkout and a Linux one agree). When a source changes, `changed()` names it
and the version is raised in the same commit that regenerates and compares every saved result.

New work loads this file by path (analysis is not a package) and calls `api()`; see tests/test_lib.py for the pattern.
"""

import hashlib
import importlib.util
import os

VERSION = "1"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

SOURCES = {
    "q0002": "analysis/q0002/run.py",   # the driver, the opcodes, the status and error names
    "q0004": "analysis/q0004/run.py",   # Prog, unary chains: build, emit_add, emit_mul, emit_eq, emit_le
    "q0018": "analysis/q0018/run.py",   # bit chains: bbuild, badd, beq
    "q0020": "analysis/q0020/run.py",   # the sum in place and the looped count: iadd, setchain
    "q0022": "analysis/q0022/run.py",   # the product: bmul, shl
}

# Written by `python analysis/lib/routines.py --pin`; compared by tests/test_lib.py.
PINS = {
    "q0002": "1994cbb9a9b4e9ea4d56a56f176103f6ecc69af235b328fc0c1fda78ff4cd0a1",
    "q0004": "5705a5a0c41a4430607fc22741aacd9fcbb3266e0f088994ca6c9652e56c137d",
    "q0018": "9c370edacb47d1ae21d3a0170a6f2abe2b6cf0fc2410950aba85ebf6155a8a4b",
    "q0020": "c0bd0316cddf265806d6d6f8dabb2d5c93756ad398f35b2abb4f31ae9ec3be6f",
    "q0022": "3432d10cd6ee80a2a2514e31f23b4740488bbd628880cc082aab5245be778a80",
}


def digest(rel):
    with open(os.path.join(ROOT, *rel.split("/")), "rb") as f:
        data = f.read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def changed():
    """The names of the sources whose hash is no longer the pinned one."""
    return [name for name, rel in SOURCES.items() if digest(rel) != PINS[name]]


def _load(name):
    rel = SOURCES[name]
    spec = importlib.util.spec_from_file_location(name + "_run", os.path.join(ROOT, *rel.split("/")))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_cache = {}


def module(name):
    """The run module of one analysis, loaded once."""
    if name not in _cache:
        _cache[name] = _load(name)
    return _cache[name]


def api():
    """The routines by name, as one namespace-like dict. Loading the last module loads the whole chain."""
    r22 = module("q0022")
    r20, b18, a4, q = r22.R20, r22.B18, r22.A4, r22.Q
    return {
        "version": VERSION,
        "core": q,                      # program_bytes, build_driver, run_driver, STATUS, ERROR, opcodes
        "Prog": a4.Prog,
        "build": a4.build, "emit_add": a4.emit_add, "emit_mul": a4.emit_mul,
        "emit_eq": a4.emit_eq, "emit_le": a4.emit_le,
        "bbuild": b18.bbuild, "badd": b18.badd, "beq": b18.beq, "bdecode": b18.decode, "ONE": b18.ONE,
        "iadd": r20.iadd, "setchain": r20.setchain,
        "bmul": r22.bmul, "shl": r22.shl,
    }


def pin():
    """Rewrite PINS in this file from the sources as they are now."""
    path = os.path.join(HERE, "routines.py")
    text = open(path, encoding="utf-8").read()
    start, end = text.index("PINS = {"), text.index("}\n", text.index("PINS = {")) + 2
    body = "PINS = {\n" + "".join('    "%s": "%s",\n' % (n, digest(rel)) for n, rel in SOURCES.items()) + "}\n"
    open(path, "w", encoding="utf-8", newline="\n").write(text[:start] + body + text[end:])


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--pin"]:
        pin()
        print("pinned")
    else:
        print("changed: %s" % (changed() or "none"))
