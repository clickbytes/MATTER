# Analysis guide

How a reader reproduces each number. Every calculation the records or the manuscript quote has a row here: the claim, the script, its inputs, the command and what a run verifies. For a new or revised calculation, update its row in the same change.

## Rules for a calculation

- **Every random computation takes an explicit seed**, written in the script and in the iteration's method.
- **A table is written by its script and never typed.** A test regenerates it and compares it with the saved file; where a second implementation can check the result, it checks the newly generated table, not the saved one.
- **A figure that displays data is generated from the data**, not drawn.
- **An input records where it came from**: its source, its version or access date, and a checksum. Inputs that are not committed are listed in [`data/inputs.tsv`](../data/inputs.tsv).
- **A number is quoted with its denominator, its unit and its date.** A number with a time in it names what the time was.
- **Examples and self-tests are labelled as such**, and a missing input is named, not worked around.

## Guide

One table row per calculation, with these columns: the claim, the script, its inputs, the command, and what a run verifies.

| Claim | Script | Inputs | Command | What a run verifies |
| --- | --- | --- | --- | --- |
| C-0003, C-0004, C-0005, C-0006 | [`analysis/q0002/run.py`](q0002/run.py), with the driver [`tuple_driver.c`](q0002/tuple_driver.c) | the frozen case [`manifest.json`](q0002/manifest.json); the core at the pinned revision (`vendor/NOVA`, see [`data/inputs.tsv`](../data/inputs.tsv)); no seed | `python3 analysis/q0002/run.py` on Linux x86-64 with `gcc`; writes [`results/q0002.json`](results/q0002.json) | every expected value of the manifest against the final state of the core, run with its C and its assembly executor. `tests/test_q0002.py` regenerates the file, compares it with the saved one, and sees a broken encoder fail |
| C-0007, C-0008, C-0009 | [`analysis/q0012/run.py`](q0012/run.py), using the driver of q0002 | the frozen case [`manifest.json`](q0012/manifest.json); the core at the pinned revision (`vendor/NOVA`, see [`data/inputs.tsv`](../data/inputs.tsv)); no seed | `python3 analysis/q0012/run.py` on Linux x86-64 with `gcc`; writes [`results/q0012.json`](results/q0012.json) | every expected value of the manifest against the final state of the core, for the marker and the tree encodings, with the lookups run on the core. `tests/test_q0012.py` regenerates the file and sees a marker with no marker, and a tree with swapped labels, fail |
| C-0010, C-0011, C-0012 | [`analysis/q0005/run.py`](q0005/run.py), using the driver of q0002 | the frozen case [`manifest.json`](q0005/manifest.json); the core at the pinned revision (`vendor/NOVA`, see [`data/inputs.tsv`](../data/inputs.tsv)); no seed | `python3 analysis/q0005/run.py` on Linux x86-64 with `gcc`; writes [`results/q0005.json`](results/q0005.json) | the classification of six queries in 120 states (every prefix of every order of four observations) against a direct enumeration, and the cost of the whole run. `tests/test_q0005.py` regenerates the file and sees a reading of empty as zero, and a cut that cuts too little, fail |
| C-0013, C-0014, C-0015 | [`analysis/q0004/run.py`](q0004/run.py), using the driver of q0002 | the frozen case [`manifest.json`](q0004/manifest.json), written by [`predict.py`](q0004/predict.py); the core at the pinned revision (`vendor/NOVA`, see [`data/inputs.tsv`](../data/inputs.tsv)); no seed | `python3 analysis/q0004/run.py` on Linux x86-64 with `gcc`; writes [`results/q0004.json`](results/q0004.json) | the status, instructions, entities and value of each of 2,212 runs of the arithmetic against the manifest. `tests/test_q0004.py` regenerates the file and sees a product that loses an entity, and an order the wrong way round, fail |
| C-0016, C-0017, C-0018 | [`analysis/q0007/run.py`](q0007/run.py), using the driver of q0002 and the routines of q0004 | the frozen case [`manifest.json`](q0007/manifest.json), written by [`predict.py`](q0007/predict.py); the core at the pinned revision (`vendor/NOVA`, see [`data/inputs.tsv`](../data/inputs.tsv)); no seed | `python3 analysis/q0007/run.py` on Linux x86-64 with `gcc`; writes [`results/q0007.json`](results/q0007.json) | the worlds, readings, clock and entities of each of 65 sequences of a step and three observations against the manifest, run with the first encoding (reported as observed) and the second (compared). `tests/test_q0007.py` regenerates the file and sees an observation that ignores the clock, and a step with no clock, fail |
| C-0025, C-0026, C-0027 | [`analysis/q0006/run.py`](q0006/run.py), using the driver of q0002 and the routines of q0004 | the frozen case [`manifest.json`](q0006/manifest.json), written by [`predict.py`](q0006/predict.py); the core at the pinned revision (`vendor/NOVA`, see [`data/inputs.tsv`](../data/inputs.tsv)); no seed | `python3 analysis/q0006/run.py` on Linux x86-64 with `gcc`; writes [`results/q0006.json`](results/q0006.json) | the outcome of each of 21 quantity cases (sums, comparisons, divisions) against the manifest. `tests/test_q0006.py` regenerates the file and sees a missing dimension check and a defaulted missing frame fail |


## Simulations

A simulation lives in `simulations/<model>/` with a README that states the question it answers, its parameters, the command and the check. Report what the model shows and how sensitive that is to its parameters separately from empirical support: a simulation changes the status of no observation.
