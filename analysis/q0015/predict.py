#!/usr/bin/env python3
"""Q-0015: the prediction, written before the case is run. It writes analysis/q0015/manifest.json.

One deterministic automaton over {a, b} with six states; five candidate partitions. The reference imports nothing from the encoder:
language equivalence of two states is decided by a search over pairs of states; a partition is a congruence when every block agrees on
acceptance and sends each letter into one block; the scan order for the first violation is fixed below and is the order of the encoder's loop.
"""
import json
import os
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
DELTA = {0: (1, 2), 1: (3, 5), 2: (4, 5), 3: (3, 5), 4: (4, 5), 5: (5, 5)}   # (on a, on b)
ACCEPT = {3, 4}
CANDIDATES = {
    "identity": [0, 1, 2, 3, 4, 5],
    "minimal": [0, 1, 1, 2, 2, 3],
    "start with its successors": [0, 0, 0, 1, 1, 2],
    "accepting with the sink": [0, 1, 2, 3, 3, 3],
    "one successor to the sink": [0, 1, 2, 3, 3, 1],
}


def equivalent(p, q):
    seen, queue = {(p, q)}, deque([(p, q)])
    while queue:
        x, y = queue.popleft()
        if (x in ACCEPT) != (y in ACCEPT):
            return False
        for k in (0, 1):
            nxt = (DELTA[x][k], DELTA[y][k])
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return True


def shortest_word(p, q):
    seen, queue = {(p, q)}, deque([(p, q, "")])
    while queue:
        x, y, w = queue.popleft()
        if (x in ACCEPT) != (y in ACCEPT):
            return w
        for k, ch in ((0, "a"), (1, "b")):
            nxt = (DELTA[x][k], DELTA[y][k])
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt[0], nxt[1], w + ch))
    return None


def first_violation(block):
    """The first pair i < j in one block, in the order of the loops, and what breaks: acceptance, then letter a, then letter b."""
    for i in range(6):
        for j in range(i + 1, 6):
            if block[i] != block[j]:
                continue
            if (i in ACCEPT) != (j in ACCEPT):
                return {"pair": [i, j], "breaks": "acceptance"}
            for k, ch in ((0, "a"), (1, "b")):
                if block[DELTA[i][k]] != block[DELTA[j][k]]:
                    return {"pair": [i, j], "breaks": "letter " + ch}
    return None


def reference(block):
    merged = [(i, j) for i in range(6) for j in range(i + 1, 6) if block[i] == block[j]]
    bad = [(i, j) for i, j in merged if not equivalent(i, j)]
    v = first_violation(block)
    return {"reported_lossless": v is None, "first_violation": v, "language_kept": not bad,
            "blocks": len(set(block)),
            "shortest_distinguishing_word_of_first_bad_pair": None if not bad else {"pair": list(bad[0]), "word": shortest_word(*bad[0]), "not_computed_by_the_core": True}}


def main():
    manifest = {
        "format": "matter-case-manifest/1", "case": "finite automaton, a reduction that states its loss", "question": "Q-0015",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": 32, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged",
        "automaton": {"alphabet": ["a", "b"], "delta": {str(k): list(v) for k, v in DELTA.items()}, "accepting": sorted(ACCEPT), "start": 0,
                      "classes_by_language": [[0], [1, 2], [3, 4], [5]]},
        "encoding": "a state is an entity: label 0 its successor on a, label 1 on b, label 2 its block (an entity of the candidate partition), label 3 a token if it accepts. The core scans the pairs i < j in order; for a pair in one block it compares acceptance, then the blocks of the a-successors, then of the b-successors, and stops at the first disagreement. Outcome: a marker entity; label 0 and 1 the two states of the pair; labels 2 and 3 set to a token as follows: 2 only = letter a, 3 only = letter b, both = acceptance; no label set = no violation, the candidate is reported lossless",
        "host_work": "writing the automaton, the candidate partition and the token, and reading the outcome",
        "candidates": {k: {"block_of_state": v, "expected": reference(v)} for k, v in CANDIDATES.items()},
        "claim_tested_by_the_reference": "a candidate reported lossless keeps the language; of the five candidates the core reports lossless exactly the two that keep it, and for the other three the first violation names a pair of states of different behaviour",
        "not_tested": ["a partition that merges equivalent states and still fails the congruence check (the check is sufficient, not necessary)",
                       "the loss as a word: the shortest distinguishing word is computed by the reference only", "automata of more than six states, nondeterminism, weights", "the construction of a partition: the candidate is given, not found"],
        "seed": "none"}
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    for k, c in manifest["candidates"].items():
        print(k, c["expected"])


if __name__ == "__main__":
    main()
