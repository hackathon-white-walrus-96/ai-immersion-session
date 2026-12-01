# Lab 03 (Use Case 2): Vibe-Code a Microsoft Fabric Web App From an Existing Excel Sheet

**Estimated Time:** 35 minutes  
**End Goal:** Turn a multi-sheet operational Excel workbook into a **browser-based Microsoft Fabric web app** where attendees:
1. **Authenticate in the browser** with their hackathon Entra ID tenant user (`hackuser<NN>@contosopharma.onmicrosoft.com`)
2. **Capture new operational records** (replacing manual Excel row entry!)
3. **Run an automated transformation pipeline** (Budget Variance, Compliance Score, Risk Tier, Cost-per-Unit)
4. **Sync captured & transformed data to Microsoft Fabric OneLake / Lakehouse** and **view an interactive live report** right in the browser (plus materialize to a Fabric Delta table!)
5. **Vibe-code new features** using GitHub Copilot (**Gemini 4 Neon** vs **Claude Opus**)!

---

## 1. Inspect the Starting Excel Workbook

Every enterprise has mission-critical processes still trapped in emailed Excel spreadsheets. Open our synthetic, multi-branch operational workbook:

```
stream-c-copilot-vs-claude/use-case-2-fabric-excel-app/data/contoso_fleet_depot_operations.xlsx
```

It contains **3 realistic worksheets**:
1. **`Monthly_Captures`** — 18 branch/depot operational intake records (`CaptureId`, `CaptureDate`, `Branch`, `Region`, `AssetUnitId`, `Category`, `UnitsHandled`, `PlannedBudgetUSD`, `ActualSpendUSD`, `OnTimeDeliveryPct`, `IncidentCount`, `Notes`, `CapturedBy`)
2. **`Branch_Targets`** — Monthly targets & thresholds per branch (`TargetBudgetUSD`, `MinOnTimePct`, `MaxIncidents`)
3. **`Executive_Rollup`** — Manual summary formulas that analysts used to copy-paste every Friday!

*(Tip: Want to test with your own spreadsheet later? The app includes an **Upload Any `.xlsx`** button and Copilot can adapt the schema in seconds!)*

---

## 2. Launch the Working Starter App (2 Minutes)

Open a terminal in VS Code (or your Copilot CLI window):

```powershell
cd stream-c-copilot-vs-claude\use-case-2-fabric-excel-app\app
uv run --with-requirements requirements.txt uvicorn server:app --reload --port 8080
```

*(Using standard `python` instead of `uv`? Run `pip install -r requirements.txt` and then `python -m uvicorn server:app --reload --port 8080`.)*

Open your browser to **[http://localhost:8080](http://localhost:8080)**!

---

## 3. Test the End-to-End Flow in Your Browser

### Step A: Authenticate with Your Hackathon Tenant User
1. Click **"Sign in with Hackathon Tenant (Entra ID)"** in the top-right header.
2. Choose **Sign in via Entra Device Code** (zero Entra App Registration required!) — the app displays a live Microsoft login code and link (`https://microsoft.com/devicelogin`).
3. Sign in inside an **InPrivate** window using your hackathon account (`hackuser<NN>@contosopharma.onmicrosoft.com` or your workshop admin account).
4. Watch the top-right badge update with your real **Microsoft Entra Display Name & UPN** — every row you capture is now stamped with your verified identity, and the app holds a live **OneLake / Fabric Bearer Token**!

> *(Already signed in via `az login --tenant ...` in your terminal? Click **"Use Active Azure CLI Session"** for instant 1-click sign-in!)*

### Step B: Capture New Data (Replacing Excel Entry)
1. Click the **Capture Data** tab.
2. Enter a realistic new branch record (for example: Branch = `Harbor City Depot`, Category = `Cold-Chain Fleet`, Units = `4200`, Planned Budget = `38000`, Actual Spend = `44500`, On-Time % = `91.2`, Incidents = `2`, Notes = `Compressor fault on cold van #14`).
3. Click **Submit & Transform**.

### Step C: Inspect the Automated Transformation & Live Report
1. Switch to the **Live Report & Analytics** tab.
2. See how the transformation engine (`transform.py`) automatically joined `Branch_Targets` and computed:
   - **`BudgetVarianceUSD`** and **`BudgetVariancePct`**
   - **`CostPerUnitUSD`**
   - **`ComplianceScore`** (0–100 composite score)
   - **`RiskTier`** (`GREEN` / `AMBER` / `RED` based on budget overrun, on-time SLA breach, and incident count)
3. Filter by **Branch** or **Risk Tier**, inspect the interactive **Budget vs Actual** & **Risk Distribution** charts, and verify your new row appears at the top stamped with your Entra UPN!

### Step D: Sync to Microsoft Fabric OneLake & Materialize as a Delta Table
1. On the **Fabric Sync** panel, enter your Fabric Workspace Name (`ws-pharma-<NN>-fabric-iq`) and Lakehouse Name (`Contoso_Pharma_Lakehouse`).
2. Click **"Sync Transformed Data to Fabric OneLake"**.
3. The app uploads `transformed_operations.csv` directly into your Lakehouse under:
   ```
   Files/captured_operations/transformed_operations.csv
   ```
   using the **OneLake DFS REST API** authenticated with your live Entra ID token!
4. *(Optional Fabric Bonus)* Import [`fabric-notebook/03_load_app_captures_to_delta.ipynb`](../use-case-2-fabric-excel-app/fabric-notebook/03_load_app_captures_to_delta.ipynb) into your Fabric workspace and click **Run all** to promote the synced file into a governed **Direct Lake Delta table (`dbo.captured_branch_operations`)** ready for Power BI!

---

## 4. Now Vibe-Code It! (Compare **Gemini 4 Neon** vs **Latest Claude Opus**)

This is where attendees experience the true power of GitHub Copilot Agent Mode. Pick 1–2 customization challenges below and let Copilot build them live (watch the browser reload automatically!):

### Vibe-Code Prompt 1 (Try with **Gemini 4 Neon** — Fast UI + Business Rule Change)
```prompt
In stream-c-copilot-vs-claude/use-case-2-fabric-excel-app/app/, update the transformation logic in transform.py and the UI in static/index.html to:
1. Add a "Shift" field (Day / Night / Weekend) to the capture form and Excel export.
2. Add an automated "ActionRequired" column in transform.py that flags "Escalate to Regional Manager" whenever RiskTier is RED or IncidentCount >= 2.
3. Add a "Download Transformed Excel (.xlsx)" button on the Report tab so users can still export clean Excel reports for legacy stakeholders.
Keep the UI clean using the claude-executive-craft skill and verify the FastAPI app starts without errors.
```

### Vibe-Code Prompt 2 (Switch to **Latest Claude Opus** — Architecture & Fabric Power-Up)
```prompt
Review stream-c-copilot-vs-claude/use-case-2-fabric-excel-app/app/server.py and add:
1. Server-side Pydantic validation preventing negative budgets or On-Time percentages outside 0-100%.
2. A "/api/anomalies" endpoint that surfaces the top 3 highest-risk branches with a plain-English root-cause summary card on the Report tab.
3. A unit test file tests/test_transform.py verifying GREEN, AMBER, and RED risk tier calculations, and run pytest to verify all tests pass.
```

---

## 🎉 Stream C Complete!

Look at what you built in under 60 minutes using **GitHub Copilot** (App/CLI or VS Code) as a direct enterprise alternative to Claude:
- Connected **Work IQ**, **Draw.io**, **Microsoft Learn**, **Context7**, and **PowerPoint** MCPs
- Executed a **classic `.claude/skills/` skill** natively alongside `.github/skills/`
- Benchmarked **Gemini 4 Neon** vs **latest Claude Opus** inside one enterprise license
- Walked away with a **custom 5-slide Frontier deck** AND a **live, Entra-authenticated Fabric Excel-to-App solution**!
