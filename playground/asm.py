"""Assembler and validator for the six-instruction core (host side; this is host work, not a result of the core).

Syntax, one instruction per line, ';' starts a comment, 'name:' defines a label for JEQ:
    NEW d | GET d base label | SET base label target | COPY d source | JEQ left right target | HALT
Three macros, expanded here on the host: CONST d n (the number n as a chain, head in d; r15 is the scratch register, so d must not be r15),
CHAIN d n t (a chain of n entities, label 0 to the next, head in d, t is a scratch
register; n = 0 gives null) and JMP target (an unconditional jump, JEQ r0 r0 target).
Registers are r0..r15, relation labels 0..3, a JEQ target is a label name or an instruction number.
Limits are those of vendor/NOVA/native/rel_vm.h: 16 registers, 4 labels, 32 entities.
"""
import struct

OPS = {"NEW": (1, "r"), "GET": (2, "rrl"), "SET": (3, "rlr"), "COPY": (4, "rr"), "JEQ": (5, "rrp"), "HALT": (6, "")}
REGISTERS, LABELS = 16, 4


class AsmError(Exception):
    pass


def _expand(no, parts):
    op = parts[0].upper()
    if op == "JMP":
        if len(parts) != 2:
            raise AsmError("line %d: JMP takes 1 operand" % no)
        return [(no, ["JEQ", "r0", "r0", parts[1]])]
    if op == "CONST":
        if len(parts) != 3 or not parts[2].isdigit():
            raise AsmError("line %d: CONST takes a register and a number" % no)
        if parts[1].lower() == "r15":
            raise AsmError("line %d: CONST uses r15 as scratch, choose another register" % no)
        return _expand(no, ["CHAIN", parts[1], parts[2], "r15"])
    if op != "CHAIN":
        return [(no, parts)]
    if len(parts) != 4 or not parts[2].isdigit():
        raise AsmError("line %d: CHAIN takes a register, a length and a scratch register" % no)
    d, n, t = parts[1], int(parts[2]), parts[3]
    if n == 0:
        return [(no, ["COPY", d, "r0"])]
    out = [(no, ["NEW", d])]
    for _ in range(n - 1):
        out += [(no, ["NEW", t]), (no, ["SET", t, "0", d]), (no, ["COPY", d, t])]
    return out


def assemble(text):
    lines, names = [], {}
    for no, raw in enumerate(text.splitlines(), 1):
        s = raw.split(";", 1)[0].strip()
        if not s:
            continue
        while ":" in s:
            name, s = [p.strip() for p in s.split(":", 1)]
            if not name.isidentifier():
                raise AsmError("line %d: bad label name %r" % (no, name))
            if name in names:
                raise AsmError("line %d: label %r defined twice" % (no, name))
            names[name] = len(lines)
        if s:
            lines.extend(_expand(no, s.split()))
    out = []
    for no, parts in lines:
        op, args = parts[0].upper(), parts[1:]
        if op not in OPS:
            raise AsmError("line %d: unknown instruction %r (known: %s)" % (no, parts[0], ", ".join(OPS)))
        code, kinds = OPS[op]
        if len(args) != len(kinds):
            raise AsmError("line %d: %s takes %d operand(s), got %d" % (no, op, len(kinds), len(args)))
        vals = []
        for a, k in zip(args, kinds):
            if k == "r":
                if not (a[:1] in "rR" and a[1:].isdigit() and int(a[1:]) < REGISTERS):
                    raise AsmError("line %d: %r is not a register r0..r%d" % (no, a, REGISTERS - 1))
                vals.append(int(a[1:]))
            elif k == "l":
                if not (a.isdigit() and int(a) < LABELS):
                    raise AsmError("line %d: relation label %r must be 0..%d" % (no, a, LABELS - 1))
                vals.append(int(a))
            else:
                if a in names:
                    vals.append(names[a])
                elif a.isdigit():
                    vals.append(int(a))
                else:
                    raise AsmError("line %d: unknown jump target %r" % (no, a))
                if vals[-1] > len(lines):
                    raise AsmError("line %d: jump target %d is past the end (%d instructions)" % (no, vals[-1], len(lines)))
        out.append(tuple([code] + vals))
    if not out:
        raise AsmError("empty program")
    return out


def to_bytes(instructions):
    head = b"REL1" + struct.pack("<HHHHII", 1, 20, 16, 0, len(instructions), 0)
    return head + b"".join(struct.pack("<IIII", *(list(i) + [0] * (4 - len(i)))) for i in instructions)
