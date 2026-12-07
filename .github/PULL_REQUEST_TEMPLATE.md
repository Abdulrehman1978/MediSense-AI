## Summary
<!-- Briefly explain what this PR changes and why. -->

## Cross-Runtime Parity & Safety Checklist
- [ ] If safety rules, negation cues, citation rules, or connector logic changed, updated **Python (`src/medisense/`)**, **TypeScript Worker (`web/worker/`)**, and **`SKILL.md` CLI (`skills/medisense-evidence-brief/scripts/medisense_lite.py`)** together.
- [ ] No server-side persistence of user symptoms, medications, or clinical notes (Cloudflare D1 `api_cache` stores public FDA/NIH responses only).
- [ ] No `innerHTML` / `dangerouslySetInnerHTML` sinks or inline scripts/styles violating strict CSP headers.
- [ ] Non-diagnostic disclaimers and FAERS association-vs-causation caveats remain intact.

## Verification Run Locally
```bash
ruff check src tests evals scripts skills
pytest -v
python3 evals/run_evals.py
python3 scripts/validate_skill.py --skill-dir skills/medisense-evidence-brief
cd web && npm test && npm run build
```
