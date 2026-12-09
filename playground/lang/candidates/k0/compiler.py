"""K0, the control: hand-written assembly of playground/asm.py. The only addition is a directive that names an output:

    ;! out NAME REG [LABEL]      the flag NAME is read from register REG (r0..r15), or from label LABEL (0..3) of the entity REG holds
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
import asm  # noqa: E402


class LangError(Exception):
    pass


def compile(source):
    outputs = {}
    for no, line in enumerate(source.splitlines(), 1):
        s = line.strip()
        if s.startswith(";!"):
            p = s[2:].split()
            if len(p) not in (3, 4) or p[0] != "out" or not p[2].startswith("r") or not p[2][1:].isdigit():
                raise LangError("line %d: expected ';! out NAME rN [LABEL]'" % no)
            reg, label = int(p[2][1:]), (int(p[3]) if len(p) == 4 else None)
            if reg > 15 or (label is not None and label > 3):
                raise LangError("line %d: register 0..15 and label 0..3" % no)
            outputs[p[1]] = [reg, label]
    try:
        ins = asm.assemble(source)
    except asm.AsmError as e:
        raise LangError(str(e))
    return {"rel": source, "outputs": outputs, "report": "the source is the assembly: %d instructions" % len(ins)}
