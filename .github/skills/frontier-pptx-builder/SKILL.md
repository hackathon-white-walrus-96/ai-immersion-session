---
name: frontier-pptx-builder
description: Build crisp, boardroom-ready 5-slide Microsoft Azure AI Frontier PowerPoint decks (.pptx) tailored to a specific IT team. Use when asked to create a 5-slide executive presentation, showcase an Azure AI Frontier capability, or refine an existing PowerPoint deck using python-pptx or the PowerPoint MCP server.
---

# Frontier 5-Slide PowerPoint Builder Skill

Use this workflow whenever creating or refining a **5-slide team executive deck** showcasing a Microsoft / Azure AI Frontier capability.

## Mandatory 5-Slide Arc

Every team deck MUST follow this exact 5-slide executive arc (no bloat, no 20-slide walls of text):

| Slide | Role | Required Elements |
|---|---|---|
| **Slide 1** | **Title & Provocation** | Team name, Frontier capability spotlight, bold thesis subtitle, and 1 provocative opening question for leadership |
| **Slide 2** | **Why Now (The Pain & Industry Signal)** | 3 crisp problem/signal cards grounded in real 2026 metrics (verify via `microsoft-learn` MCP if available) |
| **Slide 3** | **Target Architecture** | Visual architecture block diagram (embed or link Draw.io diagram generated via `architecture-diagrammer` skill / `drawio` MCP) + 3 key components |
| **Slide 4** | **Governance, Cost & Trade-Offs** | Honest security boundaries (Entra ID, RBAC, Agent 365 / Purview), cost drivers, and what stays human-in-the-loop |
| **Slide 5** | **30–60 Day Team Pilot Plan** | Concrete 3-phase timeline (Week 1–2 Sandbox → Week 3–4 Pilot → Week 5–8 Production Gate) + measurable success KPIs |

## Visual & Layout Guardrails

- **Canvas:** Widescreen 16:9 (`13.333 × 7.5 in`).
- **Palette (Frontier Dark Executive):**
  - Background: `#0B1F26` (deep teal-slate) · Cards: `#13333C` · Primary Accent: `#38A8AE` (teal) · Highlight: `#F5B73B` (amber) · Alert/Debate: `#FF4D6B` (coral) · Text: `#F4F1E8` (warm cream) & `#B8CED2` (muted).
- **Typography:** `Segoe UI Semibold` for titles (`24–34 pt`), `Segoe UI` for body (`11–14 pt`). Never go below `10 pt`.
- **Anti-Overflow Rule:** Keep every text box generously sized with `word_wrap = True`, max 3 bullets per card, and <= 16 words per bullet.
- **Speaker Notes:** Populate concise facilitator talking points on every slide.

## Execution Options

1. **Via PowerPoint MCP (`powerpoint` server):** Create slides interactively using `office-powerpoint-mcp-server` tools.
2. **Via Reproducible Python (`python-pptx`):** Write or edit a clean script (see `stream-c-copilot-vs-claude/use-case-1-frontier-deck/generate_team_5slide_deck.py`) and run:
   ```bash
   uv run --with python-pptx python generate_team_5slide_deck.py
   ```
   Save generated `.pptx` files into `stream-c-copilot-vs-claude/use-case-1-frontier-deck/output/` (gitignored).
