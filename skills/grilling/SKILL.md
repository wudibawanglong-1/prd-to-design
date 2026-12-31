---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format a round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

The `Q1`/`Q2` example above is only a format illustration: expand each round to cover every independent decision in the current frontier (never anchored to 2 and with no artificial per-round cap).

When a decision is genuinely binary, word the question so "yes" accepts your recommended answer; for multi-way choices, list every genuinely distinct viable option (`A` / `B` / `C` ...) rather than forcing a false yes/no or binary split.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context window to find it; don't ask the user for anything you could look up yourself. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, every fact looked up, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.

## Product & Engineering Requirements Mode

When grilling a software requirement, PRD, or technical design:

- **Align the panorama first**: Before drilling into edge cases, walk one concrete actor through **before → after** so both sides share the same mental model.
- **Settle tolerances before mechanisms**: Lock down business tolerances (acceptable delay or brief inconsistency, hard money/state invariants, and process steps that can be cut or simplified) *before* branching into technical implementations.
- **Cover the full frontier without capping**: Answer verifiable codebase, log, or doc facts yourself first; put every genuine user trade-off whose prerequisites are settled into the current round (no artificial per-round question cap, and do not silently collapse unresolved branches into defaults). For technical forks, include a 1-sentence plain example, your strong recommendation, and the trade-off cost. In Chinese output, label examples as `示例` (never `白话示例`) and choices directly as `A` / `B` / `C` ... (list every genuinely distinct viable option—2, 3, or more; never artificially force binary A/B or invent weak filler options; never use `备选 A` / `备选 B`). Output each round directly in plain chat text and wait for the user's reply — **never call `ask_question` or interactive multiple-choice popups**.
- **Push back on bloat**: Challenge requirements or instincts that introduce disproportionate complexity, dual-write debt, or weak ROI instead of rubber-stamping them.
