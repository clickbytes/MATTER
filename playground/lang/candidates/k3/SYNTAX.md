# K3: declarative. A program is data (atoms and nodes with named fields) plus queries (flags). No loops, no jumps.

You declare the data, then say when each flag is raised. The compiler builds the data on the core and writes the reads that decide each flag.
Source file: `.k3`. A line is one statement. `#` starts a comment. Names are letters, digits and `_` (not starting with a digit). Case matters.

## Data

```
atom A B C           # atoms: entities with no fields, told apart only by identity
node N f=V g=W       # a node; each field f is set to the declared name V (atom or node)
node M               # a node with no fields (every field of it reads null)
```
- A node has at most four fields. Field names are yours (`d0`, `next`, `value` ...); you never write a label number.
- V may be declared later in the file and may point back (cycles are fine). A field you do not list is null.
- Names of atoms and nodes share one namespace. A name that no flag reads, directly or through fields, is not built.

## Paths and tests (what a flag is made of)

A path is `X` or `X.f` or `X.f.g.h`: start at the declared name X, read field f of it, then field g of that, and so on.
Reading a field of null gives null, so a path through a missing field is simply null (no error). Fields must be spelled as in some `node` line.

| Test | True when |
| --- | --- |
| `null(P)` | the path P is null |
| `set(P)` | the path P is not null |
| `same(P, Q)` | P and Q are both not null and are the very same entity (two nulls are NOT the same; write `not same(P, Q)` for "differ") |
| `reach(P, Q, via f g)` | Q can be reached from P by one or more steps, each step reading one of the fields f, g (one to three fields; a cycle is fine) |
| `reach0(P, Q, via f g)` | the same, and also true when P is Q (zero steps) |
| `meet(P, Q, via f g)` | some entity is reachable by zero or more steps from P and also from Q (so also if one reaches the other) |

P and Q in the three walks are paths too (`reach(k.about, k.by.on, via in)`). If P or Q is null the walk is false. A field in `via` that no node
has is allowed (it reads null everywhere), so `via d0 d1 d2` is always fine.

Combine tests with `not`, `and`, `or` and parentheses. `not` binds tighter than `and`, `and` tighter than `or`.

## Flags and helpers

```
flag NAME = EXPRESSION     # an output: NAME is raised when the expression is true
let  NAME = EXPRESSION     # a helper, not an output; same rules
```
A bare name in an expression, e.g. `flag x = not h and set(a.f)`, means a flag or helper defined on an EARLIER line. Every flag you list is an output.

## Repetition (text templates, nothing else)

- `for X in a b c : <statement>` writes the statement once per item; `$X` in it is replaced by the item, also inside names (`flag on_$X = ...`).
  X is ONE letter. Loops nest: `for V in a b : for C in x y : flag $V_on_$C = reach($V, $C, via d0)`. Items are plain words.
- `any(X in a b c : condition)` is `or` of the condition over the items; `every(X in a b c : condition)` is `and`. Use `$X` in the condition.

## Limits (the compiler refuses with a message naming the line)

- A run holds 32 entities: every built atom and node, plus a few the compiler adds (about 2 to 5). More is refused; there are no chunks.
- Fields get labels 0..3 automatically; with any reach/reach0/meet in the program only three labels exist (the fourth is the visited mark). The compiler
  refuses when it cannot keep apart: the fields of one node; the fields a walk follows from the others; a field read on a node that does not hold it
  from the fields that node holds. Keep to few distinct field names when you use walks.
- About 15 registers: about eight names read by flags at once is comfortable; more are kept in a directory (at most 16 names and 16 flags+lets then).
- Everything is read on the core at run time: a walk costs about 50 instructions of text and several per step; a path step is one instruction.

## Worked example (a dependence graph with a cycle)

```
# which packages need the library LIBC, do two packages share something, is there a loop
atom LIBC LIBM
node app dep=ui alt=core
node ui dep=LIBM
node core dep=base
node base dep=LIBC alt=core       # core -> base -> core is a cycle
node tool                         # depends on nothing
flag app_needs_libc = reach(app, LIBC, via dep alt)
flag ui_needs_libc = reach(ui, LIBC, via dep alt)
flag tool_needs_libc = reach(tool, LIBC, via dep alt)
flag app_ui_share = meet(app, ui, via dep alt)
flag tool_ui_share = meet(tool, ui, via dep alt)
flag base_in_loop = reach(base, base, via dep alt)
flag ui_uses_libm = same(ui.dep, LIBM)
flag tool_is_leaf = null(tool.dep) and null(tool.alt)
for N in app ui core : flag $N_has_alt = set($N.alt)
```
Raised by this program, and only these: `app_needs_libc`, `app_ui_share`, `base_in_loop`, `ui_uses_libm`, `tool_is_leaf`, `app_has_alt`.
