"""Compile a candidate's program, run it on the core's C backend and read the flags (see CONTRACT.md). No candidate-specific code here."""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.dirname(HERE)
sys.path.insert(0, PLAY)
import asm, chunks  # noqa: E402

SIX = (1, 2, 3, 4, 5, 6)


def load_compiler(name):
    path = os.path.join(HERE, "candidates", name, "compiler.py")
    spec = importlib.util.spec_from_file_location("cand_" + name, path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    try:
        spec.loader.exec_module(m)
    finally:
        sys.path.remove(os.path.dirname(path))
    return m


def tokens(text, comment=None):
    """Words of a source text, comments and blank lines dropped. COMMENT is the comment leader of the language (';' or '#')."""
    out = 0
    for line in text.splitlines():
        if comment and comment in line:
            line = line.split(comment, 1)[0]
        for ch in "{}()[],:=.":
            line = line.replace(ch, " %s " % ch)
        out += len(line.split())
    return out


def lines(text, comment=None):
    return sum(1 for l in text.splitlines() if (l.split(comment, 1)[0] if comment else l).strip())


def run(compiled, core):
    """COMPILED is what compile() returned; CORE is an open chunks.Chunks. Returns the facts of the run and the flags read."""
    parts = compiled["chunks"] if "chunks" in compiled else [{"rel": compiled["rel"], "keep": None}]
    state, n_ins, beyond, peak, ops = None, 0, 0, 0, 0
    for i, part in enumerate(parts):
        ins = asm.assemble(part["rel"])
        n_ins += len(ins)
        beyond += sum(1 for x in ins if x[0] not in SIX)
        state = core.run(asm.to_bytes(ins), state)
        peak = max(peak, len(state["relations"]))
        if state["status"] != "HALTED":
            return {"status": state["status"], "error": state["error"], "instructions": n_ins, "chunks": len(parts), "flags": None}
        if i < len(parts) - 1:
            state = chunks.compact(state, part["keep"])
            ops += state["ops"]
    flags = {}
    for name, (reg, label) in compiled["outputs"].items():
        e = state["regs"][reg]
        flags[name] = bool(e) if label is None else bool(e and state["relations"][e - 1][label])
    return {"status": "HALTED", "error": "none", "instructions": n_ins, "executed": state["executed"], "entities_peak": peak,
            "opcodes_beyond_the_six": beyond, "chunks": len(parts), "compaction_ops": ops, "flags": flags}
