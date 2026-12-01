---
name: architecture-diagrammer
description: Generate clean, well-routed Microsoft Azure and Fabric architecture diagrams using the Draw.io MCP server (inline interactive diagrams or editable .drawio XML files) with Mermaid fallback. Use when asked to diagram an AI Frontier architecture, Fabric app data flow, or MCP ecosystem.
---

# Enterprise Architecture Diagrammer Skill

Use this skill to produce clean, executive-ready architecture diagrams that can be edited in **Draw.io** or embedded into **PowerPoint** and **Markdown**.

## Tool Priority

1. **Preferred — Draw.io MCP (`drawio` server):**
   - When `drawio` MCP is connected (hosted `https://mcp.draw.io/mcp` in VS Code or `@drawio/mcp` in Copilot CLI), invoke its diagram tool with clean **Draw.io XML** or **Mermaid** syntax.
   - Always request automatic layout & clean connector routing when supported:
     - `postLayout: "elk"` (layered left-to-right or top-to-bottom architecture flow)
     - `direction: "horizontal"` for end-to-end pipelines (Users → App → Fabric → Report)
     - `routing: "libavoid"` so arrows never cross behind text boxes!
2. **File Artifact Output:**
   - Also save a reusable `.drawio` XML file (or `.mmd` Mermaid file) in the project folder so teammates can open it in [app.diagrams.net](https://app.diagrams.net), export high-res PNG/SVG, and drop it straight onto Slide 3 of their PowerPoint deck.

## Diagram Design Standards

- **Group by Trust / Platform Boundary:** Use clear swimlanes or containers (`Browser / Entra ID User`, `Web App / Vibe-Coded Tier`, `Microsoft Fabric · OneLake`, `Governance & Identity`).
- **Limit Complexity:** 6–10 nodes maximum per executive diagram. Label every arrow with a short verb + protocol (e.g., `Entra OAuth2`, `OneLake DFS API`, `MCP (HTTP)`).
- **Consistent Color Coding:**
  - Identity / Security (Entra ID, Agent 365, Purview): Coral `#FF4D6B` border / soft rose fill
  - Microsoft Fabric / Data (OneLake, Lakehouse, Power BI): Teal `#38A8AE` border / soft teal fill
  - AI / Agents (Copilot, Foundry, MCP): Deep Indigo / Amber `#F5B73B` highlight
- **Verify Before Sharing:** Confirm zero overlapping labels and every node matches the real services used in the codebase.
