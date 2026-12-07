# Clinical Guardrails & Data Interpretation Rules

## 1. Non-Diagnostic Boundary
- MediSense outputs support **education, literature lookup, and appointment preparation**.
- Never present differential candidates, FDA label overlaps, or FAERS counts as a confirmed diagnosis.
- Never advise stopping a prescribed drug abruptly; frame medication questions for the prescribing clinician or pharmacist.

## 2. Emergency Escalation Precedence
If deterministic red-flag screening returns `EMERGENCY` (for example: chest pain/pressure, airway or facial swelling, acute neurological/stroke deficits, blistering/peeling drug rash with fever, GI bleeding, sepsis/meningitis signs, or self-harm crisis):
1. Display the emergency action banner at the **very top** of the response.
2. Do not bury emergency guidance beneath trial listings or PubMed summaries.

## 3. Interpreting OpenFDA Labels vs. FAERS Signals
- **Structured Drug Labels (SPL):** Approved prescribing information (`boxed_warning`, `warnings`, `adverse_reactions`, `drug_interactions`, `contraindications`). Always highlight boxed warnings clearly when present.
- **FAERS Counts (`drug/event.json`):** Voluntary post-market reports submitted by patients, clinicians, and manufacturers. High report counts reflect **reporting volume and association signals**, *not* incidence rates or proven causal risk. Frequently prescribed drugs naturally accumulate higher raw FAERS counts. Always state this caveat.

## 4. Citation Grounding
- Only cite `PMID:...`, `NCT...`, and `RxCUI:...` identifiers directly returned during the active session.
- If a database returns no results or times out, report that gap transparently instead of filling in citations from memory.
