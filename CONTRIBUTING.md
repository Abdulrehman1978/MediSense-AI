# Contributing to MediSense-AI

Thank you for helping improve MediSense-AI! Please follow the guidelines below so safety rules, privacy boundaries, and cross-runtime parity remain intact across Python, TypeScript, and the portable skill bundle.

---

## 1. Local Development Setup

### Python Core, MCP Server & FastAPI

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### React + Tailwind + Cloudflare Worker (`web/`)

Requires Node.js 22+:

```bash
cd web
npm install
npx wrangler d1 migrations apply medisense-db --local
npm run dev
```

---

## 2. Cross-Runtime Parity Rules (Important)

MediSense enforces clinical safety and biomedical API contracts across **three runtimes**:

1. **Python core** (`src/medisense/safety/`, `src/medisense/connectors/`)
2. **TypeScript Cloudflare Worker** (`web/worker/safety.ts`, `web/worker/connectors.ts`)
3. **Zero-dependency `SKILL.md` script** (`skills/medisense-evidence-brief/scripts/medisense_lite.py`)

If you add or modify a red-flag rule, negation cue, citation pattern, or API fallback rule:
- Update all three implementations together.
- Add test vignettes to `evals/vignettes.json` so both `pytest` and `cd web && npm test` verify exact parity automatically.

---

## 3. Non-Negotiable Safety & Privacy Standards

- **Zero Server Storage of User Health Inputs:** Never persist user-submitted symptoms, medications, or clinical notes in Cloudflare D1 or server databases. D1 (`api_cache`) is strictly for caching public FDA/NIH reference records.
- **Zero XSS Sinks:** Never inject API text or user strings via `innerHTML` or `dangerouslySetInnerHTML`. Keep `web/public/_headers` and `src/medisense/api.py` strict CSP rules (`style-src 'self'; script-src 'self'`) intact without inline styles or scripts.
- **No Uncalibrated Diagnostic Claims:** Always preserve non-diagnostic disclaimers and the OpenFDA FAERS association-vs-causation caveat.
- **No Unverified Citations:** Never bypass `verify_citations` or fabricate `PMID`/`NCT`/`RxCUI` identifiers in agent instructions or templates.

---

## 4. Verification Checklist Before Opening a PR

Run all checks locally from the repository root:

```bash
# 1. Python linting, mocked unit/integration tests & offline regression suite
ruff check src tests evals scripts skills
pytest -v
python3 evals/run_evals.py

# 2. SKILL.md validation and standalone ZIP smoke test
python3 scripts/validate_skill.py \
  --skill-dir skills/medisense-evidence-brief \
  --build-zip dist/medisense-evidence-brief.zip

# 3. TypeScript Worker safety parity & React + Tailwind production build
cd web
npm test
npm run build
npx wrangler deploy --dry-run
```

---

## 5. Pull Request Guidelines

- Keep PRs focused on a single improvement or bug fix.
- Update `README.md` or `docs/INTEGRATION.md` if you change API endpoints, MCP tool signatures, or environment variables.
- Ensure `.github/workflows/ci.yml` passes cleanly on your branch.
