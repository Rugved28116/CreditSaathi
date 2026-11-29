# CreditSaathi

CreditSaathi compares a Traditional bureau-score rule with the trained CreditSaathi XGBoost risk model. It includes a metadata-driven applicant form, saved assessments, explanations, aggregate statistics, fairness audit views, and self-employed transfer-learning comparisons.

## Local development

Prerequisites: Node.js 20.9+, npm, Python 3.12, and `uv`.

```bash
cd backend
cp .env.example .env
uv sync --extra dev
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000`. The API health endpoint is `http://127.0.0.1:8000/health`.

## Tests

```bash
backend/.venv/bin/python -m pytest backend/tests ml/tests -q
cd frontend && npm run lint && npx tsc --noEmit && npm run build
```

Test records use isolated in-memory SQLite databases. The local `backend/creditsaathi.db` is not populated by tests.

## Environment variables

Frontend: `NEXT_PUBLIC_API_URL` is the public FastAPI base URL without a trailing slash.

Backend:

- `DATABASE_URL`: local SQLite URL or a server-side PostgreSQL URL, such as the Supabase transaction-pooler URL. Never expose it as a `NEXT_PUBLIC_` variable.
- `DATABASE_SSLMODE`: PostgreSQL SSL mode; keep `require` for the Supabase pooler.
- `FRONTEND_ORIGINS`: comma-separated exact origins permitted by CORS.
- `DEMO_ACCESS_KEY`: shared key required by applicant and aggregate endpoints. Set it in production and give it only to demo participants.

## Vercel deployment

Create two projects from the same repository:

1. Frontend: Root Directory `frontend`; set `NEXT_PUBLIC_API_URL` to the backend URL.
2. Backend: Root Directory `backend`. Deployment copies of the byte-identical ML artifacts are already packaged under `backend/app/ml/artifacts`, so no files outside the root are required. Set `DATABASE_URL`, `DATABASE_SSLMODE`, `FRONTEND_ORIGINS`, and `DEMO_ACCESS_KEY`.

```bash
cd backend && vercel link && vercel --prod
cd ../frontend && vercel link && vercel --prod
```

The backend targets Vercel Python 3.12. Its local inference environment is close to but below Vercel's 500 MB uncompressed Python-function limit; confirm the actual size in the first build log. No deployment is claimed until both remote URLs and API flows are tested.

## ML provenance

`ml/artifacts/` contains the unmodified CreditSaathi Risk Model v1.0 files supplied by the ML team. `scorer.py` and `preprocess.py` remain authoritative. Bureau score, date of birth, state, gender, and homemaker are excluded from model inputs.
