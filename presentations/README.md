# Presentations — Contoso Pharma AI Immersion Session

This folder contains the interactive executive slide deck and its reproducible Python generator for the **2-hour AI Immersion Session**.

## Files

- **[`build_deck.py`](./build_deck.py)** — Reproducible `python-pptx` generator for the 14-slide 16:9 widescreen interactive presentation with built-in **Facilitator Speaker Notes** on every slide.
- **`Contoso-Pharma-AI-Immersion-Frontier-Session.pptx`** *(gitignored)* — Generated locally so facilitators can safely embed a private GitHub Golden Ticket URL and QR code on Slide 14 without ever exposing invitation links in the public repository.

### Generate Locally

```powershell
# Clean template deck (no invitation link)
uv run --with python-pptx python presentations/build_deck.py

# Facilitator deck with private Golden Ticket link + auto-generated QR code on Slide 14 (stays local & gitignored!)
uv run --with python-pptx --with "qrcode[pil]" python presentations/build_deck.py --golden-ticket-url "https://YOUR-PRIVATE-GOLDEN-TICKET-LINK"
```

---

## Deck Blueprint (Designed for High Engagement — Zero Passive Monologues)

| Slide | Section | Topic | Discussion Trigger |
|---|---|---|---|
| **01** | Title | Contoso Pharma AI Immersion — From "Break or Breach" to the Frontier Enterprise | Framing |
| **02** | Opener | Ground Rules & CrowdStrike's "Break or Breach" Phase (Nov 2026) | Machine-speed patch vs breach risk |
| **03** | Part A.1 (IQ 1/4) | **Work IQ** — Collaboration & Work Activity Signals | Helpful context vs employee surveillance *(No Right Answer)* |
| **04** | Part A.1 (IQ 2/4) | **Fabric IQ** — Unified Data, Ontology & Real-Time Operations | Conflicting KPI definitions under autonomous agents |
| **05** | Part A.1 (IQ 3/4) | **Foundry IQ** — Governed Knowledge Bases & Agentic Retrieval | Who owns accountability for an outdated SOP? *(No Right Answer)* |
| **06** | Part A.1 (IQ 4/4) | **Web IQ** — Live Grounded External Signals via MCP | Blending public web signals with GMP data |
| **07** | Part A.2 (Frontier 1/6) | **Autopilot** — Cloud-Hosted Digital Teammate | Giving an agent its own corporate email & calendar *(No Right Answer)* |
| **08** | Part A.2 (Frontier 2/6) | **Agent 365 Business Analytics** — AI Observability & FinOps | Proving AI ROI in real dollars vs tolerating shadow AI |
| **09** | Part A.2 (Frontier 3/6) | **Project Perception** — Red/Blue/Green & Guardian Agents | Human-speed defense vs <3-hour autonomous attacks |
| **10** | Part A.2 (Frontier 4/6) | **GitHub Copilot Fusion & Review Agent** — Multi-Model Orchestration | Shrinking PR boards vs silent AI tech-debt *(No Right Answer)* |
| **11** | Part A.2 (Frontier 5/6) | **Azure SRE Agent** — Teams Teammate, A2A & Autonomous RCA | 2:00 AM production autonomy boundaries |
| **12** | Part A.2 (Frontier 6/6) | **Agentic Loop a.k.a. Threadlight** — Specs, Skills & Production Loops | Why 80% of pilots stall after demo day *(No Right Answer)* |
| **13** | Part B Bridge | **Live Technical Deep Dive** — Stream A (Fabric IQ) & Stream B (Foundry IQ) | Live demo walkthrough on the workshop tenant |
| **14** | Action | **Hands-On Launch & GitHub Golden Ticket** | Which ONE Contoso Pharma workflow ships in 60 days? |

---

## Public Sources & References

All product facts and architecture content in this deck are grounded exclusively in publicly available **Microsoft Learn**, **Microsoft Official Blog**, **Microsoft Security Blog**, **Microsoft Ignite 2026**, **GitHub Blog**, and public industry commentary. See [`../ToDo.md`](../ToDo.md) for pre-session facilitator readiness steps.
