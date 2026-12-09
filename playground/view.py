"""Draw the final relation table as a tree (text) or as a mermaid graph. Entities are numbered from 1 as in the registers."""


def _edges(rows):
    return [(i + 1, l, t) for i, row in enumerate(rows) for l, t in enumerate(row) if t]


def text(rows):
    edges = _edges(rows)
    pointed = {t for _, _, t in edges}
    roots = [i + 1 for i in range(len(rows)) if (i + 1) not in pointed] or [1]
    out, seen = [], set()

    def walk(e, depth, via):
        out.append("%s%se%d" % ("  " * depth, ("[%s] " % via) if via is not None else "", e))
        if e in seen:
            out[-1] += "  (again)"
            return
        seen.add(e)
        for _, l, t in [x for x in edges if x[0] == e]:
            walk(t, depth + 1, l)

    for r in roots:
        walk(r, 0, None)
    return "\n".join(out)


def mermaid(rows):
    lines = ["flowchart LR"]
    lines += ["  e%d -->|%d| e%d" % e for e in _edges(rows)]
    return "\n".join(lines)
