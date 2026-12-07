# Agent handoff

> **Historical (2026-12-06, the first day).** The first task it names (present the formulation and falsifiers to the author) was done in 0.2.0 and D-0002. The current procedures are in `AGENTS.md` and the skills under `.claude/skills/`.

Begin with AGENTS.md, build/BRIEF.md, python research.py work, git status --short --branch. Read HYPOTHESIS.md, docs/RESEARCH_PLAN.md, SEMANTICS.md, BENCHMARK_PROTOCOL.md, ROADMAP.md, PHYSICS.md and UPSTREAM.md, then exact task records. The boilerplate is authoritative for records, branches, generated files, tests and release. This document adds domain-specific constraints only.

First task: present the proposed formulation and falsifiers to the author; do not label it adopted or confirmed. Use Q-0001 and T-0001. Once approved, record assumptions as claims, create a decision and close the iteration according to AGENTS.md. Record questions for the technical queue via research.py. Do not allocate IDs by hand except through the framework's own mechanism. Reserve IDs on the open version branch before parallel work. Each claim's status and novelty must match evidence; no invented citations or results. The author decides formulation and release unless explicit delegation is recorded.

After foundation: validate upstream submodule, run the minimal finite relation encoding benchmark using both C and ASM where applicable. Use an independent oracle. Precommit prediction, expected outcomes, input manifest and limits. If no native capacity, preserve the counterexample; a Python reference is permitted but never scored as native execution. Keep physical laws in definitions or data, not privileged domain opcodes. Clearly separate a native fixed-core result from a host solver.

Repository structure: retain research-boilerplate unchanged where possible. Domain specs in docs/; reference models in reference/; candidate core libraries and compiler in rel_ctx/ only when implemented; test manifests in benchmarks/; reproducible calculations and results in analysis/; independent tests in tests/; source provenance in data/inputs.tsv and sources/. Do not create empty folder trees. No UI, visualisation, renderer, or expensive solver now.

## Required iteration report

MATTER / iteration ID / UTC date / version and commit or artifact hash
- Question and preregistered prediction; domain and data versions.
- Actual commands, environment, seed, hashes, independent oracle.
- Results with denominators/units, exact/approximate bounds, uncertainty.
- What works; what fails; remaining gaps and smallest counterexample.
- Native REL versus host computations; complete costs and resource failures.
- Status, claim and decision IDs, direction for/against/neutral.
- Implementation and independent validation against adopted gates separately; if not adopted, report unassessed counts, not invented percentages.
- One next concrete question, artifacts, reproduction.

Never treat a pretty graph or compression as evidence for physical truth. Never treat missing values as zeros. If a method fails, preserve it and explain why. Use English in repository, Polish in conversation where requested. Read AGENTS.md before touching files. Run python build.py, python build.py --check and python build.py --test; verify remote ref before claiming publication. No hand editing of generated views. Use one version branch and merge commit only after author approval. No manual version tag.
