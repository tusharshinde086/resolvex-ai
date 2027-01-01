# Phase 8 — Testing and Deployment

## What this phase adds

- Django deployment security defaults: HTTPS redirect, secure session/CSRF cookies, HSTS, clickjacking and content-type protections when `DJANGO_DEBUG=False`.
- WhiteNoise static-file serving and Gunicorn production WSGI server.
- Backend and frontend Dockerfiles, Nginx SPA/API reverse proxy, and Docker Compose with MySQL 8.4 plus persistent volumes for database, media, static assets, and ChromaDB.
- GitHub Actions CI for Django checks/tests and Vite production build.
- Public API liveness endpoint test at `GET /api/health/`.
- Existing tenant-isolation tests run in CI.

## Local verification

Backend (PowerShell):

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
py manage.py check
py manage.py test apps.tickets apps.insights config --settings=config.test_settings
py manage.py makemigrations
py manage.py migrate
py manage.py runserver
```

Frontend:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run build
npm run dev
```

## Docker deployment (single host)

1. Create `backend/.env` from `backend/.env.example` and set a unique `DJANGO_SECRET_KEY`, OpenAI key, MongoDB URI, and production values. Set `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS` to your actual host names, and configure any required production CORS origins.
2. Set `DB_PASSWORD` and `DB_ROOT_PASSWORD` in the shell or a root `.env` file beside `docker-compose.yml`. Do not commit either file.
3. Start the stack:

```bash
docker compose up --build -d
```

4. Check `http://localhost:8080/api/health/` and open `http://localhost:8080/`.
5. View logs with `docker compose logs -f backend` and stop with `docker compose down`.

The backend container runs `migrate` on startup. The project does not automatically create model migrations in production; generate and commit migrations during development before deployment.

## Production checklist

- Use HTTPS at a trusted reverse proxy/load balancer and set the correct host names.
- Use strong unique secrets; never commit `.env` files or expose OpenAI/MongoDB credentials in `VITE_*` variables.
- Restrict CORS to the deployed frontend origin.
- Back up MySQL and persist ChromaDB/media storage. Test restore procedures.
- Configure monitoring, log retention, alerting, email delivery, and a managed database/vector store before scaling to multiple app instances.
- Add OCR separately if scanned PDFs must be indexed. Current PDF ingestion expects extractable text.
- Review data retention, customer consent, access policies, and applicable privacy requirements before production use.
- AI-generated classifications and suggested replies require human review; the system must not autonomously issue refunds or make other consequential decisions.

## Important deployment note

Docker Compose is a single-host reference deployment, not a highly available production topology. ChromaDB's local persistent directory is suitable for a single backend instance; use a managed vector database or a supported shared deployment strategy for horizontal scaling. User uploads should move to durable object storage for multi-instance deployments.

## CI coverage

GitHub Actions runs `manage.py check`, focused Django tests for tickets, insights and the health endpoint, then the Vite production build. CI is a baseline; add integration tests for AI provider failure modes, MongoDB connectivity, file upload limits, and real production database behavior before release.
