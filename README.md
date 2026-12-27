<div align="center">

# prd-to-design

**Anti-slop adversarial multi-agent design suite — turn messy PRDs into battle-tested AI implementation specs (`impl`) and 3-second plain-language human review docs (`spec`), with a built-in Complexity Circuit Breaker.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/wudibawanglong-1/prd-to-design/actions/workflows/ci.yml/badge.svg)](https://github.com/wudibawanglong-1/prd-to-design/actions/workflows/ci.yml)
[![Part of agent-dev-workflow](https://img.shields.io/badge/Suite-agent--dev--workflow-purple.svg)](https://github.com/wudibawanglong-1/agent-dev-workflow)

**English** | [简体中文](README_CN.md) | [Full Dev Suite](https://github.com/wudibawanglong-1/agent-dev-workflow) | [Execution Half: agent-orchestrator](https://github.com/wudibawanglong-1/agent-orchestrator)

</div>

---

## Why This Exists

Linear "spec-driven AI dev" prompts fail on real backend systems in 4 predictable ways:

1. **Over-engineering by default** — Without anchoring real traffic/scale and business tolerances first, LLMs pile on dual-writes, gray toggles, outbox tables, and distributed locks for 1-in-10,000 edge cases.
2. **Zombie rejected designs (`废案回魂`) & self-review blindness** — Forking or reusing a messy brainstorm window lets rejected ideas leak into the final spec, and asking the author window to grade itself misses P0 bugs.
3. **Patch-on-patch review spirals** — Fixing review issues by adding more flags, locks, and compensation jobs turns a 90KB design into a 250KB monster.
4. **One doc cannot serve both AI coders and human reviewers** — Coding agents need locked invariants/contracts (without handcuffing internal code style); PM/QA/Tech Leads need a 30-minute top-down walkthrough free of invented jargon.

### Proven Production Impact (Measured Across 6 Iterations)
- **-62% peak coordinator context** (`510k → 191k tokens`, 0 compactions) via Frozen File Bus + clean-room workers.
- **7.4 → 8.8 / 10** independent dual-model blind review quality score.
- **Strictly read-only on your repository** — catches real production hazards *before* writing line 1 of code.

---

## Core Innovations (Zero Frameworks — Pure Portable Agent Skills)

```mermaid
flowchart LR
    P0["Phase 0: Baseline\nPin repo@commit\nReal Traffic & Risk Anchors\nLight / Standard / Split-Volume"] --> P1["Phase 1: Dual Grilling\ngrilling + parallel griller\n-> Frozen decisions.md"]
    P1 --> P2["Phase 2: Blind Competing Design\ndraft-A vs draft-B (no cross-leak)\n+ Whole-Chain Minimal Comparison\n+ Kill designer on lock"]
    P2 --> HZ["Phase 2->3: Targeted Hazard Sweep\nReverse grep + auto-config + locked jars\n-> pre-impl-hazards.md"]
    HZ --> P3["Phase 3: Clean-Room SSOT\ndesign-doc-impl (NO fork!)\nLock invariants, leave style blank"]
    P3 --> P4["Phase 4: Asymmetric Dual Review\nReviewer A (anti-too-loose)\nvs Reviewer B (anti-too-tight/bloat)\n+ Complexity Circuit Breaker"]
    P4 --> P5["Phase 5: Human Review Spec\ndesign-doc-spec (NO fork!)\nCanonical Terms + 3s Plain Language\n-> Handoff to Coding Agent"]
```

| Mechanism | What Problem It Kills |
|---|---|
| **Frozen File Bus (`/tmp/p2d-<id>/`)** | Context explosion — workers return ≤15-line summaries; `STATE.md` enables instant compaction self-healing. |
| **Zero-`fork` Clean-Room Isolation** | `designer` is killed on Phase 2 lock; `impl-writer`, dual reviewers, and `spec-writer` start 100% clean from frozen files only — zero zombie proposals, zero author blindness. |
| **Blind Competing Designs + Whole-Chain Minimal Comparison** | Forces the design to *prove complexity is worth buying* against a minimal baseline defending only business invariants. |
| **Deferred `pre-impl-hazards.md` Sweep** | Runs *after* architecture lock (not blind repo scanning) against `high-risk-checks.md` (bypass writers, cleanup jobs, `spring.factories`, locked middleware jars). |
| **Asymmetric Dual Review + Complexity Circuit Breaker** | Reviewer 1 guards against **too loose** (bugs/concurrency); Reviewer 2 guards against **too tight** (over-locking/bloat). ≥3 independent P0/P1s in one sub-mechanism **halts Phase 4 immediately** and forces simplification instead of patching patches. |
| **AI SSOT (`impl`) ≠ Human Spec (`spec`)** | Single litmus test: *"If AI deviating causes functional/data/concurrency/compat bugs → LOCK; if only code style → LEAVE BLANK."* Spec projects cleanly with a Canonical Term Map & 4-class jargon ban. |

---

## Included 5 Composable Skills

| Skill | Role | Highlights |
|---|---|---|
| `skills/prd-to-design` | **6-Phase Orchestrator** | Frozen file bus, Light/Standard/Split-Volume modes, Circuit Breaker, HITL gates |
| `skills/design-doc-impl` | **AI-Executable SSOT** | Hard constraints vs soft reference (`§1.3`), cross-request serial counterexamples, `high-risk-checks.md` |
| `skills/design-doc-spec` | **Human Review Projection** | 3-second plain-language test, `Canonical Term ← Banned Alias`, anti-cargo-cult design patterns |
| `skills/grilling` | **Design-Tree Frontier Interrogation** | Fact-vs-decision separation, tolerance-first questioning, 3–5 decisions/round |
| `skills/codebase-design` | **Deep-Module Exploration** | Depth-as-leverage vocabulary, Infrastructure Deletion Test, Orphan Artifact Sweep |

---

## Quick Start

```bash
git clone https://github.com/wudibawanglong-1/prd-to-design.git
cd prd-to-design

# Install to Antigravity / Claude Code / Codex (~/.agents/skills by default, or pass ~/.claude/skills)
./install.sh
# or: ./install.sh ~/.claude/skills
```

Then in your coding agent:
```text
/prd-to-design <PRD link, file path, or feature brief>
```

> **Works standalone or with the back-half execution engine**: Hand the frozen `impl.md` directly to Claude Code, Codex, or [`agent-orchestrator`](https://github.com/wudibawanglong-1/agent-orchestrator).

---

## License

MIT License — see [LICENSE](LICENSE) & [CREDITS.md](CREDITS.md).
