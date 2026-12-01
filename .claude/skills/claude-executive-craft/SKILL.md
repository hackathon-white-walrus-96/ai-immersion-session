---
name: claude-executive-craft
description: Classic Claude-style executive communication and anti-slop craft skill stored in `.claude/skills/` to demonstrate native cross-tool skill compatibility in GitHub Copilot App, Copilot CLI, and VS Code. Use when drafting executive slides, leadership briefs, or user-facing web UI copy so output is sharp, concise, opinionated, and free of generic AI filler.
---

# Executive Craft & Anti-Slop Skill (`.claude/skills/` Standard)

> **Why this file lives in `.claude/skills/`:** Both **Claude Code / Claude Desktop** and **GitHub Copilot (App, CLI, and VS Code)** natively discover and load skills from `.claude/skills/`. Teams migrating from or evaluating Claude alongside GitHub Copilot can reuse their existing skill libraries with zero rewrite.

## Core Principles

1. **Lead with the Decision, Not the Background**
   - Every executive slide, memo, or dashboard card must state the *so-what* in the first line.
   - Replace passive titles (`"Overview of Azure SRE Agent"`) with insight titles (`"Azure SRE Agent cuts incident triage from 100+ min to 4 min"`).

2. **Zero AI Slop**
   - Ban empty filler phrases: *"In today's fast-paced digital landscape"*, *"leverage cutting-edge synergies"*, *"unlock transformative potential"*, *"delve into"*.
   - Replace vague adjectives with concrete numbers, named services, architecture trade-offs, and verifiable Microsoft Learn citations.

3. **Three-Second Scannability**
   - Slide bullets: maximum **3 points per card**, **<= 15 words per bullet**.
   - Web dashboards: prioritize high-contrast KPI cards, clear status badges (`Green` / `Amber` / `Red`), and clean whitespace over cluttered tables.

4. **Surface Honest Trade-Offs**
   - Executives trust advisors who name constraints, licensing prerequisites, governance boundaries, and adoption risks upfront.
   - Always include a concrete **Next 30–60 Day Action** with a named owner role (not just "the team").

## Self-Check Before Finishing Output

- [ ] Could a CTO or VP scan this in 10 seconds and know what decision is being asked?
- [ ] Are all product capabilities grounded in live MCP docs (e.g., `microsoft-learn`) rather than guessed?
- [ ] Are zero generic buzzwords left in headings or callouts?
