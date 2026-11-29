# CreditSaathi production deployment

This runbook uses two Vercel projects from one Git repository and a Supabase PostgreSQL database. It does not expose Supabase keys to the frontend.

## 1. Publish the repository to GitHub

Create an empty private GitHub repository without generating a README or `.gitignore`. Then run from the project root:

```bash
git remote add origin https://github.com/YOUR_ACCOUNT/YOUR_REPOSITORY.git
git remote -v
git push -u origin main
```

Do not commit `.env` files, `backend/creditsaathi.db`, `.venv`, `node_modules`, `.next`, or `.vercel` directories.

## 2. Create the Supabase database

1. Create a Supabase project and save its database password in a password manager.
2. In the project dashboard, select **Connect → Transaction pooler**.
3. Copy the URI connection string. It normally uses port `6543` and a username shaped like `postgres.PROJECT_REF`.
4. Keep the password URL-encoded if it contains reserved URL characters.
5. Store the complete URI only as the backend's `DATABASE_URL` environment variable.
6. Keep `DATABASE_SSLMODE=require`. For stronger certificate verification, download the database CA certificate and configure `verify-full` only after making that certificate available to the runtime.

The backend uses Psycopg 3, disables automatic prepared statements for transaction-pooler compatibility, requires TLS, and uses SQLAlchemy `NullPool` so each serverless request does not create an application-side pool. `SQLModel.metadata.create_all()` creates missing tables only; it does not drop tables or delete rows.

After the backend has started once and created `public.applicants`, use the Supabase SQL editor to prevent browser access through the Supabase Data API:

```sql
alter table public.applicants enable row level security;
revoke all on table public.applicants from anon, authenticated;
```

Do not create permissive RLS policies. The application backend connects directly with its server-side database role.

## 3. Deploy the FastAPI backend to Vercel

Create a Vercel project by importing the GitHub repository:

- Root Directory: `backend`
- Framework: FastAPI/Python (auto-detected)
- Python: 3.12, declared in `pyproject.toml`

The three model files and their scorer support files are packaged inside `backend/app/ml/artifacts`; the backend project does not depend on files above its Vercel root.

Only dependencies under `[project.dependencies]` are required in production. The `dev` optional extra contains pytest/httpx and is not selected by Vercel; no training packages are declared.

Generate a demo key locally and save it in a password manager:

```bash
openssl rand -base64 32
```

Set these backend variables for Production and Preview:

```text
DATABASE_URL=postgresql://postgres.PROJECT_REF:URL_ENCODED_PASSWORD@POOLER_HOST:6543/postgres
DATABASE_SSLMODE=require
FRONTEND_ORIGINS=https://YOUR_FRONTEND_DOMAIN
DEMO_ACCESS_KEY=YOUR_GENERATED_DEMO_KEY
```

Never prefix backend credentials with `NEXT_PUBLIC_`. If `DEMO_ACCESS_KEY` is absent on Vercel, applicant and aggregate endpoints fail closed with HTTP 503.

CLI alternative after authentication:

```bash
cd backend
vercel login
vercel link
vercel env add DATABASE_URL production
vercel env add DATABASE_SSLMODE production
vercel env add FRONTEND_ORIGINS production
vercel env add DEMO_ACCESS_KEY production
vercel --prod
```

Record the resulting backend URL, then verify `/health` before deploying the frontend.

## 4. Deploy the Next.js frontend to Vercel

Create a second Vercel project from the same repository:

- Root Directory: `frontend`
- Framework: Next.js (auto-detected)
- Environment variable:

```text
NEXT_PUBLIC_API_URL=https://YOUR_BACKEND_DOMAIN
```

Update the backend `FRONTEND_ORIGINS` with the exact frontend origin and redeploy the backend if the final frontend domain differs from the planned value. Do not use `*` for production CORS.

CLI alternative:

```bash
cd frontend
vercel login
vercel link
vercel env add NEXT_PUBLIC_API_URL production
vercel --prod
```

Open `/access` on the frontend and enter the demo key. The key is stored in `sessionStorage` for that browser tab; it is not embedded in the frontend build.

## 5. Remote smoke tests

Set shell variables without committing them:

```bash
export CREDITSAATHI_BACKEND=https://YOUR_BACKEND_DOMAIN
export CREDITSAATHI_FRONTEND=https://YOUR_FRONTEND_DOMAIN
read -rsp "Demo access key: " CREDITSAATHI_DEMO_KEY; export CREDITSAATHI_DEMO_KEY; echo
```

Run:

```bash
curl --fail --show-error "$CREDITSAATHI_BACKEND/health"
curl --fail --show-error "$CREDITSAATHI_BACKEND/meta/fields"
curl --fail --show-error -H "X-Demo-Key: $CREDITSAATHI_DEMO_KEY" "$CREDITSAATHI_BACKEND/overview"
curl --fail --show-error -H "X-Demo-Key: $CREDITSAATHI_DEMO_KEY" "$CREDITSAATHI_BACKEND/applicants"
curl --fail --show-error "$CREDITSAATHI_FRONTEND/"
curl --fail --show-error "$CREDITSAATHI_FRONTEND/access"
```

Then use disposable fictional test data through the UI to verify create, reopen, edit/re-score, aggregates, transfer results, and delete. Delete the test record before the demonstration.

## 6. Rollback

For application rollback, use Vercel's deployment history to promote the last known-good deployment, or revert the relevant Git commit and push the revert:

```bash
git log --oneline
git revert COMMIT_SHA
git push origin main
```

Application rollback does not roll back database data. Before schema-affecting releases, create a Supabase backup. Restore data through Supabase only after confirming the target backup and impact; never drop the applicants table as part of an application rollback.

If credentials are exposed, rotate the Supabase database password and `DEMO_ACCESS_KEY`, update Vercel environment variables, and redeploy both projects as needed.
