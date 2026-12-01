# Onboarding Step 2: Hackathon Tenant Sign-In & Portal Access

For today's labs, we are using a dedicated Microsoft Azure & Microsoft Fabric hackathon tenant so you can build freely without waiting on corporate subscription approvals or touching production Contoso Pharma environments.

> **Important:** Always open hackathon portals in an **InPrivate / Incognito browser window** (or a separate Edge/Chrome profile) so your corporate Contoso Pharma Microsoft 365 credentials do not collide with the hackathon tenant!

---

## 1. Your Hackathon Credentials

Your facilitator will hand you your assigned attendee number (**01 through 10**):

| Setting | Value |
|---|---|
| **Tenant Domain** | `contosopharma.onmicrosoft.com` |
| **Username (UPN)** | `hackuser<NN>@contosopharma.onmicrosoft.com` (e.g., `hackuser01@contosopharma.onmicrosoft.com`) |
| **Password** | Provided on your attendee card / facilitator handout |
| **Your Fabric Workspace** | `ws-pharma-<NN>-fabric-iq` (pre-created and assigned to the shared Fabric capacity!) |
| **Shared Azure Resource Group** | `rg-pharma-ai-immersion` |

---

## 2. Sign In to Microsoft Fabric (Stream A)

1. Open a new **InPrivate / Incognito** browser window.
2. Navigate to **[https://app.fabric.microsoft.com](https://app.fabric.microsoft.com)**.
3. Sign in with `hackuser<NN>@contosopharma.onmicrosoft.com` and your assigned password.
4. If prompted about MFA registration or "Stay signed in?", follow the prompts (select **Skip for now** if MFA grace period is enabled, or complete setup).
5. In the left navigation bar, select **Workspaces** and confirm you see:
   - **`ws-pharma-<NN>-fabric-iq`** (your personal sandbox workspace — you are **Admin**)
   - **`ws-pharma-demo-fabric-iq`** (the instructor's live reference workspace — you have **Viewer** access to inspect the finished ontology and data agent)

---

## 3. Sign In to Microsoft Foundry & Azure CLI (Stream B)

### Browser Portal
1. In the same InPrivate browser window, open **[https://ai.azure.com](https://ai.azure.com)** (Microsoft Foundry).
2. Confirm the top-right directory shows the hackathon tenant (`contosopharma.onmicrosoft.com`).
3. Open the shared project inside **`rg-pharma-ai-immersion`**.

### Local Terminal (Azure CLI)
In VS Code's terminal, sign in to the hackathon tenant:

```powershell
az login --tenant contosopharma.onmicrosoft.com
```

Verify your active account and resource group:

```powershell
az account show --query "{subscription:name, user:user.name, tenant:tenantId}" -o table
az resource list --resource-group rg-pharma-ai-immersion --query "[].{Name:name, Type:type, Location:location}" -o table
```

### Configure `.env` for Stream B
Copy `.env.sample` to `.env` and fill in the shared endpoints printed by your facilitator (or fetch them directly via Azure CLI):

```powershell
Copy-Item .env.sample .env
```

---

## ✅ Ready to Build!

Pick your stream (or complete both!):
- **Stream A (Data, Ontology, Graph, Data Agent & Operations Agent):** [Start Stream A — Fabric IQ](../stream-a-fabric-iq/README.md)
- **Stream B (Knowledge Bases, SOP Grounding, Multi-Agent & Guardrails):** [Start Stream B — Foundry IQ](../stream-b-foundry-iq/README.md)
