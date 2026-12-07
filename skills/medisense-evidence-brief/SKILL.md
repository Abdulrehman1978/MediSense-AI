---
name: medisense-evidence-brief
description: Run deterministic clinical red-flag screening, normalize medications via NLM RxNorm, inspect OpenFDA drug labels and FAERS post-market reaction signals, search recruiting ClinicalTrials.gov v2 studies and PubMed citations, and format an appointment-prep brief with plain-language explanations and verified IDs. Use when a user asks about medication side effects, drug warnings, clinical trials, medical literature, or preparing symptom/medication questions for a doctor visit.
license: MIT
compatibility: Requires Python 3.10+ (standard library only, zero external packages) and outbound HTTPS access unless MCP or Agensi hosted biomedical tools are already available.
metadata:
  author: RohanRajesh55
  version: "2.0.0"
---

# MediSense Clinical & Medication Evidence Brief

Produce a **non-diagnostic, citation-verified** clinical evidence and medication-safety brief. Follow the four-step workflow below strictly in order.

## Scope & Safety Rules (Always Enforce)
- Never diagnose conditions, prescribe, or tell a user to start/stop a prescription medication without clinician guidance.
- Read [clinical_guardrails.md](references/clinical_guardrails.md) before interpreting FAERS counts or boxed warnings.
- Every cited `PMID:...`, `NCT...`, and `RxCUI:...` identifier **must** come verbatim from tool output in the current session.

## Step 1: Deterministic Red-Flag Screening (Mandatory First)

Whenever symptoms or clinical notes are present, run the deterministic negation-aware red-flag screen first:

```bash
python scripts/medisense_lite.py red-flags \
  --symptoms "symptom1,symptom2" \
  --context "optional patient context"
```

- If `medisense-mcp` is connected, you may call `screen_red_flags` instead.
- If `acuity == "EMERGENCY"`, **lead immediately** with the emergency warning and escalation instructions from the output before presenting background drug or literature details.

## Step 2: Gather Live Grounded Evidence

Choose the cleanest available execution path:

1. **If `medisense-mcp` is connected:** Call `build_evidence_brief` (or individual tools `normalize_medication`, `lookup_drug_safety`, `find_clinical_trials`, `search_pubmed_evidence`).
2. **If running on Agensi with hosted biomedical tools connected:** Prefer the session's hosted FDA drug-label / ClinicalTrials / PubMed tools when available so the user requires no local outbound calls, while still running Step 1 (`red-flags`) and Step 4 (`verify-citations`) locally.
3. **Standalone / Zero-dependency fallback (works everywhere with Python 3.10+ stdlib):**

```bash
python scripts/medisense_lite.py brief \
  --medications "Ozempic,metformin" \
  --symptoms "nausea,fatigue" \
  --condition "type 2 diabetes" \
  --context "started 2 weeks ago"
```

The script automatically normalizes drug names via NLM RxNorm, queries OpenFDA labels & FAERS reaction counts, fetches recruiting ClinicalTrials.gov v2 studies and PubMed PMIDs, caches responses in SQLite, and returns a `verified_citation_registry`.

## Step 3: Format the Brief

Structure your final response following [evidence_brief.md](templates/evidence_brief.md), keeping language clear and accessible (plain-language summary for patients plus concise clinician handoff questions). Always include the FAERS association-vs-causation caveat whenever citing post-market reaction counts.

## Step 4: Verify Citations & Disclaimer Before Sending

Before replying to the user, save or pipe your drafted response through the citation verifier against the `verified_citation_registry` JSON array from Step 2:

```bash
python scripts/medisense_lite.py verify-citations \
  --registry-json '["PMID:12345678","NCT05551234","RxCUI:2200644"]' \
  --text-file /tmp/draft_brief.md
```

- If `passed` is `false`, remove or replace any unverified IDs and ensure the mandatory non-diagnostic disclaimer is present before delivering the response.
