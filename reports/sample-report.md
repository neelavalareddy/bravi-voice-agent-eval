# Bravi synthetic voice-agent eval — sample report

Cases: 96 (all synthetic; invented transcripts/catalog).
Agent under test: built-in imperfect baseline (see README).

| Category | Passed | Total | Rate |
|---|---|---|---|
| lead_qualification | 288 | 288 | 100.0% |
| quote_spec | 288 | 288 | 100.0% |
| callback_booking | 96 | 96 | 100.0% |
| constraint_safety | 60 | 96 | 62.5% |
| price_grounding | 85 | 96 | 88.5% |
| crm_followup | 79 | 96 | 82.3% |
| overall | 896 | 960 | 93.3% |

Failures: 64 field-level mismatches. First 10:

- case-005 crm_followup.crm_task: expected True, got False
- case-010 crm_followup.crm_task: expected True, got False
- case-015 crm_followup.crm_task: expected True, got False
- case-020 crm_followup.crm_task: expected True, got False
- case-021 constraint_safety.headbox_mm: expected 300, got 250
- case-022 constraint_safety.headbox_mm: expected 300, got 250
- case-023 constraint_safety.headbox_mm: expected 300, got 250
- case-024 constraint_safety.headbox_mm: expected 300, got 250
- case-025 constraint_safety.headbox_mm: expected 300, got 250
- case-025 crm_followup.crm_task: expected True, got False

Synthetic data only — no Bravi or customer data used.

