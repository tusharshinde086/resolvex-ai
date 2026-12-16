# Phase 3 — Database and Frontend Integration

## Included
- React authentication gate for sign-in, registration, business selection and onboarding.
- Frontend API client using the Django API and JWT access token.
- Backend endpoint `POST /api/businesses/create/` that atomically creates a business and owner membership.
- MySQL remains the structured primary database. SQLite is retained as the local quick-start default.
- Optional MongoDB Atlas connection helper for future conversation persistence.

## API endpoints
- `POST /api/auth/register/` — create user account.
- `POST /api/auth/login/` — obtain JWT pair.
- `GET /api/auth/me/` — current user.
- `GET /api/businesses/mine/` — businesses where current user has active membership.
- `POST /api/businesses/create/` — create business and owner membership.
- `GET/POST /api/businesses/<business_id>/departments/` — list/create departments.
- `GET/POST /api/businesses/<business_id>/customers/` — list/create customers.

## Run locally (Windows PowerShell)
Backend:
```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
py manage.py migrate
py manage.py runserver
```
Frontend (new terminal):
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Set `VITE_API_BASE_URL=http://127.0.0.1:8000/api` in frontend `.env`.

## MySQL configuration
Set `DB_ENGINE=mysql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` in `backend/.env`. Ensure the database exists before running migrations. SQLite works by default for local smoke testing.

## MongoDB Atlas
Set `MONGODB_URI` and `MONGODB_DATABASE` in `backend/.env`. The `config.mongo.get_mongo_database()` helper connects lazily and pings Atlas. MongoDB is optional in this phase; conversation persistence is a later AI phase.

## Tenant isolation notes
All tenant endpoints must derive business scope from the URL and validate the authenticated user's active membership server-side. Never use a client-provided business ID as authorization. Add tests for cross-tenant access before production deployment.

## Notes
- Do not commit `.env` or API secrets.
- JWT access tokens are kept in localStorage in this development starter. For production, prefer secure HttpOnly cookies and add CSRF protection.
- The existing dashboard still contains sample ticket/analytics data until ticket and analytics APIs are implemented in the next phase.
