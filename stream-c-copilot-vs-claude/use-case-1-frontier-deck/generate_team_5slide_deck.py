"""
Use Case 1 Starter — Generate a 5-Slide Microsoft Azure AI Frontier Team Deck (.pptx)

Follows the exact 5-slide executive arc defined in:
  - .github/skills/frontier-pptx-builder/SKILL.md
  - .claude/skills/claude-executive-craft/SKILL.md

Tracks:
  A = Security & Governance (Project Perception + Agent 365 Registry)
  B = Cloud Ops & Infrastructure (Azure SRE Agent + A2A + Entra Agent ID)
  C = Data & Analytics (Microsoft Fabric IQ + Ontology + Data/Ops Agents)
  D = Software Engineering (GitHub Copilot Fusion + Multi-Agent Review + Threadlight)
  E = IT Leadership & FinOps (Agent 365 Business Analytics + Autopilot)

Usage:
    uv run --with python-pptx python stream-c-copilot-vs-claude/use-case-1-frontier-deck/generate_team_5slide_deck.py --track B --team-name "Cloud Operations"
"""

import argparse
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

C_BG      = RGBColor(0x0B, 0x1F, 0x26)
C_CARD    = RGBColor(0x13, 0x33, 0x3C)
C_TEAL    = RGBColor(0x38, 0xA8, 0xAE)
C_CYAN    = RGBColor(0x8F, 0xE3, 0xE7)
C_AMBER   = RGBColor(0xF5, 0xB7, 0x3B)
C_CORAL   = RGBColor(0xFF, 0x4D, 0x6B)
C_CREAM   = RGBColor(0xF4, 0xF1, 0xE8)
C_MUTED   = RGBColor(0xB8, 0xCE, 0xD2)
C_BORDER  = RGBColor(0x23, 0x55, 0x60)

FONT_H = "Segoe UI Semibold"
FONT_B = "Segoe UI"

TRACKS = {
    "A": {
        "topic": "Project Perception & Agent 365 Security",
        "provocation": "Can a human-only SOC defend against autonomous breaches under 3 hours and 60+ unmanaged local AI agents?",
        "signals": [
            ("300% CVE SURGE", "Patch Windows Collapsed", "AI vulnerability hunting generated 25% of all historic CVEs in 2026 alone—shrinking 30-day patch cycles to hours."),
            ("AGENTIC INSIDERS", "60+ Local Agents on Laptops", "Project Perception discovers Claude Code, Codex, and Copilot agents into one Agent 365 risk registry."),
            ("RED · BLUE · GREEN", "Continuous Defense Loops", "Red exposes flaws, Blue investigates threats, and Green hardens posture under human-authored Playbooks."),
        ],
        "arch_nodes": ["Endpoints & Cloud Agents", "Agent 365 Unified Registry", "Project Perception Guardian Agents", "Defender & Purview Actuators"],
        "arch_notes": "All Microsoft and third-party agents register under Entra Agent ID with continuous posture scoring and policy-gated Playbook enforcement.",
        "governance": [
            ("IDENTITY", "Entra Agent ID + Human Sponsor", "Zero anonymous bots; every Guardian Agent and app agent maps to a named accountable owner."),
            ("DATA BOUNDARY", "Purview DLP External Grounding Block", "Exclude external untrusted emails from Copilot grounding to neutralize indirect prompt injection."),
            ("HUMAN GATE", "Playbook Approval Boundaries", "Autonomous detection and containment drafting; CISO/SOC sign-off required for high-impact firewall or account locks."),
        ],
        "pilot": [
            ("WEEK 1–2 · DISCOVER", "Baseline Agent Inventory", "Enable Agent 365 discovery across IT endpoints to catalog active local & cloud AI agents."),
            ("WEEK 3–4 · SHADOW", "Playbooks in Audit Mode", "Run Perception Guardian Playbooks in read-only recommendation mode; measure false-positive rate."),
            ("WEEK 5–8 · ENFORCE", "Machine-Speed Defense", "Enable automated Green-agent hardening for low-risk misconfigs; track MTTR drop & audit coverage."),
        ],
    },
    "B": {
        "topic": "Azure SRE Agent — 24/7 AI Reliability Teammate",
        "provocation": "At 2:00 AM during a critical ERP or API outage, what should an AI SRE Agent fix autonomously vs escalate to on-call?",
        "signals": [
            ("100+ MIN → 4 MIN", "Proven at Microsoft Scale", "11,000+ SRE Agents deployed across Microsoft cut root-cause analysis time by 60% and reclaim 3–4 hrs/incident."),
            ("TEAMS WAR ROOM", "@Mention Like a Colleague", "Joins Microsoft Teams incident chats with its own Entra Agent ID—correlating logs, Grafana spikes & recent deploys."),
            ("CROSS-TEAM A2A", "Multi-Cloud & Multi-Team", "Agent-to-Agent (A2A) lets App SRE Agents query Networking SRE Agents across Azure, AWS, and GCP safely."),
        ],
        "arch_nodes": ["Azure Monitor / Grafana / Teams", "Azure SRE Agent (Entra Agent ID)", "A2A Peer Agents & ARM MCP", "Audited Runbooks & Activity Logs"],
        "arch_notes": "Every SRE Agent operates with least-privilege RBAC, Azure Policy evaluation via ARM MCP, and full Microsoft Agent 365 observability.",
        "governance": [
            ("LEAST PRIVILEGE", "Read-Only First Posture", "Start SRE Agent with Reader + Log Analytics access; require Teams human approval before any state-changing remediation."),
            ("POLICY GUARDRAIL", "ARM MCP + Azure Policy", "All infrastructure actions pass through Azure Policy and log under the agent's distinct Entra Agent ID."),
            ("COST CONTROL", "Proactive vs Reactive Mix", "Target 60%+ proactive reliability checks (quota, cert expiry, noisy alerts) before paging humans."),
        ],
        "pilot": [
            ("WEEK 1–2 · CONNECT", "Non-Prod War Room", "Attach Azure SRE Agent (read-only) to 1 staging Container App + Log Analytics + Grafana + Teams channel."),
            ("WEEK 3–4 · TRIAGE", "Measure RCA Speed", "Benchmark MTTR on 10 real alerts; configure Outlook/GitHub/ADO connector triggers."),
            ("WEEK 5–8 · SCALE", "Production Approval Loop", "Enable human-approved restarts/rollbacks in prod; target >= 40% reduction in overnight escalations."),
        ],
    },
    "C": {
        "topic": "Microsoft Fabric IQ — Unified Ontology & Agents",
        "provocation": "If Finance and Supply Chain disagree on 'available inventory' today, what happens when autonomous agents act on the wrong number?",
        "signals": [
            ("ONE FOUNDATION", "OneLake Eliminates Silos", "Unifies ERP, SQL, cloud storage, and IoT streams into governed Delta tables with zero fragile ETL duplication."),
            ("ONTOLOGY + GRAPH", "Deterministic Multi-Hop Truth", "Maps Plant, Batch, Shipment, and Customer into an auditable GQL Graph—reproducible for regulatory audits."),
            ("DATA + OPS AGENTS", "Natural Language + Live Alerts", "Data Agents answer executive questions on Ontology; Operations Agents watch Eventhouse streams 24/7."),
        ],
        "arch_nodes": ["ERP / Lakehouse + Eventhouse", "Fabric IQ Ontology & Graph DB", "Fabric Data & Operations Agents", "Power BI / Teams / Foundry IQ"],
        "arch_notes": "OneLake shortcuts and Fabric IQ Ontology give both human analysts and Foundry AI agents one shared, governed business vocabulary.",
        "governance": [
            ("SHARED SEMANTICS", "Single Curated AI Instructions", "Encode KPI definitions, quarantine rules, and thresholds once inside the Ontology and Data Agent."),
            ("ACCESS CONTROL", "OneLake RBAC & Passthrough", "Every agent query enforces the signed-in user's Entra workspace and row-level permissions automatically."),
            ("FINOPS", "Right-Sized Fabric Capacity", "Use auto-pause/resume runbooks on dev/test F8 capacities and monitor CU consumption via Capacity Metrics."),
        ],
        "pilot": [
            ("WEEK 1–2 · MODEL", "Core Domain Ontology", "Bind 5–7 high-value Lakehouse Delta tables into one Fabric IQ Ontology and validate 4-hop GQL queries."),
            ("WEEK 3–4 · AGENT", "Data + Ops Agent Test", "Publish Data Agent to 10 business leads; validate 20 golden questions against audited SQL baselines."),
            ("WEEK 5–8 · FEDERATE", "Connect to Foundry IQ", "Expose published Fabric Data Agent as a governed tool inside Microsoft Foundry for multi-agent workflows."),
        ],
    },
    "D": {
        "topic": "GitHub Copilot Fusion, Review Agent & Threadlight",
        "provocation": "When 8 AI reviewers catch bugs faster than manual PR queues, what is a senior engineer's highest-leverage job now?",
        "signals": [
            ("COPILOT FUSION", "50% Lower Cost · 40% Faster", "Runtime router automatically picks the right model & critique pattern per task—no manual model switching."),
            ("MULTI-AGENT REVIEW", "Fewer Blind Spots on PRs", "Lite/Balanced/Max ensemble reviewers (up to 8 complementary models) catch critical defects before merge."),
            ("THREADLIGHT LOOP", "Spec-Driven Pilot to Prod", "Open-source skills take a business spec to a Microsoft Foundry Hosted Agent with evals & rollback built in."),
        ],
        "arch_nodes": ["VS Code / Copilot App + Skills", "Copilot Fusion & MCP Servers", "Multi-Agent PR Code Review", "Foundry Hosted Agent + Evals"],
        "arch_notes": "Shared `.github/skills/`, `.claude/skills/`, and MCP configurations keep local developer agents and cloud PR reviewers aligned.",
        "governance": [
            ("MODEL CHOICE", "One Seat · Multi-Model Control", "Run Gemini 4 Neon, GPT, and Claude Opus under one GitHub Enterprise license—50–80% cheaper than siloed Max seats."),
            ("QUALITY GATE", "Custom Repo Review Skills", "Commit security and architecture standards in `.github/skills/` so Review Agent enforces them on every PR."),
            ("PRODUCTION DISCIPLINE", "Automated Eval Gates", "Every agent promoted via Threadlight must pass groundedness and prompt-injection checks before merge."),
        ],
        "pilot": [
            ("WEEK 1–2 · ENABLE", "Skills & MCP Baseline", "Roll out Copilot Fusion + Draw.io / Microsoft Learn MCPs + 1 team review skill to a 10-dev squad."),
            ("WEEK 3–4 · MEASURE", "PR Cycle & Defect Audit", "Track PR lead time, Review Agent precision, and Neon vs Opus credit consumption per merged feature."),
            ("WEEK 5–8 · SHIP", "First Threadlight Agent", "Promote 1 real internal workflow to a governed Foundry Hosted Agent with full Agent 365 telemetry."),
        ],
    },
    "E": {
        "topic": "Agent 365 Business Analytics & Autopilot",
        "provocation": "Can IT Leadership prove in real dollars which AI tools deliver assisted hours vs expensive shelfware—across Microsoft AND non-Microsoft AI?",
        "signals": [
            ("UNIFIED AI FINOPS", "Microsoft + Non-Microsoft Spend", "Agent 365 Business Analytics unifies token spend, usage, and ROI across Copilot, Foundry, and 3rd-party AI."),
            ("AUTOPILOT TEAMMATES", "Persistent Cloud Execution", "Autopilot agents have their own Entra identity, mailbox, calendar & sandboxed PC—working across days."),
            ("USE-CASE ROI", "Assisted Hours & Forecasts", "Measures assisted value, exception rates, satisfaction, and scenario-based budget forecasts by use case."),
        ],
        "arch_nodes": ["Copilot / Autopilot / 3rd-Party AI", "Microsoft Agent 365 Platform", "Business Analytics & FinOps", "Executive Investment Decisions"],
        "arch_notes": "IT, Security, and Finance finally read from one live agent registry—linking every dollar of AI spend to verified business outcomes.",
        "governance": [
            ("APPROVAL GATES", "Autopilot 1:1 Teams Review", "Autopilot never expands user permissions and requests explicit Teams approval before external sends or deletes."),
            ("SHADOW AI VISIBILITY", "Bring Unsanctioned AI Into View", "Replace blanket bans with Agent 365 telemetry so leaders see which external tools actually drive value."),
            ("BUDGET FORECASTING", "Scenario-Based Spend Caps", "Forecast quarterly AI credit/token growth before scaling from 50 pilot users to 5,000 employees."),
        ],
        "pilot": [
            ("WEEK 1–2 · VISIBILITY", "Enable Agent 365 Analytics", "Connect Microsoft 365 Copilot & Foundry telemetry to establish baseline active users, spend & exceptions."),
            ("WEEK 3–4 · AUTOPILOT", "Pilot 5 Power Users", "Assign Autopilot to 1 recurring coordination workflow (vendor reviews or weekly ops readiness)."),
            ("WEEK 5–8 · SCALE", "Quarterly AI ROI Review", "Present assisted-hours and cost-forecast dashboard to CTO & CFO to fund top-3 high-ROI use cases."),
        ],
    },
}


def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = C_BG


def add_box(slide, x, y, w, h, fill, border=None, border_pt=1.2, rounded=True):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        sh.adjustments[0] = 0.05
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def add_text(slide, x, y, w, h, text, size=13, color=C_CREAM, bold=False, font=FONT_B, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_footer(slide, team_name, num):
    add_box(slide, 0, 7.12, 13.333, 0.38, RGBColor(0x07, 0x16, 0x1B), rounded=False)
    add_text(slide, 0.5, 7.17, 9.5, 0.28, f"AZURE AI FRONTIER TEAM BRIEF  |  {team_name.upper()}  |  BUILT WITH GITHUB COPILOT + MCP + SKILLS", 9, C_MUTED)
    add_text(slide, 11.8, 7.17, 1.0, 0.28, f"0{num} / 05", 9.5, C_CYAN, bold=True, align=PP_ALIGN.RIGHT)


def build_deck(track_key: str, team_name: str, output_path: Path):
    cfg = TRACKS[track_key.upper()]
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title & Provocation
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s1)
    add_box(s1, 0, 0, 0.22, 7.5, C_TEAL, rounded=False)
    add_text(s1, 0.8, 0.9, 10, 0.4, f"AZURE AI FRONTIER SPOTLIGHT  ·  {team_name.upper()}", 11, C_AMBER, bold=True, font=FONT_H)
    add_text(s1, 0.8, 1.45, 11.6, 1.4, cfg["topic"], 36, C_CREAM, bold=True, font=FONT_H)
    add_box(s1, 0.8, 3.2, 11.7, 2.0, RGBColor(0x3B, 0x17, 0x24), border=C_CORAL, border_pt=2.0)
    add_text(s1, 1.1, 3.4, 11.1, 0.35, "OPENING LEADERSHIP QUESTION", 10.5, C_CORAL, bold=True, font=FONT_H)
    add_text(s1, 1.1, 3.85, 11.1, 1.15, f"“{cfg['provocation']}”", 20, C_CREAM, bold=True, font=FONT_H)
    add_text(s1, 0.8, 5.75, 11.6, 0.7, "5-slide executive briefing generated in Stream C using GitHub Copilot, Microsoft Learn MCP, Draw.io MCP, and reusable Agent Skills.", 12.5, C_CYAN)
    add_footer(s1, team_name, 1)
    s1.notes_slide.notes_text_frame.text = f"Open by asking the room: {cfg['provocation']} Pause 60 seconds for reactions before moving to Slide 2."

    # Slide 2: Why Now (3 Signal Cards)
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s2)
    add_box(s2, 0, 0, 13.333, 0.08, C_TEAL, rounded=False)
    add_text(s2, 0.6, 0.35, 10, 0.35, "SLIDE 02 · WHY NOW", 10.5, C_AMBER, bold=True, font=FONT_H)
    add_text(s2, 0.6, 0.72, 12, 0.6, f"Why {team_name} Needs {cfg['topic']} Now", 25, C_CREAM, bold=True, font=FONT_H)
    for i, (k, h, b) in enumerate(cfg["signals"]):
        cx = 0.6 + i * 4.12
        acc = [C_TEAL, C_AMBER, C_CORAL][i]
        add_box(s2, cx, 1.75, 3.88, 4.75, C_CARD, border=C_BORDER)
        add_box(s2, cx + 0.2, 1.98, 0.8, 0.07, acc, rounded=False)
        add_text(s2, cx + 0.2, 2.2, 3.48, 0.35, k, 10.5, acc, bold=True, font=FONT_H)
        add_text(s2, cx + 0.2, 2.62, 3.48, 0.65, h, 17, C_CREAM, bold=True, font=FONT_H)
        add_text(s2, cx + 0.2, 3.45, 3.48, 2.7, b, 13, C_MUTED)
    add_footer(s2, team_name, 2)
    s2.notes_slide.notes_text_frame.text = "Ground the urgency in real 2026 metrics before diving into architecture."

    # Slide 3: Target Architecture Flow
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s3)
    add_box(s3, 0, 0, 13.333, 0.08, C_TEAL, rounded=False)
    add_text(s3, 0.6, 0.35, 10, 0.35, "SLIDE 03 · TARGET ARCHITECTURE (EDITABLE IN DRAW.IO MCP)", 10.5, C_TEAL, bold=True, font=FONT_H)
    add_text(s3, 0.6, 0.72, 12, 0.6, f"End-to-End Flow for {team_name}", 25, C_CREAM, bold=True, font=FONT_H)
    for i, node in enumerate(cfg["arch_nodes"]):
        nx = 0.6 + i * 3.12
        acc = [C_CYAN, C_TEAL, C_AMBER, C_CORAL][i]
        add_box(s3, nx, 2.15, 2.75, 2.1, C_CARD, border=acc, border_pt=2.0)
        add_text(s3, nx + 0.15, 2.32, 2.45, 0.35, f"STEP 0{i+1}", 10, acc, bold=True, font=FONT_H, align=PP_ALIGN.CENTER)
        add_text(s3, nx + 0.15, 2.85, 2.45, 1.15, node, 14.5, C_CREAM, bold=True, font=FONT_H, align=PP_ALIGN.CENTER)
        if i < 3:
            add_text(s3, nx + 2.77, 2.95, 0.34, 0.5, "→", 22, C_AMBER, bold=True, align=PP_ALIGN.CENTER)
    add_box(s3, 0.6, 4.75, 12.1, 1.8, RGBColor(0x0F, 0x2B, 0x33), border=C_TEAL)
    add_text(s3, 0.85, 4.95, 11.6, 0.35, "ARCHITECTURAL DESIGN PRINCIPLE", 10.5, C_TEAL, bold=True, font=FONT_H)
    add_text(s3, 0.85, 5.38, 11.6, 0.95, cfg["arch_notes"], 14, C_CREAM)
    add_footer(s3, team_name, 3)
    s3.notes_slide.notes_text_frame.text = "Tip: Replace or enrich this block flow with the PNG exported from your Draw.io MCP diagram!"

    # Slide 4: Governance, Cost & Trade-Offs
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s4)
    add_box(s4, 0, 0, 13.333, 0.08, C_CORAL, rounded=False)
    add_text(s4, 0.6, 0.35, 10, 0.35, "SLIDE 04 · GOVERNANCE, COST & HONEST TRADE-OFFS", 10.5, C_CORAL, bold=True, font=FONT_H)
    add_text(s4, 0.6, 0.72, 12, 0.6, "Non-Negotiable Guardrails Before Day 1", 25, C_CREAM, bold=True, font=FONT_H)
    for i, (k, h, b) in enumerate(cfg["governance"]):
        ry = 1.65 + i * 1.72
        acc = [C_CORAL, C_TEAL, C_AMBER][i]
        add_box(s4, 0.6, ry, 12.1, 1.48, C_CARD, border=acc, border_pt=1.5)
        add_text(s4, 0.85, ry + 0.16, 2.8, 0.35, k, 10.5, acc, bold=True, font=FONT_H)
        add_text(s4, 0.85, ry + 0.52, 3.6, 0.75, h, 15, C_CREAM, bold=True, font=FONT_H)
        add_text(s4, 4.65, ry + 0.32, 7.8, 0.95, b, 13, C_MUTED)
    add_footer(s4, team_name, 4)
    s4.notes_slide.notes_text_frame.text = "Executives trust honesty: highlight Entra Agent ID, RBAC, human approval boundaries, and cost controls."

    # Slide 5: 30-60 Day Pilot Plan
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s5)
    add_box(s5, 0, 0, 13.333, 0.08, C_AMBER, rounded=False)
    add_text(s5, 0.6, 0.35, 10, 0.35, "SLIDE 05 · 30–60 DAY EXECUTION PLAN", 10.5, C_AMBER, bold=True, font=FONT_H)
    add_text(s5, 0.6, 0.72, 12, 0.6, f"60-Day Pilot Roadmap for {team_name}", 25, C_CREAM, bold=True, font=FONT_H)
    for i, (k, h, b) in enumerate(cfg["pilot"]):
        cx = 0.6 + i * 4.12
        acc = [C_TEAL, C_AMBER, C_CORAL][i]
        add_box(s5, cx, 1.75, 3.88, 3.9, C_CARD, border=acc, border_pt=1.5)
        add_text(s5, cx + 0.2, 1.98, 3.48, 0.35, k, 10.5, acc, bold=True, font=FONT_H)
        add_text(s5, cx + 0.2, 2.42, 3.48, 0.55, h, 16.5, C_CREAM, bold=True, font=FONT_H)
        add_text(s5, cx + 0.2, 3.15, 3.48, 2.2, b, 13, C_MUTED)
    add_box(s5, 0.6, 5.95, 12.1, 0.9, RGBColor(0x16, 0x4B, 0x51), border=C_TEAL)
    add_text(s5, 0.85, 6.15, 11.6, 0.55, "DECISION REQUESTED TODAY: Approve a 2-week sandbox squad and name 1 technical sponsor to kick off Week 1.", 14, C_CREAM, bold=True, font=FONT_H)
    add_footer(s5, team_name, 5)
    s5.notes_slide.notes_text_frame.text = "Close with one clear ask: a 2-week sandbox squad and a named sponsor."

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Generated 5-slide team deck (Track {track_key.upper()}: {cfg['topic']}) -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a 5-slide Azure AI Frontier team deck")
    parser.add_argument("--track", choices=["A", "B", "C", "D", "E"], default="B")
    parser.add_argument("--team-name", default="Cloud Platform & Operations")
    parser.add_argument(
        "--output",
        default=str(Path(__file__).resolve().parent / "output" / "team-frontier-deck.pptx"),
    )
    args = parser.parse_args()
    build_deck(args.track, args.team_name, Path(args.output))
