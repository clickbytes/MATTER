# K2: a structured language for the core (one page)

The machine: entities with four labels, 15 usable registers, at most 32 entities, no numbers. K2 gives names to all of it. A program is
free-form text (line breaks do not matter); `#` starts a comment; `,` and `;` between statements are ignored. File extension `.k2`.

## Data: atoms, nodes, fields
```
atom F, G                        # atoms: entities with no fields, compared by identity. Atoms are separated by commas.
node s1 { d0: F, d1: G }         # a node and its fields:  field: value   (value = a node, an atom, a variable, or null)
node s2 { d0: s1 }   node s3 { } # fields not listed are null; "node s3" alone also works
```
- A run of consecutive `atom`/`node` lines is ONE group: inside it a node may name any node of the group, also one declared later, so
  cycles and self-references are fine (`node a { d0: b }  node b { d0: a }`). The compiler builds it in an order that keeps few registers busy.
- A node or atom is a variable of that name from then on. Names may not repeat in one block.
- Field names are free words (`value`, `next`, `search`...). The core has FOUR labels, so a program may use at most four different field names
  (the 5th is refused). `d0 d1 d2 d3` are fixed to labels 0..3; other names get the free labels in order of first appearance.
  Optional `fields a, b` gives them the lowest labels first.

## Variables and statements (an entity is never copied: variables hold the same entity)
```
x = new          # a fresh entity           x = null      x = y         x = y.f        x = y.f.g   (null in the middle gives null)
x.f = y          # set a field              x.f = null    x.f.g = y     (the first part is read, the last is set; x.f must not be null)
```
- The first `x = ...` creates the variable `x` in the current block `{ }`; later ones change it. A block's variables end at its `}`.
  A variable that must be seen after an `if` or a loop must be assigned BEFORE it (`found = null`).
- Registers are chosen by the compiler: a variable's register is reused after its last use. At most 15 variables are live at once
  (minus one per 4 flags). Naming all of 12 nodes uses 12 registers; reach a node through a field (`p = r1.next`) instead of naming it.
- At most 32 entities (atoms, nodes, `new`, one per 4 flags) are made in straight-line code. Reading a field of null gives null; `x.f = y` with x null FAILS the run.

## Tests and control (a condition compares two entities: `==` same entity, `!=` different; both may be null; `a.f`, `a.f.g` and `null` are allowed)
```
if x == y { ... } else { ... }        if x != null { ... }        else if is allowed:  } else if a == b { ... }
if c1 and not c2 or c3 { ... }        # and, or, not, ( ) ; and binds tighter than or
loop { ... break ... }                # repeats forever until break (leaves the innermost loop, also one written inside a macro)
while p != null { ... }               # any condition; the condition is read again at each turn
halt                                  # stop now
```
There is no number and no counting. A loop on a CYCLE never ends unless it breaks: use `reach` (below) when the data may have cycles.

## Flags (the outputs)
`flag stale_a, stale_b` declares names (anywhere); `raise stale_a` sets one. A flag never raised is false. Raise it only after the core read
the data that justifies it (inside an `if`); at most 16 flags.

## Macros: in-place text, no call stack
```
macro name(a, b, .f, body) { ... }   # declare before or after use; a call is  name(x, y, next, { ... })  or  name(x, y, next) { ... }
```
- A call is replaced by the body with each parameter replaced by the words of its argument; arguments are separated by commas; an argument may be
  a `{ block }` (a last block may follow the `)`). A parameter standing for a FIELD NAME is written with a dot in the header (`.f`) and used as `p.f`.
- A name the body assigns (`t = ...`) is the caller's variable of that name if the caller has one, else private to that expansion. To change
  something of the caller, pass it as a parameter. Declaring `atom`/`node`/`flag`/`macro` inside a macro is refused. A macro that calls itself is refused.

## Standard macros (written in K2, always available; `mark` is a field name that NO node reached by the walk uses, it is left null afterwards)
- `walk(start, .next, p) { ... }`   runs the block with p = start, then p.next, ... until null. Acyclic lists only. Use `break` to leave.
  Call: `walk(a0, next, c) { if c == z { raise seen_z } }` (here `next` is the field, `c` a new variable).
- `reach1(start, goal, .f0, .mark) { ... }`, `reach2(start, goal, .f0, .f1, .mark) { ... }`, `reach3(...)` with f0 f1 f2:
  runs the block when `goal` (not null) is reachable from `start` by ONE OR MORE steps along the listed fields. Cycles are fine (visited
  mark in `mark`, removed again before the block runs). Reaching the start itself needs a cycle back to it.
- `mark_reach1/2/3(start, .f0.., .mark)` marks every node reachable from start (start included) by setting its `mark` field to its parent;
  a node is marked when `n.mark != null`. `clear_reach1/2/3(start, .f0.., .mark)` removes those marks. Use two different mark fields to
  mark from two starts and ask which nodes carry both marks. Cost: about 30 instructions per node visited.

## Worked example (not a task): which boxes eventually hold what
```
atom TOOL, GEM
node box1 { d0: box2, d1: TOOL }      # d0, d1 = what a box holds; the label d2 stays free for marks
node box2 { d0: box3 }
node box3 { d0: box1 }                # a cycle: box1 -> box2 -> box3 -> box1
node box4 { d0: GEM }
node empty { }
flag box1_gem, box4_gem, box2_tool, empty_tool, box1_first_is_box2
macro holds(b, thing, fl) { reach2(b, thing, d0, d1, d2) { raise fl } }
holds(box1, GEM, box1_gem)            # false: the cycle never meets GEM
holds(box4, GEM, box4_gem)            # true
holds(box2, TOOL, box2_tool)          # true: box2 -> box3 -> box1 -> TOOL
holds(empty, TOOL, empty_tool)        # false
if box1.d0 == box2 { raise box1_first_is_box2 }     # true
```
Flags raised: box4_gem, box2_tool, box1_first_is_box2.

## Errors (LangError names the line)
Undefined variable, unknown flag, a 5th field name, too many entities, out of registers, `break` outside a loop, recursion in a macro.
