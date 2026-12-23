# PO decision rules (Product Owner, 2026-12-23)

These rules replace the escalation list in the reviewer disposition on 7e8fc6b. Claude makes routine engineering decisions itself within the approved constraints.

| # | Topic | PO rule | How Claude applies it |
|---|---|---|---|
| 1 | Product scope change | Allowed if it makes the product better, but the PO decides | Claude proposes the change with its rationale and marks it **PO DECISION**. Nothing is merged before the PO approves. |
| 2 | Spending / ordering | PO approval is required every time | Applies to every purchase, PCB order, JLC BOM upload, RFQ and paid service. |
| 3 | External disclosure | **Forbidden** to send project files or project information out of the company. Updated 2026-12-23: Claude **may search for and download** public documents (datasheets, drawings, STEP models, application notes) | Outbound: nothing about the project leaves the company; vendor/manufacturer enquiries stay cancelled. Inbound: Claude searches and downloads public vendor documents itself, without accounts, passwords or payment, and stores them in the repo with their source URL. The ChatGPT Independent Reviewer is the PO's own channel and stays allowed. |
| 4 | Gates (energization, release) | Claude may edit gate documents (criteria, checklists, `RELEASE_GATES.md`); PO confirmed option (ก) on 2026-12-23 | Changing any gate status to GO needs PO approval. Current status unchanged: PCB fabrication, energization, fault injection, 230 VAC and production release = NO-GO. |
