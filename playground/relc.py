#!/usr/bin/env python3
"""Compile a .rel program to a stand-alone executable that runs it on the pinned core's C backend. Works on Windows, Linux and macOS with gcc or clang.

    python playground/relc.py FILE.rel                 writes FILE.exe (FILE on Linux), prints the size and the time to build
    python playground/relc.py FILE.rel -o OUT          choose the output
    python playground/relc.py FILE.rel --measure N     build, run N times, print the build time, the size and the run time per run
    python playground/relc.py --all DIR                build and measure every .rel of DIR that assembles

The executable holds the bytecode of the program and the core's C backend (vendor/NOVA/native/rel_vm.c, unchanged), decodes the bytecode with
the core's own loader, runs to a stop and prints the final state; `OUT --json` prints it as one JSON line, `OUT --bench N` runs it N times and
prints the time per run. The assembly backend is for Linux x86-64 only and is not in the executable. The core is the pinned revision, not changed.
"""
import json, os, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NATIVE = os.path.join(ROOT, "vendor", "NOVA", "native")
sys.path.insert(0, HERE)
import asm

MAIN = r'''
#include "rel_vm.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static const unsigned char PROGRAM[] = {%s};
static const char *NAME = "%s";
static const char *STATUS[] = {"RUNNING", "HALTED", "EXHAUSTED", "FAILED"};
static const char *ERROR[] = {"none", "BUDGET", "OOM", "NULL_SOURCE", "BAD_ENTITY", "BAD_OPCODE"};

static void run(RelState *s, const RelProgram *p) {
    rel_state_init(s, 100000u);
    while (s->status == REL_RUNNING) rel_step_c(s, p);
}

static double now(void) {
    struct timespec t;
    timespec_get(&t, TIME_UTC);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(int argc, char **argv) {
    RelProgram prog;
    RelLoadError err;
    if (!rel_decode(PROGRAM, sizeof PROGRAM, &prog, &err)) {
        fprintf(stderr, "%%s: refused by the core's loader at instruction %%d, field %%s: %%s\n", NAME, (int)err.instruction, err.field, err.reason);
        return 2;
    }
    int json = argc > 1 && !strcmp(argv[1], "--json");
    if (argc > 2 && !strcmp(argv[1], "--bench")) {
        long n = atol(argv[2]);
        RelState s;
        double t0 = now();
        for (long i = 0; i < n; ++i) run(&s, &prog);
        double dt = now() - t0;
        printf("%%ld runs, %%.3f ms in all, %%.3f us per run, %%llu instructions per run\n", n, dt * 1e3, dt * 1e6 / n, (unsigned long long)s.executed);
        return 0;
    }
    RelState s;
    run(&s, &prog);
    if (json) {
        printf("{\"name\":\"%%s\",\"instructions\":%%u,\"status\":\"%%s\",\"error\":\"%%s\",\"executed\":%%llu,\"entities\":%%u,\"regs\":[", NAME, prog.count,
               STATUS[s.status], ERROR[s.error], (unsigned long long)s.executed, s.entity_count);
        for (unsigned i = 0; i < REL_REGISTER_COUNT; ++i) printf("%%s%%u", i ? "," : "", s.regs[i]);
        printf("],\"relations\":[");
        for (unsigned e = 0; e < s.entity_count; ++e) {
            printf("%%s[", e ? "," : "");
            for (unsigned l = 0; l < REL_LABEL_COUNT; ++l) printf("%%s%%u", l ? "," : "", s.relations[e][l]);
            printf("]");
        }
        printf("]}\n");
    } else {
        printf("%%s: %%u instructions, status %%s, error %%s\nexecuted %%llu, entities %%u, allocations %%llu, searches %%llu, relation writes %%llu\n", NAME, prog.count,
               STATUS[s.status], ERROR[s.error], (unsigned long long)s.executed, s.entity_count, (unsigned long long)s.allocations,
               (unsigned long long)s.searches, (unsigned long long)s.relation_writes);
        printf("registers");
        for (unsigned i = 0; i < REL_REGISTER_COUNT; ++i) printf(" %%u", s.regs[i]);
        printf("\n");
        for (unsigned e = 0; e < s.entity_count; ++e)
            if (s.relations[e][0] || s.relations[e][1] || s.relations[e][2] || s.relations[e][3])
                printf("entity %%u: labels 0..3 -> [%%u, %%u, %%u, %%u]\n", e + 1, s.relations[e][0], s.relations[e][1], s.relations[e][2], s.relations[e][3]);
    }
    rel_program_free(&prog);
    return s.status == REL_HALTED ? 0 : 1;
}
'''


def compiler():
    for name in (os.environ.get("CC"), "gcc", "clang", "cc"):
        if name and shutil.which(name):
            return name
    sys.exit("no C compiler (gcc or clang) on the path")


def exe_name(path):
    stem = os.path.splitext(path)[0]
    return stem + (".exe" if os.name == "nt" else "")


def compile_rel(path, out=None, cc=None):
    """Assemble PATH, write the C source of the executable, build it. Returns (out, seconds to build, bytes)."""
    ins = asm.assemble(open(path, encoding="utf-8").read())
    blob = asm.to_bytes(ins)
    out = out or exe_name(path)
    cc = cc or compiler()
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "prog.c")
        with open(src, "w", newline="\n") as f:
            f.write(MAIN % (",".join(str(b) for b in blob), os.path.basename(path).replace("\\", "/")))
        t0 = time.perf_counter()
        subprocess.run([cc, "-Os", "-s", "-ffunction-sections", "-fdata-sections", "-Wl,--gc-sections", "-std=c17", "-Wall", "-Wextra", "-Werror", "-I", NATIVE, "-o", out, src, os.path.join(NATIVE, "rel_vm.c")], check=True)
        secs = time.perf_counter() - t0
    return out, secs, os.path.getsize(out), len(ins)


def measure(exe, n):
    """Wall time of N runs of the executable as processes, and the time per run inside it for a large batch."""
    t0 = time.perf_counter()
    for _ in range(n):
        subprocess.run([exe, "--json"], capture_output=True, check=False)
    process = (time.perf_counter() - t0) / n
    inside = subprocess.run([exe, "--bench", "100000"], capture_output=True, text=True).stdout.strip()
    return process, inside


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    if argv[1] == "--all":
        rows = []
        for f in sorted(os.listdir(argv[2])):
            if not f.endswith(".rel"):
                continue
            p = os.path.join(argv[2], f)
            try:
                exe, secs, size, n = compile_rel(p, os.path.join(tempfile.gettempdir(), "relc_" + exe_name(f)))
            except asm.AsmError as e:
                print("%-34s refused by the assembler: %s" % (f, e))
                continue
            proc, inside = measure(exe, 20)
            print("%-34s %4d instructions  build %.2f s  %6d bytes  process %.1f ms  inside: %s" % (f, n, secs, size, proc * 1e3, inside))
        return
    path, args = argv[1], argv[2:]
    out = args[args.index("-o") + 1] if "-o" in args else None
    try:
        exe, secs, size, n = compile_rel(path, out)
    except asm.AsmError as e:
        sys.exit("%s: %s" % (path, e))
    print("%s -> %s: %d instructions, built in %.2f s, %d bytes" % (path, exe, n, secs, size))
    if "--measure" in args:
        proc, inside = measure(exe, int(args[args.index("--measure") + 1]))
        print("one process: %.1f ms; %s" % (proc * 1e3, inside))


if __name__ == "__main__":
    main(sys.argv)
