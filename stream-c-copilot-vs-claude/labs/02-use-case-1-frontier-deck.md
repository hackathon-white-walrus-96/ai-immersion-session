# Lab 02 (Use Case 1): Build a 5-Slide Microsoft Azure AI Frontier Deck for Your Team

**Estimated Time:** 25 minutes  
**End Goal:** Generate a crisp, boardroom-ready **5-slide PowerPoint deck (`.pptx`)** tailored to *your own IT team*—grounded in live **Microsoft Learn** docs, illustrated with a **Draw.io** architecture diagram, styled with our **PowerPoint & Classic Claude Skills**—and tweak/refine it in real time!

---

## Step 1: Pick Your Team's Frontier Topic

Choose the topic closest to your actual day job:

| Track | Your Team | Azure AI Frontier Spotlight |
|---|---|---|
| **A** | **Security & Governance** | Project Perception (Red/Blue/Green & Guardian Agents) + Agent 365 Registry |
| **B** | **Cloud Ops & Infrastructure** | Azure SRE Agent (Teams Teammate, Entra Agent ID, A2A & Multi-Cloud RCA) |
| **C** | **Data & Analytics** | Microsoft Fabric IQ (OneLake, Ontology + Graph, Data & Operations Agents) |
| **D** | **Software Engineering** | GitHub Copilot Fusion + Multi-Agent Code Review + Threadlight / Agentic Loop |
| **E** | **IT Leadership / FinOps** | Agent 365 Business Analytics + Autopilot Digital Teammates |

---

## Step 2: Run the Live Multi-MCP + Multi-Skill Prompt

In **GitHub Copilot App/CLI** or **VS Code Copilot Chat (Agent Mode)**:

1. Select **`Gemini 4 Neon`** in the model picker first.
2. Paste this prompt (replace `[YOUR TEAM]` and `[YOUR TOPIC]` with your pick from the table above):

```prompt
Use the claude-executive-craft, frontier-pptx-builder, and architecture-diagrammer skills.
1. Query the microsoft-learn MCP for the latest official details on [YOUR TOPIC].
2. Use the drawio MCP to generate a clean horizontal architecture diagram for [YOUR TEAM] adopting [YOUR TOPIC] (save the XML to stream-c-copilot-vs-claude/use-case-1-frontier-deck/output/team-architecture.drawio).
3. Build a sharp 5-slide PowerPoint deck tailored to [YOUR TEAM] using our Frontier dark-teal palette (following the exact 5-slide arc in frontier-pptx-builder) and save it to stream-c-copilot-vs-claude/use-case-1-frontier-deck/output/team-frontier-deck.pptx.
4. Keep every slide ultra-scannable (zero AI slop, <= 15 words per bullet) and include facilitator speaker notes on all 5 slides.
```

> **Note on Work IQ (Optional):** If you connected the **Work IQ MCP** on a tenant with live M365 data, add one extra sentence: *"Also query Work IQ for any recent team meetings or priorities from the last 14 days so Slide 2 reflects our real current blockers."*

---

## Step 3: Run the Instant Fallback / Starter Deck (Optional Reference)

Want to compare your vibe-prompted deck against a clean pre-built 5-slide baseline (or need a fast backup)? Run our parameterized starter generator:

```powershell
uv run --with python-pptx python stream-c-copilot-vs-claude/use-case-1-frontier-deck/generate_team_5slide_deck.py --track B --team-name "Cloud Platform & Operations"
```

*(Tracks `A`, `B`, `C`, `D`, `E` are all built in! Notice that `*.pptx` files are gitignored so your personal team deck stays safely on your laptop.)*

---

## Step 4: Head-to-Head Model Showdown — **Gemini 4 Neon** vs **Latest Claude Opus**

Now experience GitHub Copilot's biggest edge over single-model tools!

1. Open your generated `team-frontier-deck.pptx` in PowerPoint to see what **Gemini 4 Neon** produced.
2. Switch the model picker to **the latest Claude Opus model** (e.g., `Claude Opus 5.5` / latest Opus).
3. Ask Opus to critique and refine your deck with one targeted prompt:

```prompt
Act as a skeptical Pharma CTO reviewing stream-c-copilot-vs-claude/use-case-1-frontier-deck/output/team-frontier-deck.pptx (and its generator script). Identify the weakest slide, sharpen Slide 4's security/cost trade-offs with concrete Entra ID and Agent 365 controls, and regenerate the 5-slide deck.
```

### Quick Table Debrief (2 min)
- How fast was **Gemini 4 Neon** vs **Claude Opus**?
- Which model gave cleaner layout spacing and visual hierarchy?
- Which model gave sharper CTO-level governance trade-offs?
- Notice you used **both** frontier models in the same 5 minutes—without paying for two separate AI subscriptions!

---

## ✅ Lab 02 Checklist
- [ ] Grounded deck facts via `microsoft-learn` MCP (and optionally `workiq` MCP)
- [ ] Generated an interactive architecture diagram via `drawio` MCP
- [ ] Built and opened your custom **5-slide `.pptx`** in PowerPoint
- [ ] Refined at least one slide by comparing **Gemini 4 Neon** vs **latest Claude Opus**

➡️ **Next:** [Lab 03 — Use Case 2: Vibe-Code a Microsoft Fabric Web App From an Existing Excel Sheet](./03-use-case-2-vibe-code-fabric-app.md)
