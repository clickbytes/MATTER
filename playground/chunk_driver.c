/* Driver that runs a program on the C backend of the pinned core starting from a given state, and prints the final state with a hex copy of it.
 * Uses only the public API of the core (rel_vm.h) and sets only fields of RelState that the core itself writes: regs, entity_count, relations.
 * Input, one run per line:  NAME PROGRAMHEX STATEHEX   (STATEHEX is "-" for the empty state)
 * State bytes, little endian u32: 16 registers, entity_count, 32 x 4 relations.
 * Output, one JSON line per run. */
#include "rel_vm.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BUDGET 100000u
#define STATE_WORDS (REL_REGISTER_COUNT + 1 + REL_ENTITY_LIMIT * REL_LABEL_COUNT)

static int hv(int c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1; }

static size_t unhex(const char *h, uint8_t *out) {
    size_t n = strlen(h) / 2;
    for (size_t i = 0; i < n; ++i) out[i] = (uint8_t)(hv(h[2 * i]) * 16 + hv(h[2 * i + 1]));
    return n;
}

static uint32_t rd(const uint8_t *p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }

int main(void) {
    static char line[1 << 21];
    while (fgets(line, sizeof line, stdin)) {
        char *name = strtok(line, " \t\r\n"), *ph = strtok(NULL, " \t\r\n"), *sh = strtok(NULL, " \t\r\n");
        if (!name || !ph) continue;
        uint8_t *bytes = malloc(strlen(ph) / 2 + 1);
        size_t n = unhex(ph, bytes);
        RelProgram prog;
        RelLoadError err;
        if (!rel_decode(bytes, n, &prog, &err)) {
            printf("{\"name\":\"%s\",\"loaded\":false,\"instruction\":%d,\"field\":\"%s\",\"reason\":\"%s\"}\n", name, (int)err.instruction, err.field, err.reason);
            free(bytes);
            continue;
        }
        RelState s;
        rel_state_init(&s, BUDGET);
        if (sh && strcmp(sh, "-")) {
            uint8_t st[STATE_WORDS * 4];
            if (unhex(sh, st) != sizeof st) { printf("{\"name\":\"%s\",\"loaded\":false,\"reason\":\"state of the wrong size\"}\n", name); free(bytes); rel_program_free(&prog); continue; }
            for (unsigned i = 0; i < REL_REGISTER_COUNT; ++i) s.regs[i] = rd(st + 4 * i);
            s.entity_count = rd(st + 4 * REL_REGISTER_COUNT);
            for (unsigned e = 0; e < REL_ENTITY_LIMIT; ++e)
                for (unsigned l = 0; l < REL_LABEL_COUNT; ++l) s.relations[e][l] = rd(st + 4 * (REL_REGISTER_COUNT + 1 + e * REL_LABEL_COUNT + l));
        }
        while (s.status == REL_RUNNING) rel_step_c(&s, &prog);
        printf("{\"name\":\"%s\",\"loaded\":true,\"status\":%u,\"error\":%u,\"executed\":%llu,\"entity_count\":%u,\"regs\":[", name, s.status, s.error,
               (unsigned long long)s.executed, s.entity_count);
        for (unsigned i = 0; i < REL_REGISTER_COUNT; ++i) printf("%s%u", i ? "," : "", s.regs[i]);
        printf("],\"relations\":[");
        for (unsigned e = 0; e < s.entity_count; ++e) {
            printf("%s[", e ? "," : "");
            for (unsigned l = 0; l < REL_LABEL_COUNT; ++l) printf("%s%u", l ? "," : "", s.relations[e][l]);
            printf("]");
        }
        printf("]}\n");
        rel_program_free(&prog);
        free(bytes);
    }
    return 0;
}
