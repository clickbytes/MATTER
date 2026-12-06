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


## Simulations

A simulation lives in `simulations/<model>/` with a README that states the question it answers, its parameters, the command and the check. Report what the model shows and how sensitive that is to its parameters separately from empirical support: a simulation changes the status of no observation.
