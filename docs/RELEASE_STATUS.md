# CreditSaathi release status

Updated: 29 November 2026

## Completion checklist

- [x] Three trained XGBoost models and original scorer artifacts integrated
- [x] Metadata-driven four-step applicant form
- [x] Real create and edit/re-score flows with atomic database writes
- [x] Saved applicant search, detail, edit, and delete flows
- [x] Decisions, explanations, warnings, and model version shown
- [x] Overview, fairness, and transfer aggregates use saved records only
- [x] SQLite locally and PostgreSQL `DATABASE_URL` in production
- [x] Explicit production CORS configuration
- [x] Separate frontend/backend Vercel configuration prepared
- [x] Restricted-demo access key protects applicant and aggregate endpoints
- [x] Backend, ML, lint, TypeScript, and production-build checks
- [ ] Supabase database created and connection URL supplied by project owner
- [ ] Frontend/backend deployed and remotely smoke-tested
- [ ] `docs/CreditSaathi_Prototype_Spec.pdf` restored (not present during audit)

## Known release risks

- Confirm the Python function stays under Vercel's 500 MB uncompressed bundle limit in the first remote build.
- The app intentionally has no authentication. Do not use real personal or lending data.
- `npm audit` reports five dependency advisories; review before public production use and avoid forced upgrades without regression testing.
