# Onboarding Step 1: VS Code, GitHub Account & GitHub Golden Ticket

Follow these steps to get your laptop ready for the **Contoso Pharma IT AI Immersion Session** labs. Expect this to take **10–15 minutes**.

---

## 1. Install Prerequisites

### A. Visual Studio Code
1. Download and install **Visual Studio Code** from [code.visualstudio.com](https://code.visualstudio.com/).
2. Verify installation by opening VS Code and checking the version (`Help → About`).

### B. Git & Python (or `uv`)
1. **Git**: Install from [git-scm.com](https://git-scm.com/downloads) if `git --version` does not work in your terminal.
2. **Python 3.11+**: Install from [python.org](https://www.python.org/downloads/) (check **"Add python.exe to PATH"** on Windows) **or** install `uv` from [docs.astral.sh/uv](https://docs.astral.sh/uv/).
3. **Azure CLI**: Install from [learn.microsoft.com/cli/azure/install-azure-cli](https://learn.microsoft.com/cli/azure/install-azure-cli) (required for Stream B Python scripts).

> **Tip (Zero Local Setup Option):** If corporate laptop policies restrict local installs, you can run the entire Stream B lab in **GitHub Codespaces** directly in your browser—click **Code → Codespaces → Create codespace on main** on the repository page! Stream A runs primarily in the browser inside **Microsoft Fabric** (`app.fabric.microsoft.com`).

---

## 2. Create or Sign In to Your GitHub Account

1. Go to [github.com](https://github.com) and sign in with your personal or work GitHub account (or create a free account in 2 minutes).
2. Confirm your email address so you can redeem your Copilot license.

---

## 3. Redeem Your GitHub Golden Ticket (GitHub Copilot License)

Your facilitator will distribute a **GitHub Golden Ticket** link / invite code at the start of the session so every attendee has full access to **GitHub Copilot** (including Agent Mode, Copilot Chat, and multi-model selection) for the workshop.

1. Open the **GitHub Golden Ticket** redemption URL provided by your facilitator (or scan the QR code shown on screen).
2. Sign in to GitHub if prompted and click **Accept / Redeem Ticket**.
3. Verify your active Copilot entitlement at [github.com/settings/copilot](https://github.com/settings/copilot).
   - You should see an active Copilot license granted by the workshop organization.

---

## 4. Install Essential VS Code Extensions

Open VS Code, press `Ctrl+Shift+X` (`Cmd+Shift+X` on macOS), and install:

1. **GitHub Copilot** (`GitHub.copilot`) — automatically installs **GitHub Copilot Chat** (`GitHub.copilot-chat`)
2. **Python** (`ms-python.python`)
3. **Jupyter** (`ms-toolsai.jupyter`)
4. **Azure Resources** (`ms-azuretools.vscode-azureresourcegroups`)

### Sign In to GitHub Copilot in VS Code
1. Click the **Accounts** icon (bottom-left of VS Code) → **Sign in with GitHub**.
2. Complete browser authentication and authorize Visual Studio Code.
3. Click the **Copilot icon** in the top title bar (or press `Ctrl+Alt+I`) to open **Copilot Chat**.
4. Switch the mode selector at the bottom of Copilot Chat to **Agent** and confirm you receive a reply to:
   > `Say "Ready for Contoso Pharma AI Immersion" and list the files in this workspace.`

---

## 5. Clone the Workshop Repository

Open a terminal in VS Code (`Ctrl+`` `) and run:

```bash
git clone https://github.com/threadkeeper/ai-immersion-session.git
cd ai-immersion-session
```

Open the cloned folder in VS Code (`File → Open Folder → ai-immersion-session`).

---

## ✅ Verification Checklist

Before moving to Step 2, confirm:
- [ ] VS Code is installed and open on `ai-immersion-session`
- [ ] GitHub Golden Ticket is redeemed and Copilot Chat responds in VS Code
- [ ] `git --version` and `az --version` work (or you are using GitHub Codespaces)

➡️ **Next:** [Step 2: Hackathon Tenant Sign-In & Portal Access](./02-hackathon-tenant-access.md)
