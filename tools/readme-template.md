# MATTER

This is a research compendium. What the project knows is held in records, one file each: claims with their evidence and status, open questions with what would close them, decisions, sources with how far each was read, and outstanding work. Evidence is append-only; a claim changes status and is never reworded to earn one; a wrong claim stays, marked as refuted. Every statement below the title is either a fixed description of this form or computed from those records.

## What the project proposes

<!-- statement -->

The full formulation, with what is assumed and what would refute it, is in [`HYPOTHESIS.md`](HYPOTHESIS.md).

## State

<!-- state -->

## What is happening now

<!-- now -->

## What has been overturned

<!-- overturned -->

## What stands

<!-- standing -->

## What is open, and who has to move it

<!-- open -->

## Recent versions

<!-- versions -->

## What to read

| File | What it is |
| --- | --- |
| [`HYPOTHESIS.md`](HYPOTHESIS.md) | the current formulation |
| [`build/BRIEF.md`](build/BRIEF.md) | the whole state on one page, leading with what was overturned. Start here to review or to resume |
| [`build/paper.md`](build/paper.md) | the paper, assembled from `manuscript/` and the records |
| [`claims/`](claims/README.md) | every claim with its type, status and evidence |
| [`OPEN_QUESTIONS.md`](OPEN_QUESTIONS.md) | where the thinking forks, and what would close each fork |
| [`TODO.md`](TODO.md) | outstanding work |
| [`VERSIONS.md`](VERSIONS.md) | every released version, with its iteration and decision |
| [`CHANGELOG.md`](CHANGELOG.md) | what changed by version, and which way each change cut |

<!-- related:start · generated from the relations registry of clickbytes/clickbytes; do not edit -->
## Related projects

Projects of the same lab that this one continues, uses or is used by. The list is generated from [`relations.toml`](https://github.com/clickbytes/clickbytes/blob/main/relations.toml); the terms are in the [glossary](https://github.com/clickbytes/clickbytes/blob/main/GLOSSARY.md).

| Project | Relation | What it means here |
|---|---|---|
| [REL (NOVA)](https://github.com/clickbytes/NOVA) | depends on | Uses NOVA's bounded relational machine as a pinned submodule (vendor/NOVA) and does not test it. |
| [NOVA-X](https://github.com/clickbytes/NOVA-X) | sibling of | A division of responsibility: MATTER holds contextual physical representations, NOVA-X the cheaper execution. |

<!-- related:end -->

## Reproducing the numbers

Each number is produced by a command listed in the [analysis guide](analysis/README.md). `python research.py context ID` prints one record and what it rests on; `python research.py check ID` runs the tests a claim names as its evidence.

```sh
python init.py              # once per clone: installs the commit gate and validates
python build.py --check     # before a commit
python build.py --test      # before a version
```

Nothing needs installing: the framework runs on the Python standard library. Anyone, human or agent, who changes anything here reads [`AGENTS.md`](AGENTS.md) first. The reasons for the rules are in [`docs/FRAMEWORK.md`](docs/FRAMEWORK.md).

## Citing

[`CITATION.cff`](CITATION.cff). Cite the tag you read, not the branch.

## Licence

Public domain. Everything written for this project (text, data and code) is dedicated to the public domain under [CC0 1.0](LICENSE): no rights are claimed, and anyone may copy, change and use it for any purpose without asking. Third-party material keeps its own licence; it is listed in [`CREDITS.md`](CREDITS.md) and marked file by file in [`REUSE.toml`](REUSE.toml).

If you think I deserve a contribution, please put my name somewhere in credits list. That should warm my heart <3

## MATTER domain research

The programme studies contextual relational computation and information-preserving representations of matter. It uses NOVA as a pinned computational dependency, not as proof of the physical hypotheses. No UI is in scope. Read [the draft formulation](docs/DRAFT_HYPOTHESIS.md), [research plan](docs/RESEARCH_PLAN.md), [candidate semantics](docs/SEMANTICS.md), [benchmark protocol](docs/BENCHMARK_PROTOCOL.md), [physics track](docs/PHYSICS.md), [roadmap](docs/ROADMAP.md), [dependency policy](docs/UPSTREAM.md) and [agent handoff](docs/AGENT_HANDOFF.md).
