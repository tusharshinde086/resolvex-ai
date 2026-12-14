# ResolveX AI — Phase 2 Backend

## Included
- Custom email-based user model
- Business registration creates the first user as owner
- JWT login and refresh
- Business membership roles: owner, admin, agent
- Business-scoped departments and customers
- Membership checks on tenant-scoped endpoints
- SQLite for quick local setup; optional MySQL via environment variables

## Local setup (Windows PowerShell)
```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
py manage.py makemigrations accounts businesses customers
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```
Open http://127.0.0.1:8000/api/health/ .

For MySQL, create an empty database named `resolvex`, set `DB_ENGINE=mysql` and credentials in `.env`, then run migrations. Install the MySQL development prerequisites needed by `mysqlclient` on Windows. SQLite is the default to make first-run setup straightforward.

## API endpoints
- `POST /api/auth/register/` — first business + owner registration
- `POST /api/auth/login/` — email and password; returns access and refresh tokens
- `POST /api/auth/token/refresh/` — refresh access token
- `GET /api/auth/me/` — current user
- `GET /api/businesses/mine/` — businesses for current user
- `GET/PATCH /api/businesses/{business_id}/` — business profile (owner/admin can update)
- `GET/POST /api/businesses/{business_id}/members/` — list/add membership (owner/admin)
- `GET/POST /api/businesses/{business_id}/departments/` — list/create departments
- `GET/POST /api/businesses/{business_id}/customers/` — list/create customers

Authenticated endpoints require `Authorization: Bearer <access_token>`. The business UUID is part of the URL. The API checks that the authenticated user has an active membership in that business. Never rely on a frontend-supplied business ID as authorization.

## Registration example
```json
{
  "first_name": "Tushar",
  "last_name": "Shinde",
  "email": "owner@example.com",
  "phone": "9000000000",
  "password": "ChangeThisStrongPassword123!",
  "business_name": "Demo Store",
  "business_type": "E-commerce"
}
```

## Login example
```json
{ "email": "owner@example.com", "password": "ChangeThisStrongPassword123!" }
```

## Important security notes
- Use HTTPS in production and set a unique secret key.
- Set `DJANGO_DEBUG=False` in production.
- Configure allowed hosts and CORS to exact production origins.
- Add email verification, password reset, audit logs, invitation workflow and stronger per-role permissions before production launch.
- The current member-add endpoint is an internal MVP flow: it links an existing user by numeric ID. A production invitation flow should use expiring, single-use invitation tokens.
- Customer data is tenant-scoped. Apply the same membership enforcement and queryset filtering to every future ticket, conversation, document and analytics endpoint.
- MongoDB and OpenAI variables are placeholders for later phases; no credentials are required for this authentication milestone.
