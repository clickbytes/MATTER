"""Run a program on the core starting from a given state, and keep a state small between runs. Works on Windows, Linux and macOS with gcc or clang.

The core has no deallocation and 32 entities (C-0001). A computation that needs more is cut into chunks: after a chunk the host keeps only what is
reachable from the registers it will still need, renumbers it and starts the next chunk from that state. The renumbering is host work (D-0007) and is
counted by the caller's ledger (kind "search": a choice made by the host over what to keep). Nothing in the core changes.

    with Chunks() as ch:
        st = ch.run(program_bytes)                     # from the empty state
        st = compact(st, keep=[10, 11])                # keep what registers r10 and r11 reach, drop the rest
        st = ch.run(next_program_bytes, st)            # a chunk that starts with them
"""
import json, os, shutil, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NATIVE = os.path.join(ROOT, "vendor", "NOVA", "native")
DRIVER = os.path.join(HERE, "chunk_driver.c")
STATUS = {0: "RUNNING", 1: "HALTED", 2: "EXHAUSTED", 3: "FAILED"}
ERROR = {0: "none", 1: "BUDGET", 2: "OOM", 3: "NULL_SOURCE", 4: "BAD_ENTITY", 5: "BAD_OPCODE"}
REGS, ENTITIES, LABELS = 16, 32, 4


def empty():
    return {"regs": [0] * REGS, "relations": [], "executed": 0}


def pack(st):
    words = list(st["regs"]) + [len(st["relations"])]
    rows = [list(r) for r in st["relations"]] + [[0] * LABELS] * (ENTITIES - len(st["relations"]))
    for r in rows:
        words += r
    return b"".join(w.to_bytes(4, "little") for w in words).hex()


def compact(st, keep, ledger=None):
    """Keep the entities reachable from the registers in KEEP (numbers 0 to 15), renumber them in the order they are found, zero the other registers.
    Returns the new state and the list of host operations it took (for the ledger)."""
    order, seen, ops = [], {}, 0
    stack = [st["regs"][r] for r in keep if st["regs"][r]]
    queue = list(stack)
    while queue:
        e = queue.pop(0)
        if e == 0 or e in seen:
            continue
        seen[e] = len(order) + 1
        order.append(e)
        ops += 1
        queue += [t for t in st["relations"][e - 1] if t]
    new_rows = [[seen.get(t, 0) if t else 0 for t in st["relations"][e - 1]] for e in order]
    regs = [0] * REGS
    for r in keep:
        regs[r] = seen.get(st["regs"][r], 0)
    out = {"regs": regs, "relations": new_rows, "executed": st["executed"]}
    out["ops"] = ops
    if ledger is not None:
        ledger.count("search", ops)          # the host chose what to keep (D-0007)
    return out


class Chunks:
    def __enter__(self):
        cc = next((c for c in (os.environ.get("CC"), "gcc", "clang", "cc") if c and shutil.which(c)), None)
        if cc is None:
            raise RuntimeError("no C compiler (gcc or clang) on the path")
        self.tmp = tempfile.TemporaryDirectory()
        self.exe = os.path.join(self.tmp.name, "chunk_driver" + (".exe" if os.name == "nt" else ""))
        subprocess.run([cc, "-O2", "-std=c17", "-Wall", "-Wextra", "-Werror", "-I", NATIVE, "-o", self.exe, DRIVER, os.path.join(NATIVE, "rel_vm.c")], check=True)
        return self

    def __exit__(self, *a):
        self.tmp.cleanup()

    def run(self, program, state=None):
        """Run PROGRAM (bytes) from STATE (empty if None). Returns the final state, with status and error; does not raise on a failed run."""
        line = "p %s %s\n" % (program.hex(), pack(state) if state and state["relations"] or state and any(state["regs"]) else "-")
        out = subprocess.run([self.exe], input=line, capture_output=True, text=True, check=True).stdout
        r = json.loads(out)
        if not r["loaded"]:
            raise ValueError("refused by the core's loader: %s" % (r.get("reason") or r))
        before = state["executed"] if state else 0
        return {"regs": r["regs"], "relations": r["relations"], "status": STATUS[r["status"]], "error": ERROR[r["error"]], "executed": before + r["executed"]}
