# Exercise 05: Real-Time Operations Agent (Fabric IQ)

**Estimated Time:** 15 minutes  
**Goal:** Configure a Microsoft Fabric **Operations Agent** connected to your `ContosoColdChainEH` Eventhouse to continuously monitor streaming cold-chain sensor readings, detect excursions or low-confidence anomalies against business rules, and emit proactive alerts.

---

## Step 1: Create the Operations Agent

1. In your workspace (`ws-pharma-<NN>-fabric-iq`), click **+ New item** → select **Operations agent** (under Real-Time Intelligence / Fabric IQ).
2. Name it: **`Contoso_ColdChain_Ops_Agent`** and click **Create**.

---

## Step 2: Connect Streaming Data & Define Monitoring Rules

1. Under **Data sources**, select **Add data source** → choose your **`ContosoColdChainEH`** Eventhouse → select the **`ColdChainTelemetry`** table.
2. In **Business goals & instructions**, paste the following operational monitoring specification:

```text
Monitor the ColdChainTelemetry stream for Contoso Pharma cold-chain pharmaceutical shipments.

Raise an immediate HIGH-PRIORITY alert whenever ANY of the following conditions occur:
1. Temperature Excursion: TemperatureC > 8.0°C (breach of 2°C–8°C cold-chain threshold).
2. Freezing Risk: TemperatureC < 2.0°C (risk of biologic / sterile emulsion freezing).
3. Sensor Integrity Anomaly: ConfidenceScore < 0.70 (possible logger tampering or probe drift).

For every alert, include:
- ShipmentId, BatchId, SensorId, and RouteSegment
- Measured TemperatureC and ConfidenceScore
- Recommended immediate action: Place batch on QA Quarantine Hold per SOP-CC-001 and notify the Harbor City QA Duty Officer.
```

3. Under **Actions**, configure an alert destination:
   - Choose **Microsoft Teams** (if Teams is active in your hackathon profile) **or** **Email / Activator Log** to observe alert output directly in the Operations Agent monitor.
4. Click **Save** and **Start / Activate** the Operations Agent.

---

## Step 3: Trigger & Observe a Live Anomaly

1. Open your **`01_load_eventhouse_telemetry`** notebook (or KQL Queryset in `ContosoColdChainEH`) and run the final cell (**Inject Live Excursion Event**) to append a fresh anomaly record for `SHP-9002` at `12.6°C` with `ConfidenceScore = 0.38`.
2. Return to **`Contoso_ColdChain_Ops_Agent`** → open the **Monitor / Runs** tab.
3. Observe the Operations Agent:
   - Detect the live excursion within seconds
   - Reason over your business rules
   - Emit a structured alert with Batch ID, Route Segment, and SOP-CC-001 quarantine recommendation!

---

## 🎉 Stream A Complete!

You have built a complete **Microsoft Fabric IQ** operational intelligence layer:
- Unified batch + streaming data in **OneLake** (`Contoso_Pharma_Lakehouse` + `ContosoColdChainEH`)
- Governed **Ontology + Graph** (`ContosoPharmaSupplyChainOntology`)
- Natural-language **Fabric Data Agent** (`Contoso_SupplyChain_Data_Agent`)
- Proactive **Operations Agent** (`Contoso_ColdChain_Ops_Agent`)

➡️ **Ready to connect unstructured regulatory SOPs & multi-agent orchestration?**  
Proceed to **[Stream B — Microsoft Foundry IQ](../../stream-b-foundry-iq/README.md)**!
