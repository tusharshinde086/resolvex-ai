# ResolveX AI

AI-powered, multi-business customer support and complaint intelligence SaaS. This repository starts with a runnable React 19 dashboard and includes the planned Django API architecture, database schema, and secure AI integration design.

## Phase 1: Frontend dashboard

### Requirements
- Node.js 20.19+ or 22.12+
- npm

### Run locally
```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```
Open the Vite URL shown in the terminal (normally http://localhost:5173).

The frontend runs in **mock mode** by default. The dashboard, complaint search/filter, new-ticket modal and demo AI conversation are interactive. Data is currently held in browser memory and is not persisted.

### Build for production
```bash
npm run build
npm run preview
```

## Planned architecture

```text
Customer / Agent / Business Admin
              |
        React 19 + Vite
              |
       Django REST API
       /      |       \
 Auth/Tenant Tickets   AI Orchestrator
       |       |          |
       +---- MySQL -------+
                  |
        MongoDB Atlas (conversation events,
        AI audit records and sync metadata)
                  |
       Local Ollama model + local embedding model + RAG
                  |
       ChromaDB vector retrieval
```

**Tenant isolation:** Every tenant-owned record carries `business_id`. The backend derives the active business from the authenticated user's membership; it must not trust a client-supplied tenant ID for authorization. All queryset access is tenant-scoped. Database constraints and tests should enforce this rule.

## Repository structure

```text
resolvex-ai/
├── frontend/                 # Runnable React 19 dashboard
│   ├── src/components/       # Sidebar, topbar, tables, modal, insights
│   ├── src/pages/            # Overview, complaints, AI conversations
│   ├── src/data/             # Demo data
│   └── src/services/         # API client
├── backend/                  # Django project scaffold / implementation plan
│   ├── config/
│   └── apps/                 # accounts, businesses, tickets, ai_assistant
├── database/schema.sql       # MySQL relational schema
├── docs/                     # Architecture and API contracts
└── README.md
```

## Security notes
- The default AI provider is local Ollama; no paid API key is required.
- Keep secrets in backend environment variables and exclude `.env` from Git.
- Enforce tenant authorization on every API endpoint, not only in the UI.
- Treat AI output as untrusted. Validate tool arguments and require human approval for refunds, account changes, or other consequential actions.
- Avoid sending unnecessary personal data to model providers; define retention and consent policies.

## Development status
- [x] Responsive React dashboard and navigation
- [x] Demo complaint list, search and status filter
- [x] Create-ticket modal (frontend state only)
- [x] Complaint trend chart and business weakness panel
- [x] AI assistant demo interface
- [x] Architecture and schema design
- [ ] Django authentication and tenant membership APIs
- [ ] Persistent complaint CRUD
- [ ] OpenAI integration through Django
- [ ] RAG document ingestion and retrieval
- [ ] MongoDB Atlas event/audit integration
- [ ] Automated tests and deployment

See `docs/` for implementation details.


## Phase 2 — Django backend
See `docs/PHASE_2_BACKEND.md` for setup, endpoints, registration and authentication details.


## Phase 3 — Database & Frontend Integration
See `docs/PHASE_3_DATABASE_INTEGRATION.md` for setup, API endpoints, MySQL and MongoDB configuration.


## Phase 4 — AI integration
See `docs/PHASE_4_AI_INTEGRATION.md` for OpenAI chat, complaint analysis endpoints, MongoDB conversation storage and setup.


## Phase 5 — Business Knowledge AI (RAG)
See `docs/PHASE_5_KNOWLEDGE_BASE.md`. Run `py manage.py makemigrations knowledge_base` and `py manage.py migrate` after installing the updated backend requirements.

## Phase 6 — Smart Ticket Management

Phase 6 adds live complaint tickets backed by Django. The Complaints screen reads tickets from the selected business workspace, creates tickets, updates status, assigns active workspace members, and displays SLA due/overdue state. Ticket creation attempts AI complaint analysis; if the AI provider is unavailable, the ticket remains saved and its `ai_analysis_status` reports `unavailable`.

See [`docs/PHASE_6_SMART_TICKETS.md`](docs/PHASE_6_SMART_TICKETS.md) for API routes, payloads, SLA defaults, and setup instructions. Run `py manage.py makemigrations` and `py manage.py migrate` in `backend/` before starting the server.


## Phase 7 — Business Weakness Intelligence

The Business insights page now reads tenant-scoped ticket analytics from `GET /api/businesses/{business_id}/insights/?days=30`. It reports complaint themes, sentiment and priority distributions, resolution and SLA indicators, daily ticket activity, and explainable rule-based recommendations. See [`docs/PHASE_7_BUSINESS_WEAKNESS_INTELLIGENCE.md`](docs/PHASE_7_BUSINESS_WEAKNESS_INTELLIGENCE.md).

After updating to Phase 7, install backend requirements and run `python manage.py migrate` (this phase adds an analytics-only app and does not add database models). Restart the frontend dev server to load the new Business insights page.


## Phase 8 — Testing & Deployment

Phase 8 adds Django security hardening for production, WhiteNoise, Gunicorn, Dockerfiles, a Docker Compose reference stack (MySQL + persistent media/ChromaDB volumes), an Nginx frontend/API proxy, and GitHub Actions CI. See [`docs/PHASE_8_TESTING_DEPLOYMENT.md`](docs/PHASE_8_TESTING_DEPLOYMENT.md) for local tests and deployment steps.

**Before production:** configure secrets and allowed hosts, use HTTPS, restrict CORS, back up persistent data, and review privacy/retention requirements. Docker Compose is a single-host reference deployment, not a highly available architecture.

## Phase 9 — Quality Assurance

Phase 9 adds backend regression tests for ticket workflows, business tenant isolation, AI endpoint errors, and Knowledge Base permissions, plus Vitest tests for the frontend API client. See `docs/PHASE_9_QUALITY_ASSURANCE.md` for test commands and coverage boundaries.

## Phase 10 — Advanced AI Customer Support

Phase 10 adds multilingual AI replies (automatic language matching plus English, Hindi, Marathi, Spanish, French and German), per-message customer intent/sentiment/urgency analysis, and tenant-scoped AI conversation analytics. The AI Conversations page includes a response-language selector and activity summary. See [`docs/PHASE_10_ADVANCED_AI_SUPPORT.md`](docs/PHASE_10_ADVANCED_AI_SUPPORT.md) for request/response details and operational notes.


## Phase 11 — Free local AI setup (Ollama)

Phase 11 replaces paid OpenAI chat and embedding calls with a locally running Ollama model. Chat uses `qwen2.5:3b`; ChromaDB embeddings use `nomic-embed-text`. MongoDB Atlas remains the conversation database.

1. Install Ollama for Windows from https://ollama.com/download/windows.
2. Open PowerShell and run `ollama pull qwen2.5:3b` and `ollama pull nomic-embed-text`.
3. Confirm the local service is running with `ollama list`.
4. In `backend/`, update `.env` with `OLLAMA_HOST`, `OLLAMA_CHAT_MODEL`, and `OLLAMA_EMBEDDING_MODEL` from `.env.example`. Remove the OpenAI key settings; they are no longer used.
5. Install backend dependencies with `pip install -r requirements.txt`.
6. Start Django and test the AI chat and complaint analysis endpoints.

**RAG migration note:** Phase 11 uses a versioned ChromaDB collection suffix (`_nomic_v1`) because local embedding vectors have a different dimension from OpenAI vectors. Re-upload existing knowledge-base documents to rebuild their embeddings. Existing OpenAI-based collections are not queried by this version.

Ollama runs models on your computer. It has no per-request API fee, but model downloads use disk space and inference uses your CPU/GPU and electricity. Performance depends on your hardware.
