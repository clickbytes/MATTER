# K4: a Python library of generators

A program is a Python source text that defines `def program(b):`. The builder `b` emits core instructions; Python is only the macro language
(host `for` loops, lists, dicts, f-strings, functions you define) and every emitted line is counted as host work. **Python never computes an answer:**
a flag is raised by emitted instructions that read data built in the core. No imports, no `while`, no names or attributes starting with `_`, no `try`.
A value `x` made by `b` is a handle to a core register; `if x:` and `x == y` are errors (use `b.if_*`). `None` stands for null wherever a value is expected.

The machine: 15 usable registers (r0 is null), at most 32 entities, 4 fields per entity. Registers are given to values by live range, automatically:
a value dies after its last use (`b.free(x)` is optional); more than 15 live at once is refused. Entities made outside core loops are counted (max 32
per chunk, flags use one entity per 4 flags). Fields are named by strings; the first 4 distinct names used get labels 0..3, a fifth name is refused.

## Making data
- `x = b.new()` an entity, all fields null.  `x = b.node(value=a, next=c)` a new entity with fields set (None leaves a field null).
- `A = b.atom("YES")` an atom: made once, the same value on every call, compared by identity. Atoms only at top level (not in a block). `b.atoms("A","B")` gives a dict.
- `d = b.nodes("p0","p1")` a dict name -> new entity.  `b.set(x, "next", y)` sets a field (`y` None clears it; `x` must hold an entity at run time).
- `v = b.get(x, "f")` the field of x (null if x is null) as a new value; `b.get(x, "f", "g")` follows f then g.
- `v = b.var(x)` a changeable copy of x (null if no argument); `b.assign(v, w)` v := w; `b.get_into(v, x, "f")` v := field f of x.
- A value made inside a block (`with`) cannot be used after the block: make it before with `b.var()` and use `b.assign` inside.

## Tests (these emit the jumps; the body is indented under `with`)
```
with b.if_same(x, y):        ...      # x and y are the same entity (or both null)
with b.if_differ(x, y):      ...
with b.if_null(x):           ...      # also b.if_not_null(x)
with b.if_null(x) as c:      ...      # then
with c.otherwise():          ...      # else: directly after the block, once
b.if_null(x, then=lambda: ..., otherwise=lambda: ...)    # the same with functions
```
No "and"/"or": nest the blocks. Forgetting `with` is an error (refused at the next call).

## Loops (core loops: the program is the same size however long the data is)
- `with b.walk(head, "next") as cur:` the body runs for each cell from head along the field until null (cur is the cell; head is not changed).
- `with b.walk_pair(h1, h2, "next") as (x, y):` two lists in step until either ends; after the block x or y is null.
- `with b.loop() as L:` repeats the body until left: `L.break_()`, `L.break_if_null(v)`, `L.break_if_not_null(v)`, `L.break_if_same(x,y)`,
  `L.break_if_differ(x,y)`, `L.continue_()`; the same names exist on `b` for the innermost loop.
- `with b.reach(root, via=["d0","d1"], mark="seen") as node:` the body runs once for every entity reachable from root (root included, cycles end)
  along those fields; `node` is the entity; `b.skip_children()` inside does not go below it. Reach writes the field `mark` on every entity it enters (use a name
  no data uses; it counts as one of the 4 fields) and wipes the marks afterwards, so it can be used again; `clear=False` skips the wipe (about half the work).
  At most 3 `via` fields. The reached atoms are entered too (compare `node` with them). `node` must not be changed in the body.
- Python `for` is not a core loop: it writes the body out once per item. Use it for a fixed number of items (6 positions, a dict of names); use `with` loops for data.

## Answers
- `b.out("a_flag", "other")` declares flags (any number, before use). `b.raise_flag("a_flag")` sets one; a flag never raised is false.
- `raise_flag` is accepted only under a core test: inside a `b.if_*` block whose operand came from `b.get` / a walk / a reach, inside a `walk`/`reach`
  body, or after a loop that broke on such a value. Otherwise the program is refused. (Not enforced: a test like `b.if_same(v, v)` on a read value is
  accepted, and a Python `if` on host data can choose which raise_flag lines exist. Doing either makes the program wrong in review.)
- "A is set and B is not": nest tests. "Exactly one of": keep a `b.var()` that you `b.assign` the first time, and test it before assigning (if_not_null: a second one).
- `b.cut(keep=[x, A])` (top level only) ends a chunk: the host keeps only what the listed values and the flags reach, renumbers it, and the next chunk
  starts there; any other value used later is refused. A chunk holds at most 32 entities (the carried ones count at run time).

## Worked example (not a task): who is under the ceo, and is a to-do list done
```python
def program(b):
    DONE, OPEN = b.atom("DONE"), b.atom("OPEN")
    ceo = b.new()
    cy = b.node(boss=ceo)
    ann = b.node(boss=cy)
    b.set(ceo, "boss", ann)                         # ann -> cy -> ceo -> ann: a cycle
    bob = b.node(boss=b.new())                      # bob's chain never meets ceo
    t3 = b.node(state=DONE)
    t2 = b.node(state=DONE, next=t3)
    t1 = b.node(state=OPEN, next=t2)
    b.out("under_ceo_ann", "under_ceo_bob", "has_done", "t2_all_done")

    for name, who in (("ann", ann), ("bob", bob)):  # a host loop: the code below is emitted twice
        with b.reach(who, via=["boss"], mark="seen") as node:
            with b.if_same(node, ceo):
                b.raise_flag("under_ceo_" + name)

    with b.walk(t1, "next") as t:                   # a core loop over the list
        with b.if_same(b.get(t, "state"), DONE):
            b.raise_flag("has_done")

    open_found = b.var()                            # null until an OPEN cell is seen
    with b.walk(t2, "next") as t:
        with b.if_same(b.get(t, "state"), OPEN):
            b.assign(open_found, t)
    with b.if_null(open_found):
        b.raise_flag("t2_all_done")
```
Result: `has_done`, `t2_all_done`, `under_ceo_ann` are true; `under_ceo_bob` is false.
Errors name the source line: `line 16: ...`; `b.free`, `b.fields("a","b")` (fix label numbers) and `b.get_into` are optional helpers.
