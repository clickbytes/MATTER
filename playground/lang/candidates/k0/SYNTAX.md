# K0: the assembly of the core, written by hand

The machine: 16 registers r0..r15 (r0 is always null; a write to it is dropped), at most 32 entities, each with four labels 0..3 that hold an entity
or null. No numbers, no arithmetic. Six operations, one per line; `;` starts a comment; `name:` defines a jump target.

| Operation | Meaning |
| --- | --- |
| `NEW d` | make a new entity (all four labels null) and put it in register d |
| `GET d base label` | d := label `label` of the entity in `base`; null if `base` holds null |
| `SET base label target` | label `label` of the entity in `base` := the entity in `target` (fails if `base` holds null) |
| `COPY d source` | d := source |
| `JEQ left right target` | jump to `target` if the two registers hold the same entity (or both null) |
| `HALT` | stop |

Macros: `JMP target` (always jump), `CHAIN d n` and `CONST d n` (a chain of n entities, a number; rarely needed).

An atom is an entity you make once with NEW and keep in a register; two things are "the same atom" when JEQ says so. To test "is null": `JEQ rX r0 target`.
There is no "jump if different": jump over. A flag is an output: make a result entity and SET one of its labels to any non-null entity to raise the flag.

**Outputs.** Declare each flag with a directive comment: `;! out NAME rN LABEL` (the flag is raised when label LABEL of the entity in rN is not null),
or `;! out NAME rN` (raised when rN is not null at the end). One result entity carries four flags.

## A worked example

Data: x -> a (field 0), y has no field 0. Flags: `x_has` when x's field 0 is not null, `y_has` likewise.

```
;! out x_has r5 0
;! out y_has r5 1
NEW r1            ; a
NEW r2            ; x
SET r2 0 r1       ; x.0 = a
NEW r3            ; y
NEW r5            ; the result entity
NEW r6            ; a token used to raise flags
GET r7 r2 0
JEQ r7 r0 skip1   ; null: do not raise
SET r5 0 r6
skip1:
GET r7 r3 0
JEQ r7 r0 skip2
SET r5 1 r6
skip2:
HALT
```
