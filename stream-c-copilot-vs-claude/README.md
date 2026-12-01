# Stream C — GitHub Copilot (App & VS Code) vs Claude: MCPs, Skills & Vibe-Coding

**Focus:** *Using GitHub Copilot as a Direct Enterprise Competitor to Claude Desktop / Claude Code*  
**Estimated Time:** 60–90 minutes (hands-on) · Works in **GitHub Copilot App / CLI** OR **VS Code**

Many engineering and IT teams evaluating **Claude Desktop**, **Claude Cowork**, or **Claude Code** don't realize that **GitHub Copilot** already supports **MCP servers**, **Agent Skills** (including `.claude/skills/` directly!), **multi-model switching** (OpenAI GPT, Anthropic Claude Opus/Sonnet, and Google **Gemini 4 Neon**), and full end-to-end agentic builds—inside one enterprise-governed subscription.

In **Stream C**, you will test that head-to-head yourself—honestly comparing pros, cons, model choice, and model cost—and walk away with **two tangible artifacts you can tweak and refine**:
1. **A 5-Slide Executive PowerPoint Deck (`.pptx`)** showcasing a specific piece of the **Microsoft Azure AI Frontier** tailored to *your own team*, backed by live **Microsoft Learn** docs and a **Draw.io** architecture diagram.
2. **A Vibe-Coded Microsoft Fabric Web App** that replaces a real-world operational **Excel workbook**—letting you sign in with your **hackathon Entra ID tenant user** right in the browser, capture new rows, run automated business transformations, sync to **OneLake / Microsoft Fabric**, and view live interactive reports!

---

## 🗺️ Stream C Roadmap

| # | Lab | What You Do | Estimated Time |
|---|---|---|---|
| **01** | [Copilot vs Claude, MCPs & Skills Setup](./labs/01-copilot-vs-claude-and-setup.md) | Choose **GitHub Copilot App/CLI** or **VS Code**, connect **Draw.io**, **Microsoft Learn**, **Context7**, **PowerPoint**, and **Work IQ** MCPs, load all **3 Skills** (including a classic `.claude/skills/` skill!), and review honest pros/cons & **Gemini 4 Neon vs Claude Opus** | 15 min |
| **02** | [Use Case 1 — Build Your Team's 5-Slide Frontier Deck](./labs/02-use-case-1-frontier-deck.md) | Combine MCPs + PowerPoint & Diagramming Skills to generate and refine a crisp **5-slide `.pptx`** for your own IT team (comparing **Neon** vs **latest Opus**) | 25 min |
| **03** | [Use Case 2 — Vibe-Code a Fabric Web App From Excel](./labs/03-use-case-2-vibe-code-fabric-app.md) | Start from a synthetic multi-branch operational Excel workbook, run & vibe-code a **Fabric-connected browser app** with Entra ID tenant login, live capture, transformation, OneLake sync, and interactive reporting | 35 min |

---

## 🔌 Pre-Configured MCP Servers & Agent Skills in This Repo

### MCP Servers (Ready in [`.vscode/mcp.json`](../.vscode/mcp.json) & [`mcp-configs/copilot-cli-mcp-config.json`](./mcp-configs/copilot-cli-mcp-config.json))

| MCP Server | Type | Workshop Auth | What It Unlocks |
|---|---|---|---|
| **Microsoft Learn** (`microsoft-learn`) | Remote HTTP (`learn.microsoft.com/api/mcp`) | **None (Instant!)** | Live official Azure, Fabric, Foundry & Security docs—zero stale training data |
| **Draw.io** (`drawio`) | Remote HTTP (`mcp.draw.io/mcp`) or `npx @drawio/mcp` | **None (Instant!)** | Interactive architecture diagrams rendered inline in Copilot Chat or opened in Draw.io with ELK auto-layout |
| **Context7** (`context7`) | Remote HTTP (`mcp.context7.com/mcp`) | **None (Instant!)** | Non-M365 live library/framework docs (FastAPI, Chart.js, python-pptx, MSAL) |
| **PowerPoint** (`powerpoint`) | Local stdio (`uvx --from office-powerpoint-mcp-server ppt_mcp_server`) | **None (Local)** | 32 native PowerPoint tools to build, theme, and edit `.pptx` decks conversationally |
| **Microsoft Work IQ** (`workiq`) | Local stdio (`npx -y @microsoft/workiq@latest mcp`) | **M365 Tenant Consent** | Query your M365 emails, Teams chats, meetings & files *(optional if your hackathon tenant has no M365 mailbox data)* |

### Agent Skills (Auto-Discovered by Both GitHub Copilot & Claude!)

1. **Classic Claude Skill:** [`.claude/skills/claude-executive-craft/SKILL.md`](../.claude/skills/claude-executive-craft/SKILL.md) — Lives in `.claude/skills/` to prove **GitHub Copilot natively runs classic Claude skills without modification!**
2. **PowerPoint Builder Skill:** [`.github/skills/frontier-pptx-builder/SKILL.md`](../.github/skills/frontier-pptx-builder/SKILL.md) — Enforces a sharp 5-slide executive arc, Frontier palette, anti-overflow geometry, and speaker notes.
3. **Architecture Diagrammer Skill:** [`.github/skills/architecture-diagrammer/SKILL.md`](../.github/skills/architecture-diagrammer/SKILL.md) — Generates clean Draw.io XML / Mermaid diagrams with ELK layout & obstacle-avoiding routing.
