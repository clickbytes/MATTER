#!/usr/bin/env python3
"""One-shot setup AFTER the unmodified boilerplate init.py. No experiment runs."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
def run(*args):
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)
def write(path, content):
    (ROOT / path).write_text(content, encoding="utf-8")
def append(path, content):
    p = ROOT / path
    write(path, p.read_text(encoding="utf-8").rstrip() + "\n\n" + content + "\n")

def main():
    template = ROOT / "tools/readme-template.md"
    if "Research Boilerplate" in template.read_text(encoding="utf-8"):
        raise SystemExit("Run init.py with project metadata first.")
    if "MATTER domain research" in template.read_text(encoding="utf-8"):
        raise SystemExit("MATTER is already initialized.")
    append("tools/readme-template.md", """## MATTER domain research

The programme studies contextual relational computation and information-preserving representations of matter. It uses NOVA as a pinned computational dependency, not as proof of the physical hypotheses. No UI is in scope. Read [the draft formulation](docs/DRAFT_HYPOTHESIS.md), [research plan](docs/RESEARCH_PLAN.md), [candidate semantics](docs/SEMANTICS.md), [benchmark protocol](docs/BENCHMARK_PROTOCOL.md), [physics track](docs/PHYSICS.md), [roadmap](docs/ROADMAP.md), [dependency policy](docs/UPSTREAM.md) and [agent handoff](docs/AGENT_HANDOFF.md).""")
    append("questions/Q-0001.md", "2026-12-06: the draft formulation, assumptions and proposed falsifiers are in [docs/DRAFT_HYPOTHESIS.md](../docs/DRAFT_HYPOTHESIS.md). The author has requested this research repository and its direction; precise formulation and adoption are still to be decided.")
    append("tasks/T-0001.md", "2026-12-06: draft formulation and candidate technical queue prepared in docs/. Author decision remains open.")
    run("research.py", "new", "iteration", "Decide the initial falsifiable MATTER formulation", "--question", "Q-0001")
    candidates = sorted((ROOT / "iterations").glob("I-*.md"))
    if len(candidates) != 1:
        raise SystemExit("Unexpected iteration ledger; inspect rather than overwrite")
    p = candidates[0]
    head = p.read_text(encoding="utf-8").split("\n## Question",1)[0].rstrip()
    write(str(p.relative_to(ROOT)), head + """

## Question

Q-0001: What is the hypothesis, stated so that an observation could refute it?

## Prediction, written before the result

2026-12-06: a viable initial formulation specifies a bounded domain, independent reference, soundness and fidelity criteria, resource limits, falsifiers, and separation of computational and physical claims. If these cannot be agreed without assuming the result, restrict the scope or leave the question open. Adoption is a research specification, not validation.

## Method

Review docs/DRAFT_HYPOTHESIS.md, docs/RESEARCH_PLAN.md, docs/SEMANTICS.md and docs/BENCHMARK_PROTOCOL.md. Record the author's decision, assumptions and falsifiers before experiments. No computation is scored by this setup.

## Result

## Decision

## What it opens
""")
    append("CHANGELOG.md", "- [neutral] Prepare the contextual computation and multiscale matter research plan, draft formulation, benchmark protocol and pinned NOVA dependency. No claim has been adopted or tested.")
    run("build.py")
    run("build.py","--check")
    run("build.py","--test")
if __name__ == "__main__":
    main()
