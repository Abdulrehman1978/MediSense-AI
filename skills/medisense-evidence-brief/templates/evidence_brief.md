# Clinical & Medication Evidence Brief

## 1. Safety & Urgency Status
- **Acuity:** `<EMERGENCY | URGENT | ROUTINE>`
- **Immediate Guidance:** `<Copy deterministic guidance; put emergency steps first if triggered>`

## 2. Plain-Language Summary
`<2-4 short, jargon-free sentences explaining what the official drug labels, trials, and studies actually show for the user's question>`

## 3. Medication Safety (RxNorm + OpenFDA)
For each medication queried:
- **Normalized Ingredient:** `<canonical_name>` (`RxCUI:<id>`)
- **FDA Boxed Warning:** `<Present / None on label excerpt>`
- **Symptom Overlap Check:** `<Symptoms matching FDA label warnings/adverse reactions or FAERS terms>`
- **Top Post-Market FAERS Signals:** `<Top terms with report counts>`
  > *Note: FAERS counts represent voluntary post-market reports (association signals), not proven causation or incidence rates.*

## 4. Recruiting Clinical Trials (ClinicalTrials.gov)
- `<NCT########>` — `<Title>` (`<Status>`, `<Phases>`, `<Locations>`)

## 5. Peer-Reviewed Literature (PubMed)
- `PMID:<########>` — `<Title>` (`<Journal>`, `<Year>`)

## 6. Questions for Your Doctor or Pharmacist
- `<Targeted, practical questions grounded in the findings above>`

---
*Disclaimer: For educational, research, and appointment-preparation purposes only. Not medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional or pharmacist before changing medications or care.*
