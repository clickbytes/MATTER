# K1: names and schemas over the assembly

The machine: at most 32 entities per run, each with four labels 0..3 that hold an entity or null. No numbers. K1 is the assembly with names:
variables instead of registers, field names instead of label numbers, named atoms, named flags. Control flow is plain: labels, `goto`, `if a == b goto`.
One statement per line. `#` starts a comment. Names are letters, digits and `_`, not starting with a digit. Reserved: schema atom let drop new null out raise goto if halt.

## Statements (these are all of them)

| Statement | Meaning |
| --- | --- |
| `schema node { d0, d1, d2, parent }` | names the labels of a kind of entity: the 1st name is label 0, the 2nd label 1, ... at most 4 names; `_` skips a label |
| `atom A, B, C` | each name is a new entity with no fields (a value compared by identity) |
| `let x = new` | declare x as a new entity |
| `let x = null` / `let x = y` | declare x as null / as the same entity as y |
| `let x = y.f` | declare x as field f of the entity y (null if y is null, or has no f) |
| `x = new`, `x = null`, `x = y`, `x = y.f` | the same, for a variable that is already declared |
| `x.f = y` / `x.f = null` | set field f of the entity x to y / to null (x must not be null at run time: the run fails) |
| `drop x, y` | x and y are not used after this point (the name is free again; using it later is a compile error) |
| `NAME:` | a label (alone on its line) |
| `goto NAME` | jump |
| `if a == b goto NAME` | jump when a and b are the same entity; `b` may be `null` (`if a == null goto L` is the null test) |
| `out f1, f2` | declare flags (outputs), any number of times, any line |
| `raise f1` | raise a declared flag; a flag never raised is false |
| `halt` | stop here (the program also stops at its last line) |

Operands of `if` are variables or `null`: a field is first read into a variable (`let v = x.f`). There is no "if different": jump over (see the example).
A field name is global: `f` has one label in the whole program. Two schemas may both name `next`, but at the same position. A raw label `x.2` also works.

## What the compiler does for you, and its limits

- Registers: r1..r15 are given to variables by the compiler from the live ranges of the whole program (loops included). A variable stays alive from its
  first set to its last read, also across a backward jump. `drop` is checked: a dropped name that a loop reads again is an error.
- A variable must be given a value on every path before it is read ("may be read before it is set" is an error): put `let x = null` before a loop.
- A name declared with `let` once is one variable for the whole program text; declare it once (in a loop, before or at its first line, not twice).
- Flags: 4 flags per result entity, made at the start and held in registers to the end (n flags cost ceil(n/4) registers). `raise` is one instruction.
- Entities: every `new` and `atom` is counted at compile time, with the result entities; more than 32 is refused. `new` and `atom` inside a loop are refused
  (the count would be unknown): build the data first, then loop. No deallocation: a `drop` frees a register, not an entity.
- More live variables at one point than registers is refused and names them: reorder, drop earlier, or keep a graph in the core and one cursor in a register.
- No procedures, no loops by keyword, no arithmetic. A loop is a label and a backward `goto`. A visited mark is a label of the entity you keep free for it
  (for instance a schema field `parent` or `seen`: set it to a non-null entity when visited, test it with `== null`).

## A worked example: a list, a walk, two flags

Three cells linked by `next`, each with a `val`. Flag `has_gold`: some cell holds GOLD. Flag `last_gold`: the last cell holds GOLD.

```
schema cell { val, next }
atom RED, GOLD
out has_gold, last_gold
let c3 = new            # build the list from its end
c3.val = RED
let c2 = new
c2.val = GOLD
c2.next = c3
drop c3
let c1 = new
c1.val = RED
c1.next = c2
drop c2
let cur = c1            # the cursor
drop c1
walk:
let v = cur.val
if v == GOLD goto hit
step:
let nx = cur.next
if nx == null goto last
cur = nx
goto walk
hit:
raise has_gold
goto step
last:
if v == GOLD goto islast
goto end                # no "if different": jump to a label that leaves
islast:
raise last_gold
end:
```

Result: `has_gold` is raised, `last_gold` is not. Cost: one instruction per statement, except `drop`, labels, `out` and `schema` (none), `atom A, B` (one
per name), the result entity (one NEW at the start), the final HALT, and a `x = y` that the compiler can leave out by giving x and y one register.
