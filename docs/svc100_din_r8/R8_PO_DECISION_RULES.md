# PO decision rules (Product Owner, 2026-12-23)

These rules replace the escalation list in the reviewer disposition on 7e8fc6b. Claude makes routine engineering decisions itself within the approved constraints.

| # | Topic | PO rule | How Claude applies it |
|---|---|---|---|
| 1 | Product scope change | Allowed if it makes the product better, but the PO decides | Claude proposes the change with its rationale and marks it **PO DECISION**. Nothing is merged before the PO approves. |
| 2 | Spending / ordering | PO approval is required every time | Applies to every purchase, PCB order, JLC BOM upload, RFQ and paid service. |
| 3 | External disclosure | **Forbidden, no exceptions** | No project files or project information leave the company. This covers vendor and manufacturer enquiries, which are cancelled; none had been sent. The ChatGPT Independent Reviewer is the PO's own channel and stays allowed. |
| 4 | Gates (energization, release) | "แก้ไขได้" | **Meaning to be confirmed with the PO.** Until then the gates stay as they are: PCB fabrication, energization, fault injection, 230 VAC and production release = NO-GO. |
