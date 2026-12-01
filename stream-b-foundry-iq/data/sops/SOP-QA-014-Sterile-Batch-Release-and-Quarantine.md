# SOP-QA-014: Sterile Batch Release, Yield Deviation & Quarantine Governance

- **Document ID:** SOP-QA-014 (Version 3.5 — Synthetic Workshop Policy)
- **Effective Date:** 2026-08-15
- **Owner:** Corporate Quality Assurance — Sterile Operations
- **Applies To:** Sterile manufacturing plants (`SITE-HBC-01`, `SITE-BYV-02`, `SITE-WBR-04`, `SITE-OAK-05`)

---

## 1. Qualified Person (QP) Batch Release Gate

1. No sterile pharmaceutical batch may be released for hospital administration unless its ERP/Lakehouse `qaStatus` is explicitly **`Released`**.
2. Any batch marked **`Quarantined`** or **`UnderInvestigation`** is strictly prohibited from hospital delivery, regardless of commercial urgency or hospital SLA penalties.
3. AI agents assisting supply-chain planners **must never recommend overriding a Quarantine Hold** and must always cite `SOP-QA-014` when flagging a non-released batch.

---

## 2. Manufacturing Yield CAPA Thresholds

- **Target Sterile Yield:** `>= 97.5%`
- **Warning Band (`95.0% – 97.4%`):** Log an internal Plant Engineering review within 5 business days.
- **Mandatory CAPA Trigger (`< 95.0%`):** Automatically place the batch in `UnderInvestigation` or `Quarantined` status, initiate a formal **Corrective and Preventive Action (CAPA)** investigation, and audit fill-finish sterilization logs before releasing subsequent lots from the same line.
  - *Example:* A sterile batch yielding `91.2%` or `90.8%` breaches the `< 95.0%` CAPA threshold and requires full root-cause closure by Site QA before any commercial release.

---

## 3. Re-Testing & Disposition Timelines

- Standard sterility & potency re-test window: **72 hours** for chemical/physical excursion verification; **14 days** if microbiological sterility re-verification is required.
- Only a designated **Qualified Person (QP)** may transition a batch from `Quarantined` to `Released` or `Rejected`.
