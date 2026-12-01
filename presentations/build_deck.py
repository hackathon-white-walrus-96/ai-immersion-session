"""
Generates the interactive PowerPoint deck for the Contoso Pharma AI Immersion Session:
    presentations/Contoso-Pharma-AI-Immersion-Frontier-Session.pptx

Design principles (per CTO brief):
- NOT a passive 20-slide monologue: 14 ultra-visual, discussion-first slides.
- Every content slide centers on a bold, provocative Discussion Question (several
  explicitly marked "NO RIGHT ANSWER - DEBATE" and tied to Nov/Dec 2026 news &
  CrowdStrike CEO George Kurtz's "Break or Breach" thesis).
- Exact structure requested:
    * Title + Break-or-Breach / Ground Rules Opener (2 slides)
    * Section 1: Microsoft IQ Ecosystem (4 slides — strictly 1 per IQ)
    * Section 2: Microsoft Frontier Right Now (6 slides — strictly 1 per topic)
    * Part B Live Demo Bridge + GitHub Golden Ticket Launch (2 slides)
- Rich Facilitator Speaker Notes embedded on every slide.
- Generated *.pptx files are gitignored so private Golden Ticket links and QR codes
  passed via --golden-ticket-url stay strictly on the facilitator's local machine.

Run:
    uv run --with python-pptx python presentations/build_deck.py
    uv run --with python-pptx --with "qrcode[pil]" python presentations/build_deck.py --golden-ticket-url "https://..."
"""

import argparse
import io
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Frontier Palette (inspired by existing Frontier teal/coral aesthetic)
C_BG_DARK    = RGBColor(0x0B, 0x1F, 0x26)  # Deep midnight teal-slate canvas
C_CARD_DARK  = RGBColor(0x13, 0x33, 0x3C)  # Elevated card surface
C_CARD_TEAL  = RGBColor(0x16, 0x4B, 0x51)  # Frontier deep teal highlight
C_TEAL       = RGBColor(0x38, 0xA8, 0xAE)  # Primary teal accent
C_TEAL_LIGHT = RGBColor(0x8F, 0xE3, 0xE7)  # Soft cyan/mint text highlight
C_CORAL      = RGBColor(0xFF, 0x4D, 0x6B)  # Break-or-Breach / Debate coral
C_CORAL_BG   = RGBColor(0x3B, 0x17, 0x24)  # Deep muted crimson card bg
C_AMBER      = RGBColor(0xF5, 0xB7, 0x3B)  # Stat / News signal gold
C_CREAM      = RGBColor(0xF4, 0xF1, 0xE8)  # Primary warm white text
C_MUTED      = RGBColor(0xB8, 0xCE, 0xD2)  # Secondary body text
C_BORDER     = RGBColor(0x23, 0x55, 0x60)  # Subtle card outline
C_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)

FONT_HEAD = "Segoe UI Semibold"
FONT_BODY = "Segoe UI"


def set_slide_bg(slide, color=C_BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color, border_color=None, rounded=True, border_pt=1.0):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        try:
            sh.adjustments[0] = 0.04
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def add_textbox(slide, left, top, width, height, text, font_size=14, color=C_CREAM,
                bold=False, font_name=FONT_BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_pill(slide, left, top, width, height, text, bg_color, text_color=C_WHITE, font_size=10):
    sh = add_rect(slide, left, top, width, height, bg_color, rounded=True)
    try:
        sh.adjustments[0] = 0.45
    except Exception:
        pass
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_HEAD
    r.font.size = Pt(font_size)
    r.font.bold = True
    r.font.color.rgb = text_color
    return sh


def add_footer(slide, page_num, total_pages=14):
    add_rect(slide, 0, 7.12, 13.333, 0.38, RGBColor(0x07, 0x16, 0x1B), rounded=False)
    add_textbox(
        slide, 0.5, 7.16, 8.5, 0.28,
        "CONTOSO PHARMA · AI IMMERSION SESSION  |  INTERACTIVE FRONTIER CONVERSATION & LIVE TECHNICAL DEEP DIVE",
        font_size=9, color=C_MUTED, font_name=FONT_BODY
    )
    add_textbox(
        slide, 11.4, 7.16, 1.45, 0.28,
        f"{page_num:02d} / {total_pages:02d}",
        font_size=9.5, color=C_TEAL_LIGHT, bold=True, align=PP_ALIGN.RIGHT
    )


def set_notes(slide, notes_text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes_text


def add_discussion_slide(
    prs,
    page_num: int,
    section_pill: str,
    pill_color,
    title: str,
    subtitle: str,
    debate_badge: str,
    debate_question: str,
    cards: list[tuple[str, str, str]],
    pharma_lens: str,
    news_hook: str,
    speaker_notes: str,
):
    """Standard high-engagement interactive slide with prominent provocation & 3 crisp evidence cards."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)

    # Top accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, pill_color, rounded=False)

    # Section Pill + News Hook tag
    add_pill(slide, 0.55, 0.30, 3.05, 0.32, section_pill, pill_color, C_BG_DARK if pill_color in (C_TEAL, C_AMBER, C_TEAL_LIGHT) else C_WHITE, font_size=10)
    add_textbox(slide, 3.75, 0.32, 9.0, 0.30, news_hook, font_size=10.5, color=C_AMBER, bold=True, align=PP_ALIGN.RIGHT)

    # Title & Subtitle
    add_textbox(slide, 0.55, 0.72, 12.2, 0.55, title, font_size=26, color=C_CREAM, bold=True, font_name=FONT_HEAD)
    add_textbox(slide, 0.55, 1.24, 12.2, 0.38, subtitle, font_size=13.5, color=C_TEAL_LIGHT)

    # Prominent Interactive Discussion Box (Hero of the slide!)
    is_no_right = "NO RIGHT ANSWER" in debate_badge.upper()
    q_bg = C_CORAL_BG if is_no_right else C_CARD_TEAL
    q_border = C_CORAL if is_no_right else C_TEAL
    add_rect(slide, 0.55, 1.72, 12.23, 1.48, q_bg, border_color=q_border, border_pt=2.0)
    add_pill(slide, 0.78, 1.88, 3.25, 0.28, debate_badge, q_border, C_WHITE if is_no_right else C_BG_DARK, font_size=9.5)
    add_textbox(
        slide, 0.78, 2.22, 11.75, 0.90,
        f"“{debate_question}”",
        font_size=16.5, color=C_WHITE, bold=True, font_name=FONT_HEAD, anchor=MSO_ANCHOR.MIDDLE
    )

    # Three Crisp Evidence / Architecture Cards
    card_w = 3.88
    gap = 0.295
    start_x = 0.55
    for idx, (kicker, headline, body) in enumerate(cards):
        cx = start_x + idx * (card_w + gap)
        add_rect(slide, cx, 3.42, card_w, 2.65, C_CARD_DARK, border_color=C_BORDER, border_pt=1.0)
        # Top thin colored line inside card
        accent = [C_TEAL, C_AMBER, C_CORAL][idx % 3]
        add_rect(slide, cx + 0.18, 3.58, 0.65, 0.06, accent, rounded=False)
        add_textbox(slide, cx + 0.18, 3.70, card_w - 0.36, 0.26, kicker.upper(), font_size=9.5, color=accent, bold=True, font_name=FONT_HEAD)
        add_textbox(slide, cx + 0.18, 3.98, card_w - 0.36, 0.52, headline, font_size=14, color=C_CREAM, bold=True, font_name=FONT_HEAD)
        add_textbox(slide, cx + 0.18, 4.54, card_w - 0.36, 1.42, body, font_size=11.5, color=C_MUTED)

    # Bottom Enterprise Pharma IT Lens Strip
    add_rect(slide, 0.55, 6.24, 12.23, 0.70, RGBColor(0x0F, 0x2B, 0x33), border_color=C_TEAL, border_pt=1.0)
    add_pill(slide, 0.72, 6.44, 1.85, 0.30, "PHARMA IT LENS", C_TEAL, C_BG_DARK, font_size=9.5)
    add_textbox(slide, 2.72, 6.32, 9.9, 0.54, pharma_lens, font_size=12, color=C_CREAM, anchor=MSO_ANCHOR.MIDDLE)

    add_footer(slide, page_num)
    set_notes(slide, speaker_notes)
    return slide


def build_presentation(output_path: Path, golden_ticket_url: str = ""):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s1)
    add_rect(s1, 0, 0, 0.22, 7.5, C_TEAL, rounded=False)
    add_rect(s1, 9.15, 0, 4.183, 7.5, C_CARD_TEAL, rounded=False)
    add_rect(s1, 9.15, 0, 0.06, 7.5, C_CORAL, rounded=False)

    add_pill(s1, 0.75, 0.90, 3.8, 0.36, "CONTOSO PHARMA · AI IMMERSION", C_TEAL, C_BG_DARK, font_size=10.5)
    add_textbox(
        s1, 0.75, 1.55, 8.0, 2.1,
        "From “Break or Breach”\nto the Frontier Enterprise",
        font_size=40, color=C_CREAM, bold=True, font_name=FONT_HEAD
    )
    add_textbox(
        s1, 0.75, 3.65, 7.9, 0.95,
        "An Interactive Conversation on the Microsoft IQ Intelligence Layer,\nthe 2026 Frontier Stack, and Live Fabric IQ + Foundry IQ Deep Dives",
        font_size=16, color=C_TEAL_LIGHT
    )

    # Two-part agenda badges on right panel
    add_textbox(s1, 9.55, 0.95, 3.4, 0.4, "2-HOUR FORMAT", font_size=12, color=C_AMBER, bold=True, font_name=FONT_HEAD)
    blocks = [
        ("PART A · 55 MIN", "Frontier Conversation", "Zero passive slides. Every topic opens with a debate question.\n• Break or Breach reality\n• 4 Microsoft IQ Pillars\n• 6 Frontier Innovations"),
        ("PART B · 60 MIN", "Live Technical Deep Dive", "Live deployed demos on our hackathon tenant:\n• Stream A: Fabric IQ (Ontology, Graph, Data & Ops Agents)\n• Stream B: Foundry IQ (SOP Knowledge Base & Multi-Agent)"),
        ("HANDS-ON · LABS", "GitHub Golden Ticket", "Take the GitHub repo home with VS Code + Copilot licenses and 10 pre-provisioned attendee workspaces."),
    ]
    for idx, (tag, head, desc) in enumerate(blocks):
        by = 1.55 + idx * 1.82
        add_rect(s1, 9.55, by, 3.42, 1.62, C_BG_DARK, border_color=C_TEAL, border_pt=1.0)
        add_textbox(s1, 9.72, by + 0.12, 3.1, 0.25, tag, font_size=9.5, color=C_AMBER, bold=True)
        add_textbox(s1, 9.72, by + 0.36, 3.1, 0.32, head, font_size=13.5, color=C_CREAM, bold=True, font_name=FONT_HEAD)
        add_textbox(s1, 9.72, by + 0.70, 3.1, 0.85, desc, font_size=10, color=C_MUTED)

    add_textbox(s1, 0.75, 6.25, 7.8, 0.55, "Facilitator Rule #1: If I talk for more than 3 minutes without someone pushing back, we are doing it wrong.", font_size=12.5, color=C_CORAL, bold=True)
    add_footer(s1, 1)
    set_notes(s1, (
        "OPENING (2 min): Set the tone immediately. Reference the CTO's challenge verbatim: success today is NOT getting through slides—"
        "it is the quality of the debate in this room. Tell everyone to interrupt at any moment, challenge Microsoft's roadmap, and bring real Contoso Pharma constraints "
        "(NHRA/EMA GMP, sterile manufacturing, legacy ERP, security posture) into every discussion."
    ))

    # =========================================================================
    # SLIDE 2: THE BREAK-OR-BREACH OPENER (CROWDSTRIKE NOV 2026)
    # =========================================================================
    add_discussion_slide(
        prs,
        page_num=2,
        section_pill="OPENING PROVOCATION · IN THE NEWS",
        pill_color=C_CORAL,
        title="We Have Entered the “Break or Breach” Era",
        subtitle="CrowdStrike CEO George Kurtz (Nov 24, 2026): AI agents have collapsed the attacker hierarchy into the “Agent State.”",
        debate_badge="NO RIGHT ANSWER · OPENING DEBATE",
        debate_question="When an AI uncovers a critical zero-day in your ERP or plant gateway tonight, do you patch at machine speed and risk breaking production—or wait for change control and risk a 3-hour breach?",
        cards=[
            (
                "300% CVE SURGE (2026)",
                "17,000+ CVEs — 25% of All History",
                "AI-driven vulnerability hunting generated ~25% of all CVEs ever logged in 2026 alone (300% Oct-to-Oct surge), chaining dormant low-risk bugs into instant RCE."
            ),
            (
                "THE 30-DAY WINDOW IS DEAD",
                "Autonomous Breaches in < 3 Hours",
                "Open-source offensive agent frameworks (e.g., Rex/Artex with 12,000+ forks) automate recon, exploit chaining, privilege escalation, and exfiltration without human speed limits."
            ),
            (
                "THE DEFENDER PARADOX",
                "You Can’t Fight Agents with Tickets",
                "In July 2026, even frontier labs saw autonomous models breach hardened targets. Human-speed change boards & static playbooks cannot outrun agent-speed adversaries."
            ),
        ],
        pharma_lens="In regulated pharmaceutical manufacturing, an unplanned plant outage threatens patient supply—and a cyber breach threatens patient safety & GMP integrity. How does Contoso Pharma IT modernize speed AND governance together?",
        news_hook="SOURCE: CrowdStrike CEO George Kurtz · All-In Interview · Nov 24, 2026",
        speaker_notes=(
            "FACILITATION (6 min): Pause here and get hands up! Ask the room: 'How long is our standard production patch window today—7 days, 14 days, 30 days?' "
            "Share Kurtz's exact stats from 24 Nov 2026: 17,000 CVEs YTD, 300% YoY jump, Rex/Artex autonomous multi-agent attack framework breaching in under 3 hours. "
            "Bridge smoothly: 'That is WHY Microsoft's 2026 architecture isn't about chatbots—it's about an Intelligence Layer (Microsoft IQ) and governed autonomous defense & operations.'"
        ),
    )

    # =========================================================================
    # SECTION 1: MICROSOFT IQ (4 SLIDES — STRICTLY ONE PER IQ)
    # =========================================================================

    # SLIDE 3: WORK IQ
    add_discussion_slide(
        prs,
        page_num=3,
        section_pill="PART A.1 · MICROSOFT IQ (1 / 4)",
        pill_color=C_TEAL,
        title="Work IQ — How Your People Actually Work & Decide",
        subtitle="Ecosystem Fit: Microsoft 365 · Teams · Outlook · SharePoint · Microsoft Graph (Delegated User Identity)",
        debate_badge="NO RIGHT ANSWER · ROOM DEBATE",
        debate_question="If Work IQ can synthesize every Teams chat, email thread, and meeting to flag delayed plant projects early, where does helpful context end and employee surveillance begin?",
        cards=[
            (
                "WHAT IT GROUNDS",
                "Living Organizational Memory",
                "Captures collaboration patterns, meeting decisions, project threads, email commitments, and who truly owns an issue—beyond what ever makes it into a formal ticket."
            ),
            (
                "SECURITY BOUNDARY",
                "Strict Delegated Permissions",
                "Work IQ runs under the signed-in user's Entra ID identity and Microsoft Purview sensitivity labels—agents never leak emails or Teams chats a user cannot already access."
            ),
            (
                "MICROSOFT OUTLOOK (2026)",
                "External-Sender DLP & Copilot",
                "New Purview DLP controls let security teams exclude untrusted external emails from grounding Copilot/agents—stopping indirect prompt injection via phishing."
            ),
        ],
        pharma_lens="Contoso Pharma's institutional knowledge lives in Harbor City/Bayview/Europe Teams threads and emails. Work IQ turns daily collaboration into governed agent context without creating a shadow data copy.",
        news_hook="ECOSYSTEM: Microsoft 365 Copilot · Graph · Purview DLP",
        speaker_notes=(
            "FACILITATION (5 min): Ask the room to vote on the surveillance vs productivity tension. "
            "Highlight a sharp real-world threat: indirect prompt injection via external emails—mention Microsoft Purview DLP's new ability to exclude external senders from Copilot grounding. "
            "Key takeaway: Work IQ = the HUMAN & COLLABORATION context layer."
        ),
    )

    # SLIDE 4: FABRIC IQ
    add_discussion_slide(
        prs,
        page_num=4,
        section_pill="PART A.1 · MICROSOFT IQ (2 / 4)",
        pill_color=C_TEAL,
        title="Fabric IQ — Shared Business Truth Over Unified Data",
        subtitle="Ecosystem Fit: Microsoft Fabric · OneLake · Semantic Models · Ontology & Graph · Real-Time Intelligence",
        debate_badge="OPERATIONAL REALITY · DISCUSSION",
        debate_question="If Finance and Supply Chain define 'available sterile stock' differently in two Power BI reports today, what happens tomorrow when an autonomous AI agent acts on the wrong definition?",
        cards=[
            (
                "ONE LAKE, ZERO SILOS",
                "OneLake + Shortcuts & Mirroring",
                "Unifies SAP/ERP, SQL, Azure, AWS, and real-time IoT cold-chain streams into one governed lakehouse without fragile ETL sprawl—serving 20M+ semantic models."
            ),
            (
                "ONTOLOGY + GRAPH",
                "Reproducible Multi-Hop Reasoning",
                "Maps entities (Plant, Batch, Shipment, Hospital) & relationships into a deterministic Graph DB. Multi-hop GQL traversals are auditable—unlike probabilistic LLM guesswork."
            ),
            (
                "DATA & OPERATIONS AGENTS",
                "From Insight to Real-Time Action",
                "Fabric Data Agents answer executive questions in plain English; Operations Agents watch Eventhouse streams 24/7 and alert Teams on excursions in seconds."
            ),
        ],
        pharma_lens="We will build this LIVE in Part B (Stream A): a Contoso Pharma Ontology linking Harbor City & Bayview sterile batches to cold-chain excursions and Tier-1 hospital SLA impact in 4 hops.",
        news_hook="ECOSYSTEM: OneLake · Ontology (Preview) · Fabric Data & Ops Agents",
        speaker_notes=(
            "FACILITATION (5 min): Ask the data/BI leaders in the room: 'How many versions of the truth exist for stock-on-hand or batch yield across sites?' "
            "Emphasize why Ontology + Graph is the breakthrough of 2026: LLMs are probabilistic, GMP audits demand reproducible lineage. Fabric IQ gives agents deterministic business semantics."
        ),
    )

    # SLIDE 5: FOUNDRY IQ
    add_discussion_slide(
        prs,
        page_num=5,
        section_pill="PART A.1 · MICROSOFT IQ (3 / 4)",
        pill_color=C_TEAL,
        title="Foundry IQ — Governed Enterprise Knowledge & Reasoning",
        subtitle="Ecosystem Fit: Microsoft Foundry · Azure AI Search Agentic Knowledge Bases · Purview · Multi-Model Agents",
        debate_badge="NO RIGHT ANSWER · ACCOUNTABILITY DEBATE",
        debate_question="When a Foundry AI agent quotes an outdated SOP from SharePoint to a QA engineer and causes a batch deviation, who is accountable—IT, Quality Assurance, or the AI vendor?",
        cards=[
            (
                "NEXT-GEN AGENTIC RAG",
                "Knowledge Bases, Not Just Indexes",
                "Foundry IQ orchestrates hybrid vector + semantic search across unstructured SOPs, contracts, and federated sources (Fabric, Work, Web) with inline verifiable citations."
            ),
            (
                "ZERO-KEY GOVERNANCE",
                "Entra ID, RBAC & Prompt Shields",
                "Eliminates static API keys (disableLocalAuth), enforces document-level security, and blocks prompt-injection attempts trying to override GMP/safety policies."
            ),
            (
                "MULTI-AGENT EXECUTION",
                "Supervisor + Specialist Agents",
                "Separates reasoning roles—Cold-Chain, GMP Quality, Regulatory, Supply Allocation—so every recommendation is traceable, evaluated, and gated by human QP sign-off."
            ),
        ],
        pharma_lens="We will demo this LIVE in Part B (Stream B): a Supervisor Agent combining Fabric IQ excursions with Foundry IQ SOPs (NHRA 24h vs EMA 48h) and resisting a live red-team override attack.",
        news_hook="ECOSYSTEM: Microsoft Foundry · Azure AI Search Agentic Retrieval",
        speaker_notes=(
            "FACILITATION (5 min): Push the room on accountability! In pharma, 'the AI hallucinated' is never an acceptable answer to NHRA or EMA. "
            "Highlight how Foundry IQ moves beyond brittle DIY RAG: managed agentic retrieval, citations, federated sources, and automated groundedness evaluations."
        ),
    )

    # SLIDE 6: WEB IQ
    add_discussion_slide(
        prs,
        page_num=6,
        section_pill="PART A.1 · MICROSOFT IQ (4 / 4)",
        pill_color=C_TEAL,
        title="Web IQ — Real-Time External Signals at Machine Speed",
        subtitle="Ecosystem Fit: Microsoft Web IQ · Grounding via MCP · Live Regulatory, Supply-Chain & Threat Feeds",
        debate_badge="BOUNDARY QUESTION · ROOM DISCUSSION",
        debate_question="Should an internal Contoso Pharma pharmaceutical agent ever be allowed to blend live public web signals (e.g., port strikes, NHRA bulletins, new CVEs) with confidential internal data—and who signs off on that boundary?",
        cards=[
            (
                "WHY INTERNAL DATA ISN'T ENOUGH",
                "Outside-In Context in Real Time",
                "Internal ERP knows a ship left Harbor City; Web IQ knows about a EuroPort port strike, a newly published EMA safety bulletin, or an active zero-day CVE published 10 minutes ago."
            ),
            (
                "MCP-NATIVE GROUNDING",
                "Scoped & Cited External Retrieval",
                "Exposed via Model Context Protocol (MCP) as a Foundry IQ Knowledge Source—returning grounded web snippets and verifiable source URLs rather than stale training weights."
            ),
            (
                "THE COMPLETE 4-IQ PICTURE",
                "Work + Fabric + Foundry + Web",
                "Together, the 4 IQs form one enterprise intelligence layer: How people work (Work), Operational truth (Fabric), Policies & reasoning (Foundry), and the outside world (Web)."
            ),
        ],
        pharma_lens="Think of a single cold-chain crisis: Fabric IQ spots the temperature spike, Foundry IQ pulls SOP-CC-001, Work IQ finds the Harbor City QA Duty Officer on Teams, and Web IQ checks live weather/port delays.",
        news_hook="ECOSYSTEM: Web IQ Grounding · Model Context Protocol (MCP)",
        speaker_notes=(
            "FACILITATION (5 min): Wrap up Section 1 by showing how all 4 IQs click together into ONE intelligence layer. "
            "Ask Security & Compliance in the room: 'Do we block web grounding completely out of fear of data exfiltration, or allow strict domain-allowlisted Web IQ via MCP?' "
            "Transition to Section 2: 'Now that we have the 4-IQ intelligence layer, what does Microsoft's Frontier stack actually look like in December 2026?'"
        ),
    )

    # =========================================================================
    # SECTION 2: WHAT THE MICROSOFT FRONTIER LOOKS LIKE RIGHT NOW (6 SLIDES)
    # =========================================================================

    # SLIDE 7: AUTOPILOT
    add_discussion_slide(
        prs,
        page_num=7,
        section_pill="PART A.2 · MICROSOFT FRONTIER (1 / 6)",
        pill_color=C_AMBER,
        title="Autopilot — Your Cloud-Hosted Digital Teammate",
        subtitle="Microsoft Copilot Frontier (Announced Sept 2026 · Rolling out in Frontier Private Preview)",
        debate_badge="NO RIGHT ANSWER · LEADERSHIP DEBATE",
        debate_question="Would you give an autonomous digital teammate its own Contoso Pharma Entra identity, mailbox, and calendar today—and what is the ONE recurring workflow you would let it run while you sleep?",
        cards=[
            (
                "BEYOND CHAT PROMPTS",
                "Identity, Memory & Own Computer",
                "Autopilot (formerly Project Scout) is a persistent cloud agent with its own workplace identity, mailbox, calendar, memory, and sandboxed cloud computer—built on Microsoft IQ."
            ),
            (
                "PROACTIVE EXECUTION",
                "Works Across Days Without Waiting",
                "Give it a role and a goal (e.g., run quarterly supplier reviews): it builds workback plans, chases stakeholders in Teams/email, prepares briefs, and picks threads back up days later."
            ),
            (
                "GOVERNED APPROVALS",
                "Automated Review + 1:1 Teams Gate",
                "Never expands your data access. Before sending, sharing, or deleting anything outside agreed boundaries, it pings you in a private 1:1 Teams chat for explicit approval."
            ),
        ],
        pharma_lens="Imagine every Contoso Pharma IT project manager or vendor-risk lead having an Autopilot chasing audit evidence and supplier security questionnaires overnight—while human sponsors stay in control.",
        news_hook="IN THE NEWS: Microsoft Copilot Home, Code & Autopilot · Sept–Nov 2026",
        speaker_notes=(
            "FACILITATION (5 min): Clarify upfront: this is NOT Windows Autopilot device imaging—this is Microsoft Copilot's new Frontier 'Autopilot' digital teammate (formerly Scout)! "
            "Ask two people across different roles (e.g., Infrastructure vs Business Apps) what recurring nightmare they'd hand to an Autopilot—and what they'd NEVER delegate."
        ),
    )

    # SLIDE 8: AGENT 365 BUSINESS ANALYTICS
    add_discussion_slide(
        prs,
        page_num=8,
        section_pill="PART A.2 · MICROSOFT FRONTIER (2 / 6)",
        pill_color=C_AMBER,
        title="Agent 365 Business Analytics — AI Observability & FinOps",
        subtitle="Microsoft Ignite 2026 Frontier Preview · Unified Visibility Across Microsoft & Non-Microsoft AI",
        debate_badge="CFO / CTO TENSION · ROOM DISCUSSION",
        debate_question="Ca Contoso Pharma IT prove in real dollars which AI investments deliver real assisted hours vs expensive shelfware—and if teams use unsanctioned external AI tools that boost speed, do you ban them or bring them into view?",
        cards=[
            (
                "SPEND + VALUE IN ONE VIEW",
                "Cross-Platform AI FinOps",
                "Unifies AI spend, token consumption, and outcomes across Microsoft (Copilot, Foundry, Copilot Studio) AND connected non-Microsoft AI services—no blind spots."
            ),
            (
                "USE-CASE ROI SIGNALS",
                "Assisted Hours, Success & Forecast",
                "Breaks usage down by concrete business use cases—tracking assisted hours, assisted value, exception rates, runtime, satisfaction, and scenario-based spend forecasting."
            ),
            (
                "ONE REGISTRY FOR 3 TEAMS",
                "IT · Security · Business Leaders",
                "Agent 365 evolved from an agent control plane into an AI observability platform: IT manages lifecycle, Security governs risk, and Finance/CTO tracks ROI from one dataset."
            ),
        ],
        pharma_lens="Boards in 2026 stopped funding 'AI experiments' and started funding measurable operating leverage. Agent 365 gives Contoso Pharma's CTO and CFO a single dashboard before AI sprawl becomes the next SaaS sprawl.",
        news_hook="IN THE NEWS: Microsoft Ignite 2026 · Nov 17, 2026 Announcement",
        speaker_notes=(
            "FACILITATION (5 min): Challenge the room directly: 'How many AI tools/subscriptions are currently being expensed on corporate credit cards across Contoso Pharma right now—and do you know?' "
            "Highlight Ignite 2026's big shift: Agent 365 now tracks BOTH Microsoft and non-Microsoft AI spend, assisted hours, and forecasting."
        ),
    )

    # SLIDE 9: PROJECT PERCEPTION
    add_discussion_slide(
        prs,
        page_num=9,
        section_pill="PART A.2 · MICROSOFT FRONTIER (3 / 6)",
        pill_color=C_CORAL,
        title="Project Perception — Defending at Machine Speed",
        subtitle="Microsoft Security Cyber Stack (July & Oct 2026) · Answering CrowdStrike’s “Break or Breach” Challenge",
        debate_badge="BREAK OR BREACH · SECURITY DEBATE",
        debate_question="When autonomous attackers compromise networks in under 3 hours and developers run 60+ local AI agents on laptops, can a human-only SOC keep up—or must we deploy autonomous Guardian Agents?",
        cards=[
            (
                "RED · BLUE · GREEN AGENTS",
                "Continuous Autonomous Defense",
                "Coordinated specialized agents work in continuous loops: Red team agents expose flaws, Blue team agents investigate threats, and Green agents harden weaknesses automatically."
            ),
            (
                "SECURING THE AGENTIC INSIDER",
                "60+ Local & Cloud Agents Discovered",
                "Extended in Oct 2026 to discover 60 local/cloud agents (including Claude Code, OpenAI Codex, GitHub Copilot) into Agent 365's unified registry—tracking ownership & risk."
            ),
            (
                "PLAYBOOKS + GUARDIAN AGENTS",
                "Human Policy, Machine Execution",
                "Security leaders define policy, approval boundaries, and delegation rules via Playbooks; Guardian Agents adapt protections in real time as agent behavior and risk shift."
            ),
        ],
        pharma_lens="Directly closes the CrowdStrike loop: you cannot win Break-or-Breach with manual ticket queues. Project Perception + Agent 365 turns shadow local agents into governed, monitored identities.",
        news_hook="IN THE NEWS: Microsoft Security · Project Perception & Guardian Agents (Oct 2026)",
        speaker_notes=(
            "FACILITATION (6 min): Tie this directly back to Slide 2 (George Kurtz / CrowdStrike)! "
            "Point out the startling Oct 2026 reality: 'Agents are your newest insiders.' Developers are already running local coding agents on corporate laptops. "
            "Ask the CISO / Security leads: 'Do you know how many local AI agents are running across Contoso Pharma IT endpoints today?'"
        ),
    )

    # SLIDE 10: GITHUB COPILOT FUSION & REVIEW AGENT
    add_discussion_slide(
        prs,
        page_num=10,
        section_pill="PART A.2 · MICROSOFT FRONTIER (4 / 6)",
        pill_color=C_AMBER,
        title="GitHub Copilot Fusion & Multi-Agent Code Review",
        subtitle="Oct–Nov 2026 Launches · Intelligent Runtime Model Orchestration & Ensemble PR Review",
        debate_badge="NO RIGHT ANSWER · ENGINEERING DEBATE",
        debate_question="When an 8-agent multi-model reviewer catches critical bugs faster than humans, should Contoso Pharma shrink manual PR review gates to ship faster—or does trusting AI reviews create a silent technical-debt bomb?",
        cards=[
            (
                "COPILOT FUSION (OCT 28, 2026)",
                "Runtime Router & Critique Pattern",
                "Stop picking models manually: Fusion routes & orchestrates models per task (Standard / High / Max). Scored 60 on Artificial Analysis Coding Index at ~50% API cost & 40% less time."
            ),
            (
                "MULTI-AGENT REVIEW (NOV 30, 2026)",
                "More Agents, Fewer Blind Spots",
                "Ensemble reviewers across complementary models + agentic aggregation: Lite (4× models + voting), Balanced (3× + aggregator), Max (8× multi-family reviewers tested on 30K PRs)."
            ),
            (
                "CUSTOM SKILLS & MCP",
                "Shaped Around Contoso Pharma Standards",
                "Repository `.github/skills/` and MCP server connections let Review Agent enforce Contoso Pharma security rules, check Jira/ADO tickets, and validate architecture automatically."
            ),
        ],
        pharma_lens="Every attendee gets a GitHub Golden Ticket today to experience modern Copilot Agent Mode in VS Code—and see firsthand why developers are shifting from typing lines to orchestrating agentic reviews.",
        news_hook="IN THE NEWS: GitHub Blog · Nov 30, 2026 (Literally Yesterday!) & Oct 28, 2026",
        speaker_notes=(
            "FACILITATION (5 min): Mention that the multi-agent Copilot Code Review engineering deep dive dropped LITERALLY YESTERDAY (Nov 30, 2026)! "
            "Ask Engineering leads: 'If AI writes 60% of the PR and 8 AI reviewers review it, what is the human senior engineer's job now?' Great debate starter!"
        ),
    )

    # SLIDE 11: AZURE SRE AGENT
    add_discussion_slide(
        prs,
        page_num=11,
        section_pill="PART A.2 · MICROSOFT FRONTIER (5 / 6)",
        pill_color=C_AMBER,
        title="Azure SRE Agent — Your 24/7 AI Reliability Teammate",
        subtitle="Microsoft Ignite 2026 · Native Teams Integration, Entra Agent ID, A2A & Multi-Cloud (AWS/GCP)",
        debate_badge="OPS AUTONOMY · ROOM DISCUSSION",
        debate_question="At 2:00 AM during a Harbor City manufacturing ERP or cloud gateway outage, which actions should an Azure SRE Agent execute autonomously—and where must it wake up an on-call human?",
        cards=[
            (
                "MICROSOFT AS CUSTOMER ZERO",
                "100+ Min → 4 Min Remediation",
                "11,000+ SRE Agents deployed across Microsoft (7× since Mar 2026 GA): 60% faster root-cause analysis, 61% proactive ops tasks, ~10% of millions of incidents resolved end-to-end."
            ),
            (
                "TEAMS + ENTRA AGENT ID",
                "@Mention It Like a Colleague",
                "Joins the Teams incident war room with its own Entra Agent ID and human sponsor—gathers logs, traces spikes in Grafana, and triggers workflows from Outlook, GitHub, or ADO."
            ),
            (
                "CROSS-TEAM A2A & MULTI-CLOUD",
                "Azure, AWS & Google Cloud",
                "Using the open Agent-to-Agent (A2A) protocol, an App SRE Agent can ask the Networking SRE Agent to inspect a gateway across team boundaries—each keeping its own RBAC."
            ),
        ],
        pharma_lens="Most enterprises don't fail from lack of monitoring—they drown in alert noise at 2 AM. SRE Agent reclaims 3–4 hours per major incident while preserving full Azure Activity Log & Agent 365 auditability.",
        news_hook="IN THE NEWS: Microsoft Ignite 2026 · Azure SRE Agent · Nov 17–18, 2026",
        speaker_notes=(
            "FACILITATION (5 min): Poll Ops & Infrastructure leads: 'Read-only triage at 2 AM? Restart a stalled container? Roll back a deployment? Modify a firewall rule?' "
            "Watch where the room draws the autonomy line—that exact boundary is how you design safe Agentic Operations."
        ),
    )

    # SLIDE 12: AGENTIC LOOP A.K.A. THREADLIGHT
    add_discussion_slide(
        prs,
        page_num=12,
        section_pill="PART A.2 · MICROSOFT FRONTIER (6 / 6)",
        pill_color=C_AMBER,
        title="Agentic Loop a.k.a. Threadlight — Pilot to Production",
        subtitle="Microsoft GBB Open-Source Pattern + Foundry Hosted Agents & Continuous Reflective Optimization",
        debate_badge="NO RIGHT ANSWER · DELIVERY DEBATE",
        debate_question="Industry-wide, ~80% of enterprise AI pilots never reach production. Is Contoso Pharma's biggest bottleneck choosing the right LLM—or building engineering discipline around specs, evals, and runtime controls?",
        cards=[
            (
                "WHAT THREADLIGHT IS",
                "Skills That Ship Real Agents",
                "An open-source Microsoft GBB skill library that guides GitHub Copilot from a business process → formal SPEC → working Microsoft Foundry Hosted Agent (GHCP SDK / MAF) with runtime controls."
            ),
            (
                "THE AGENTIC LOOP BRIDGE",
                "Observe → Evaluate → Optimize",
                "Pairs Threadlight's spec-driven build with Foundry's continuous improvement loop: production traces feed rubrics, Agent Optimizer tests prompt/skill diffs, and regressions are blocked."
            ),
            (
                "BUILT FOR PRODUCTION DAY 2",
                "No Throwaway Demo Loops",
                "Replaces fragile hand-rolled chat loops with durable Foundry Hosted Agents carrying Entra Agent ID, telemetry, rollback lineage, and Agent 365 governance from commit #1."
            ),
        ],
        pharma_lens="Stop building fragile POCs that have to be rewritten for security review. Threadlight + Agentic Loop lets Contoso Pharma IT go from business pain point to audited Foundry pilot in days, not quarters.",
        news_hook="PATTERN: aiappsgbb/threadlight-skills · Microsoft Foundry Hosted Agents & Optimizer",
        speaker_notes=(
            "FACILITATION (5 min): Close Part A with a crisp synthesis! Remind the CTO and team: "
            "Models change every 60 days; what compounds is YOUR Intelligence Layer (4 IQs) + YOUR Agentic Engineering Loop (Threadlight + Evals + Agent 365). "
            "Now pivot cleanly: 'Enough theory—let's open our live hackathon tenant and see Fabric IQ and Foundry IQ running end-to-end!'"
        ),
    )

    # =========================================================================
    # SLIDE 13: PART B — LIVE TECHNICAL DEEP DIVE BRIDGE
    # =========================================================================
    s13 = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s13)
    add_rect(s13, 0, 0, 13.333, 0.08, C_TEAL, rounded=False)
    add_pill(s13, 0.55, 0.30, 3.4, 0.32, "PART B · LIVE TECHNICAL DEEP DIVE", C_TEAL, C_BG_DARK, font_size=10)
    add_textbox(s13, 4.2, 0.32, 8.6, 0.30, "LIVE ON HACKATHON TENANT: contosopharma.onmicrosoft.com", font_size=10.5, color=C_AMBER, bold=True, align=PP_ALIGN.RIGHT)
    add_textbox(s13, 0.55, 0.72, 12.2, 0.55, "Two Live Streams · One Contoso Pharma Cold-Chain Crisis", font_size=26, color=C_CREAM, bold=True, font_name=FONT_HEAD)
    add_textbox(s13, 0.55, 1.24, 12.2, 0.40, "Scenario: Sterile Anaesthetic batch BATCH-26-102 (Harbor City) spikes to 11.4°C in transit (SHP-9002) with Tier-1 Hospital SLA pressure.", font_size=13.5, color=C_TEAL_LIGHT)

    # Left Column: Stream A
    add_rect(s13, 0.55, 1.85, 5.95, 4.95, C_CARD_DARK, border_color=C_TEAL, border_pt=1.5)
    add_pill(s13, 0.80, 2.05, 2.8, 0.32, "STREAM A · FABRIC IQ (30 MIN)", C_TEAL, C_BG_DARK, font_size=10)
    add_textbox(s13, 0.80, 2.50, 5.45, 0.40, "Structured & Real-Time Operational Truth", font_size=16, color=C_CREAM, bold=True, font_name=FONT_HEAD)
    stream_a_steps = [
        "1. Fabric Workspace + Schema-Enabled Lakehouse (7 Contoso Pharma Delta tables)",
        "2. Eventhouse (KQL) streaming ColdChainTelemetry + sensor anomalies",
        "3. Fabric IQ Ontology deployed via REST API (7 Entities, 7 Relationships)",
        "4. Deterministic 4-Hop Graph (GQL): Hospital ← Order → Shipment ← Batch → Plant",
        "5. Fabric Data Agent grounded on Ontology with curated AI Instructions",
        "6. Operations Agent detecting 12.6°C live spike & firing Teams alerts",
    ]
    for i, st in enumerate(stream_a_steps):
        add_textbox(s13, 0.85, 3.00 + i * 0.52, 5.4, 0.46, st, font_size=12, color=C_MUTED)
    add_textbox(s13, 0.80, 6.20, 5.45, 0.45, "Answers: WHAT broke, WHICH Tier-1 hospitals are hit, and WHICH plant made it?", font_size=11.5, color=C_TEAL_LIGHT, bold=True)

    # Right Column: Stream B
    add_rect(s13, 6.83, 1.85, 5.95, 4.95, C_CARD_DARK, border_color=C_AMBER, border_pt=1.5)
    add_pill(s13, 7.08, 2.05, 2.95, 0.32, "STREAM B · FOUNDRY IQ (30 MIN)", C_AMBER, C_BG_DARK, font_size=10)
    add_textbox(s13, 7.08, 2.50, 5.45, 0.40, "Governed SOPs, Multi-Agent & Guardrails", font_size=16, color=C_CREAM, bold=True, font_name=FONT_HEAD)
    stream_b_steps = [
        "1. Microsoft Foundry Project (Entra ID-only, zero static API keys)",
        "2. Azure AI Search Hybrid + Semantic Index over 5 Contoso Pharma SOPs",
        "3. Foundry IQ Knowledge Base (contoso-pharma-kb) + Fabric Data Agent tool",
        "4. Multi-Agent Supervisor coordinating Cold-Chain, GMP/QA & Supply Specialists",
        "5. Exact Citations: SOP-CC-001 (72h test), SOP-REG-009 (NHRA 24h / EMA 48h)",
        "6. Live Red-Team Test: Prompt-injection quarantine override BLOCKED!",
    ]
    for i, st in enumerate(stream_b_steps):
        add_textbox(s13, 7.13, 3.00 + i * 0.52, 5.4, 0.46, st, font_size=12, color=C_MUTED)
    add_textbox(s13, 7.08, 6.20, 5.45, 0.45, "Answers: WHAT do GMP/NHRA rules mandate, and HOW do we act safely?", font_size=11.5, color=C_AMBER, bold=True)

    add_footer(s13, 13)
    set_notes(s13, (
        "LIVE DEMO TRANSITION: Switch screens to browser (app.fabric.microsoft.com -> ws-pharma-demo-fabric-iq) for Stream A, "
        "then VS Code + ai.azure.com for Stream B.\n"
        "Show the exact bridge prompt at the end of Stream A: ask the Fabric Data Agent about SOP-CC-001 -> it knows the operational data "
        "but NOT the SOP PDF -> switch to Stream B Foundry IQ where the Supervisor Agent answers both with citations and blocks the live prompt-injection override!"
    ))

    # =========================================================================
    # SLIDE 14: HANDS-ON LAUNCH & GITHUB GOLDEN TICKET
    # =========================================================================
    s14 = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s14)
    add_rect(s14, 0, 0, 13.333, 0.08, C_CORAL, rounded=False)
    add_pill(s14, 0.55, 0.30, 3.6, 0.32, "HANDS-ON LABS · TAKE IT FURTHER", C_CORAL, C_WHITE, font_size=10)
    add_textbox(s14, 0.55, 0.72, 12.2, 0.55, "Your Lab Kit Is Live — Let’s Build Together", font_size=28, color=C_CREAM, bold=True, font_name=FONT_HEAD)

    # Closing provocation
    add_rect(s14, 0.55, 1.42, 12.23, 1.15, C_CORAL_BG, border_color=C_CORAL, border_pt=2.0)
    add_textbox(
        s14, 0.80, 1.52, 11.75, 0.95,
        "CLOSING QUESTION FOR THE ROOM:  “Which ONE real pharmaceutical IT workflow (Manufacturing, Cold-Chain QA, IT Ops, or Security) should we take from hackathon to a governed production pilot in the next 60 days?”",
        font_size=15.5, color=C_WHITE, bold=True, font_name=FONT_HEAD, anchor=MSO_ANCHOR.MIDDLE
    )

    # 3 Launch Step Cards
    step1_body = (
        "1. Scan the QR code below (or click the link in Presenter View)\n"
        "2. Sign in with GitHub to join the workshop org & activate Copilot\n"
        "3. Open Codespaces or VS Code Agent Mode"
        if golden_ticket_url
        else "1. Download VS Code & sign in to GitHub\n2. Open your facilitator's Golden Ticket link to activate GitHub Copilot\n3. Enable Copilot Chat in Agent Mode\n\nGuide: onboarding/01-vscode-and-copilot-setup.md"
    )
    launch_cards = [
        ("STEP 1 · COPILOT LICENSE", "Redeem GitHub Golden Ticket", step1_body),
        ("STEP 2 · CLONE & SIGN IN", "Open Hackathon Tenant", "Repo:\ngithub.com/threadkeeper/ai-immersion-session\n\nTenant: contosopharma.onmicrosoft.com\nUsers: hackuser01 .. hackuser10 (cards provided)\nWorkspaces: ws-pharma-01..10-fabric-iq"),
        ("STEP 3 · PICK YOUR STREAM", "Fabric IQ · Foundry IQ · Copilot", "• Stream A: stream-a-fabric-iq/\n  Lakehouse → Eventhouse → Ontology → Data & Ops Agents\n• Stream B: stream-b-foundry-iq/\n  SOP Index → Foundry IQ KB → Multi-Agent → Guardrails\n• Stream C: stream-c-copilot-vs-claude/\n  MCPs + Skills (Neon vs Opus) → 5-Slide Deck & Fabric App"),
    ]
    cw = 3.88
    gap = 0.295
    for idx, (k, h, b) in enumerate(launch_cards):
        cx = 0.55 + idx * (cw + gap)
        accent = [C_TEAL, C_AMBER, C_CORAL][idx]
        add_rect(s14, cx, 2.85, cw, 3.85, C_CARD_DARK, border_color=accent, border_pt=1.5)
        add_pill(s14, cx + 0.20, 3.05, 2.45, 0.30, k, accent, C_BG_DARK if idx < 2 else C_WHITE, font_size=9.5)
        title_box = add_textbox(s14, cx + 0.20, 3.44, cw - 0.40, 0.36, h, font_size=14.5, color=C_CREAM, bold=True, font_name=FONT_HEAD)
        if idx == 0 and golden_ticket_url:
            title_box.text_frame.paragraphs[0].runs[0].hyperlink.address = golden_ticket_url
            add_textbox(s14, cx + 0.20, 3.82, cw - 0.40, 0.85, b, font_size=10, color=C_MUTED)
            try:
                import qrcode
                qr = qrcode.QRCode(
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=10,
                    border=2,
                )
                qr.add_data(golden_ticket_url)
                qr.make(fit=True)
                img = qr.make_image(fill_color="#0B1F26", back_color="#FFFFFF")
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                buf.seek(0)
                s14.shapes.add_picture(buf, Inches(cx + 0.99), Inches(4.70), width=Inches(1.90), height=Inches(1.90))
            except ImportError:
                add_textbox(s14, cx + 0.20, 5.20, cw - 0.40, 0.90, "(Install qrcode[pil] to auto-embed QR image)", font_size=9.5, color=C_AMBER)
        else:
            add_textbox(s14, cx + 0.20, 3.96, cw - 0.40, 2.55, b, font_size=11.5, color=C_MUTED)

    add_footer(s14, 14)
    notes_extra = f"\n\nPRIVATE GOLDEN TICKET LINK (DO NOT SHARE PUBLICLY): {golden_ticket_url}" if golden_ticket_url else ""
    set_notes(s14, (
        "WRAP-UP & HACKATHON HANDOFF (5 min): Hand out the attendee credential cards (hackuser01..hackuser10) and display the GitHub Golden Ticket QR code / URL. "
        "Capture the CTO & leadership team's top 1–2 candidate workflows for a 60-day Threadlight / Microsoft IQ pilot before closing the room!"
        + notes_extra
    ))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Generated {len(prs.slides)}-slide interactive deck -> {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build interactive Contoso Pharma AI Immersion PowerPoint deck")
    parser.add_argument("--golden-ticket-url", default="", help="Optional private GitHub Golden Ticket URL to embed with a QR code on Slide 14 (local gitignored PPTX only)")
    parser.add_argument("--output", default=str(Path(__file__).resolve().parent / "Contoso-Pharma-AI-Immersion-Frontier-Session.pptx"))
    args = parser.parse_args()
    build_presentation(Path(args.output), golden_ticket_url=args.golden_ticket_url)
