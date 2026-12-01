# Multi-Hop Fabric Graph (GQL) Queries — Contoso Pharma Ontology

Once `ContosoPharmaSupplyChainOntology` finishes building its underlying Fabric Graph database (typically 5–15 minutes after ontology creation), open the **Graph Query** editor in Microsoft Fabric and run these queries.

> **Why this matters for the live demo:** Notice how multi-hop traversals from `HospitalCustomer ← CustomerOrder → Shipment ← ProductionBatch → ManufacturingSite` stay concise, auditable, and deterministic—unlike brittle 6-table SQL joins or ungrounded LLM guesses.

---

## Query 1: Blast-Radius Trace for Cold-Chain Excursions (4 Hops)

Find every hospital affected by a cold-chain temperature excursion, tracing all the way back to the manufacturing site and batch QA status:

```gql
MATCH (h:HospitalCustomer)<-[:ordered_by]-(o:CustomerOrder)-[:fulfilled_by]->(s:Shipment)<-[:shipped_in]-(b:ProductionBatch)-[:manufactured_at]->(m:ManufacturingSite)
WHERE s.excursionFlag = 'YES'
RETURN
    h.customerName AS Hospital,
    h.tier AS Tier,
    o.orderId AS OrderId,
    o.priorityLevel AS Priority,
    s.shipmentId AS ShipmentId,
    s.maxRecordedTempC AS MaxTempC,
    b.batchId AS BatchId,
    b.qaStatus AS QAStatus,
    m.siteName AS ManufacturingSite
ORDER BY s.maxRecordedTempC DESC
```

---

## Query 2: Quarantine Impact by Distribution Hub (3 Hops)

Identify all distribution hubs currently holding or routing shipments linked to batches under QA quarantine or investigation:

```gql
MATCH (b:ProductionBatch)-[:shipped_in]->(s:Shipment)-[:routed_through]->(d:DistributionHub)
WHERE b.qaStatus IN ['Quarantined', 'UnderInvestigation']
RETURN
    d.hubName AS Hub,
    d.region AS Region,
    b.batchId AS BatchId,
    b.qaStatus AS QAStatus,
    s.shipmentId AS ShipmentId,
    s.carrierName AS Carrier,
    s.status AS ShipmentStatus
```

---

## Query 3: Critical Cold-Chain Products Manufactured in North Region (3 Hops)

Trace sterile cold-chain products manufactured at Harbor City or Bayview sites through their active batches and distribution hubs:

```gql
MATCH (p:Product)<-[:batch_of_product]-(b:ProductionBatch)-[:manufactured_at]->(m:ManufacturingSite),
      (b)-[:shipped_in]->(s:Shipment)-[:routed_through]->(d:DistributionHub)
WHERE m.country = 'North Region' AND p.coldChainRequired = 'YES'
RETURN
    m.city AS PlantCity,
    p.productName AS Product,
    p.maxTempC AS MaxAllowedTempC,
    b.batchId AS BatchId,
    s.shipmentId AS ShipmentId,
    s.maxRecordedTempC AS RecordedTempC,
    d.hubName AS DistributionHub
ORDER BY s.maxRecordedTempC DESC
```

---

## Query 4: Carrier Risk Summary (Aggregation)

Count shipments and cold-chain excursions per logistics carrier:

```gql
MATCH (b:ProductionBatch)-[:shipped_in]->(s:Shipment)
RETURN
    s.carrierName AS Carrier,
    count(s) AS TotalShipments,
    sum(CASE WHEN s.excursionFlag = 'YES' THEN 1 ELSE 0 END) AS ExcursionCount
ORDER BY ExcursionCount DESC
```
