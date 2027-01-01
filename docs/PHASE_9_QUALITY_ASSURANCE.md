# Phase 9 — End-to-End Testing & Quality Assurance

## Scope

Phase 9 adds automated regression tests around the most important backend boundaries and a small frontend API-client test suite. It is intended to make regressions easier to detect before merging or deploying changes.

## Backend coverage added

- Ticket tenant isolation: a member cannot read another tenant's ticket, and ticket lists remain tenant-scoped.
- Ticket assignment: a ticket cannot be assigned to a user who is not an active member of that business.
- Ticket workflow: ticket creation remains successful when the AI provider is unavailable; agents can be assigned; resolved tickets receive a resolution timestamp; agents cannot delete tickets.
- Membership access: inactive memberships are denied access.
- Knowledge Base: agents can list but cannot upload; unsupported file types are rejected; owner uploads are indexed; cross-tenant document deletion is blocked.
- AI endpoints: empty complaint input is rejected, provider configuration errors return HTTP 503, and non-members are denied access.
- Existing business-insight isolation and public health endpoint tests remain in place.

## Frontend coverage added

Vitest tests cover the shared API client:
- Bearer-token propagation and successful JSON parsing.
- Readable error propagation for failed API responses.
- Clearing the local session values.

## Run tests locally

Backend (from `backend/`):

```powershell
.\venv\Scripts\activate
python manage.py check
python manage.py test apps.tickets apps.insights apps.knowledge_base apps.ai_assistant config --settings=config.test_settings
```

Frontend (from `frontend/`):

```powershell
npm install
npm test
npm run build
```

## CI behavior

GitHub Actions installs backend and frontend dependencies, runs Django checks and backend tests, runs Vitest, and creates a Vite production build for pushes and pull requests targeting `main` or `master`.

## Important limitations

- These are automated regression and API-boundary tests, not a full browser-based end-to-end suite.
- MongoDB Atlas, ChromaDB, and the live OpenAI API are not exercised against production services. AI provider behavior is mocked where appropriate.
- The test suite does not replace a security review, load test, backup/restore test, or deployment smoke test.
- Run the commands in the target environment and inspect the CI result before treating a release as verified. This package's source and archive checks do not prove that the full Django test suite or frontend tests pass in an environment where dependencies have not been installed.
