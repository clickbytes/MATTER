"""One place that builds the driver of the pinned core and runs programs on it. Linux x86-64 and gcc; on Windows run through WSL.

    with Core() as core:
        runs = core.run([("name", instructions_or_bytes), ...])    # a list of the driver's JSON records, one per program
"""
import json, os, subprocess, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NATIVE = os.path.join(ROOT, "vendor", "NOVA", "native")
DRIVER = os.path.join(ROOT, "analysis", "q0002", "tuple_driver.c")
STATUS = {0: "RUNNING", 1: "HALTED", 2: "EXHAUSTED", 3: "FAILED"}
ERROR = {0: "none", 1: "BUDGET", 2: "OOM", 3: "NULL_SOURCE", 4: "BAD_ENTITY", 5: "BAD_OPCODE"}


class Core:
    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.exe = os.path.join(self.tmp.name, "driver")
        subprocess.run(["gcc", "-O2", "-std=c17", "-Wall", "-Wextra", "-Werror", "-I", NATIVE, "-o", self.exe, DRIVER,
                        os.path.join(NATIVE, "rel_vm.c"), os.path.join(NATIVE, "rel_vm.S")], check=True)
        self.seconds = 0.0
        return self

    def __exit__(self, *a):
        self.tmp.cleanup()

    def run(self, programs):
        import asm
        lines = []
        for name, p in programs:
            blob = p if isinstance(p, bytes) else asm.to_bytes(p)
            lines.append("%s %s\n" % (name, blob.hex()))
        t0 = time.perf_counter()
        done = subprocess.run([self.exe], input="".join(lines), capture_output=True, text=True, check=True)
        self.seconds += time.perf_counter() - t0
        return [json.loads(l) for l in done.stdout.splitlines()]


def summary(r):
    """The few numbers of one run that every node reports."""
    if not r["loaded"]:
        return {"loaded": False, "reason": r["reason"]}
    s = r["c"]
    return {"loaded": True, "status": STATUS[s["status"]], "error": ERROR[s["error"]], "executed": s["executed"],
            "entities": s["entity_count"], "allocations": s["allocations"], "searches": s["searches"],
            "writes": s["relation_writes"], "backends_equal": r["backends_equal"]}
