/* Driver for Q-0002. Uses only the public API of the pinned core (rel_vm.h): loads each program with
 * rel_decode, runs it to a stop with rel_step_c and with rel_step_asm on separate copies of the state, and
 * prints the two final states. It adds no instruction and changes no state between the first step and the last.
 *
 * Input, one program per line:  NAME HEX   (HEX is the bytes of a REL1 program, two digits per byte)
 * Output, one JSON object per line. */
#include "rel_vm.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BUDGET 100000u

static int hexval(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static void run(RelState *s, const RelProgram *p, int (*step)(RelState *, const RelProgram *)) {
    rel_state_init(s, BUDGET);
    while (s->status == REL_RUNNING) step(s, p);
}

static void print_state(const RelState *s) {
    printf("{\"pc\":%u,\"status\":%u,\"error\":%u,\"attempts\":%llu,\"executed\":%llu,\"cost_steps\":%llu,"
           "\"searches\":%llu,\"allocations\":%llu,\"relation_writes\":%llu,\"entity_count\":%u,\"regs\":[",
           s->pc, s->status, s->error, (unsigned long long)s->attempts, (unsigned long long)s->executed,
           (unsigned long long)s->cost_steps, (unsigned long long)s->searches,
           (unsigned long long)s->allocations, (unsigned long long)s->relation_writes, s->entity_count);
    for (unsigned i = 0; i < REL_REGISTER_COUNT; ++i) printf("%s%u", i ? "," : "", s->regs[i]);
    printf("],\"relations\":[");
    for (unsigned e = 0; e < s->entity_count; ++e) {
        printf("%s[", e ? "," : "");
        for (unsigned l = 0; l < REL_LABEL_COUNT; ++l) printf("%s%u", l ? "," : "", s->relations[e][l]);
        printf("]");
    }
    printf("]}");
}

int main(void) {
    static char line[1 << 20];
    while (fgets(line, sizeof line, stdin)) {
        char *name = strtok(line, " \t\r\n");
        char *hex = strtok(NULL, " \t\r\n");
        if (!name || !hex) continue;
        size_t n = strlen(hex) / 2;
        uint8_t *bytes = malloc(n ? n : 1);
        for (size_t i = 0; i < n; ++i) bytes[i] = (uint8_t)(hexval(hex[2 * i]) * 16 + hexval(hex[2 * i + 1]));
        RelProgram prog;
        RelLoadError err;
        if (!rel_decode(bytes, n, &prog, &err)) {
            printf("{\"name\":\"%s\",\"loaded\":false,\"instruction\":%d,\"field\":\"%s\",\"reason\":\"%s\"}\n",
                   name, (int)err.instruction, err.field, err.reason);
            free(bytes);
            continue;
        }
        RelState c, a;
        run(&c, &prog, rel_step_c);
        run(&a, &prog, rel_step_asm);
        const char *field = NULL;
        int equal = rel_state_equal(&c, &a, &field);
        printf("{\"name\":\"%s\",\"loaded\":true,\"instructions\":%u,\"backends_equal\":%s,\"c\":", name, prog.count,
               equal ? "true" : "false");
        print_state(&c);
        printf(",\"asm\":");
        print_state(&a);
        printf("}\n");
        rel_program_free(&prog);
        free(bytes);
    }
    return 0;
}
