# Dependency and provenance policy

- Framework: https://github.com/clickbytes/research-boilerplate/tree/46b32b1e66b7038e2e21b73ff17499fa5d5053d6 (source tree 25af9575eca5409388d7cf9ac773698286af8076; 76 files before initialization).
- NOVA: https://github.com/clickbytes/NOVA/tree/5e6eeb9bd3b2f26028be299f1eb59fb1355a8975 (v0.2.0, ASM-002). Git submodule vendor/NOVA pins exactly this commit. No modifications to upstream.
- Related projects: NICEIL, BABE, GENESIS; no automatic dependency or claim import.

NOVA reports 20,000 generated programs, 300,874 canonical state comparisons and zero divergences between C17 and x86-64 ASM in I-0008. These are upstream reported results, not MATTER reruns. Read docs/REL_VM_ASM002.md, analysis/ASM002_REPORT.md, decisions/D-0005.md and Q-0012, Q-0009, Q-0010 at the pinned revision. The bounded machine uses 16 32-bit registers, immutable R0=0, 32 entities, four relation labels, six instructions NEW GET SET COPY JEQ HALT. Each cell has one target or null. No GC, deallocation or identity reuse. The finite VM is not a proof of universality; the abstract CM2 translation concerns another specified fragment. The historical JS prototypes do not share one verified runtime. Upstream tests and historical reports are not independent MATTER validation.

Fetch: git submodule update --init --recursive. Verify gitlink via git ls-tree HEAD vendor/NOVA and checkout via git -C vendor/NOVA rev-parse HEAD; both must equal the pinned SHA. No floating branches, no silent upgrade. Upgrade via explicit recorded decision with old/new version, diff, costs, and regression tests. If the current core cannot meet a preregistered case, record the exact resource limit or semantic counterexample; only then propose a separate fork or backend, with identical reference cases. Do not modify the submodule working tree or push upstream.

Licences remain separate: keep framework licences and obey NOVA licence and citations. Do not bundle third-party scientific datasets without checking redistribution. Reproduce upstream experiments using the pinned commands, but label them upstream reproduction and never treat them as new independent physics.
