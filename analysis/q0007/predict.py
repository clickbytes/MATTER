#!/usr/bin/env python3
"""Q-0007: the prediction, written before the case is run. It writes analysis/q0007/manifest.json.

The reference is a direct enumeration of four worlds, a step and three observations; it imports nothing from the encoder.
"""
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WORLDS = [(x0, v) for v in (1, 2) for x0 in (0, 1)]       # position and speed at time 0
DT = 3                                                     # the step: net force 0, so x moves by v * dt and v is unchanged


def say(values):
    values = sorted(set(values))
    if not values:
        return "CONTRADICTION"
    return ("EXACT:" if len(values) == 1 else "UNKNOWN:") + ",".join(str(x) for x in values)


def run(seq):
    worlds, clock = list(WORLDS), 0
    for op in seq:
        if op == "S":
            clock = 1
            continue
        now = lambda w: w[0] + DT * w[1] if clock else w[0]      # position now
        keep = {"A": lambda w: w[1] == 2, "B": lambda w: now(w) == 6, "D": lambda w: now(w) == 0}[op]
        worlds = [w for w in worlds if keep(w)]
    x = [w[0] + DT * w[1] if clock else w[0] for w in worlds]
    return {"worlds": len(worlds), "x0": say(w[0] for w in worlds), "x": say(x), "v": say(w[1] for w in worlds),
            "clock": clock, "entities": 14 + (11 if "S" in seq else 0)}


def main():
    seqs = [list(p) for k in range(5) for p in itertools.permutations("ABDS", k)]
    table = {",".join(s) or "-": run(s) for s in seqs}
    swaps = {"obs_obs": [0, 0], "obs_step": {"A": [0, 0], "B": [0, 0], "D": [0, 0]}}
    for s in seqs:
        for i in range(len(s) - 1):
            a, b = s[i], s[i + 1]
            t = s[:i] + [b, a] + s[i + 2:]
            same = run(s) == run(t)
            if "S" not in (a, b):
                swaps["obs_obs"][0] += 1
                swaps["obs_obs"][1] += same
            else:
                o = a if b == "S" else b
                swaps["obs_step"][o][0] += 1
                swaps["obs_step"][o][1] += (not same)
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-E, a step and an observation", "question": "Q-0007",
        "frozen": "2026-12-06, before any result of this case was obtained",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": 32, "labels_per_entity": 4, "registers": 16},
        "driver": "analysis/q0002/tuple_driver.c, unchanged; the routines of analysis/q0004/run.py (add, multiply, equal), unchanged",
        "system": "a particle on a line, mass 1, net force 0 (balanced friction), time step dt = 3 in unit steps of the declared integrator: the position moves by v * dt and the speed is unchanged. Four worlds for the state at time 0: position x0 in {0, 1} and speed v in {1, 2}; so the position after the step is x0 + 3 v in {3, 6, 4, 7}. The regression case x0 = 0, v = 2 gives 6.",
        "operations": {"S": "the step: the core computes x0 + 3v for each world (multiply v by dt, add x0) and records on the root that a step has happened",
                       "A": "observe: the speed is 2", "B": "observe: the position now is 6", "D": "observe: the position now is 0"},
        "now": "an observation of the position is about the position now: at time 0 before a step, after a step at the time of the step",
        "encoding": {
            "entities": "1 token; 2..7 a ruler of six entities (the number k is the k-th, a chain of k); 8 the root R; 9, 10 the speed nodes (label 0 speed 1, label 1 speed 2 of R); 11..14 the worlds in the order (x0, v) = (0,1), (1,1), (0,2), (1,2), each under its speed node at label x0; after a step 11 more entities, the products v * 3 (3 and 6) and the sums x0 + 3 v (0, 1, 0, 1 new entities)",
            "world": "label 0 points to the position at time 0 (a number in the ruler, or null for zero), label 1 to the speed, label 2, after a step, to the position after the step, a chain of that length",
            "root": "label 3 is set to the token by a step, and it is the clock",
            "observation": "for each world, read the quantity, compare its chain with the number observed by the equality routine of the core, and if they differ cut the link of the world from its speed node; reading the position takes label 0 before a step and label 2 after one",
            "reading": "by the host from the final table: the worlds are the paths from the root; x0, x and v by the length of a chain; clock by label 3 of the root"},
        "sequences": "all 65 ordered selections without repetition of A, B, D and S, from the empty one to the 24 of length four; each is one run",
        "expected": table,
        "swaps": {"meaning": "for every adjacent pair of every one of the 65 sequences, the sequence with the two swapped: [pairs, how many gave the same result for obs_obs, and how many gave a different result for obs_step]",
                  **swaps},
        "not_predicted": "the instructions executed; they are reported and not compared",
        "not_tested": ["a conflict between two observations that disagree and neither is a contradiction of the model", "an atomic commit of several observations as one", "a step with a force other than zero or a mass other than 1", "a step that is not applied to every world"],
        "seed": "none"}
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1)
        f.write("\n")
    print(len(table), swaps)
    for k in ("-", "S", "A,S,B", "S,B", "B,S", "B", "A,B,S", "D,S", "S,D", "S,A,B,D"):
        print(k, table[k])


if __name__ == "__main__":
    main()
