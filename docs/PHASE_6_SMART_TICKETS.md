# Phase 6 — Smart Ticket Management

## Included
- Django ticket model scoped to a business, with customer details, category, priority, sentiment, status, assignment, AI summary/reply suggestion, SLA due date, and timestamps.
- Ticket list, create, detail, update, and delete endpoints. Delete is restricted to business owners/admins.
- Active business-member validation on every ticket endpoint. Agent assignment is accepted only for an active member of the same business.
- AI complaint analysis runs during ticket creation. If AI is not configured or the provider is unavailable, the ticket is still created and `ai_analysis_status` is set to `unavailable`.
- SLA defaults: Critical 4 hours, High 12 hours, Medium 24 hours, Low 72 hours. These are initial product defaults and should be configurable before production use.
- React Complaints page now loads real API records and supports status changes, agent assignment, search, status filters, refresh, and overdue indicators.

## API
Base path: `/api/businesses/{business_id}/tickets/`

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | List tickets; optional `status`, `priority`, `search` query parameters |
| POST | `/` | Create ticket and request AI analysis |
| GET | `/{ticket_id}/` | Ticket detail |
| PATCH | `/{ticket_id}/` | Update status, priority, assignment, or ticket fields |
| DELETE | `/{ticket_id}/` | Delete (owner/admin only) |
| GET | `/agents/` | List active business members for assignment |

All routes require a valid JWT and active membership in the business in the URL. Ticket querysets are always constrained by `business_id`.

## Create payload
```json
{
  "customer_name": "Asha Patil",
  "customer_email": "asha@example.com",
  "subject": "Order has not arrived",
  "description": "The expected delivery date has passed and the order is still missing.",
  "category": "Delivery"
}
```

## Setup
From `backend/` run:
```powershell
py manage.py makemigrations
py manage.py migrate
py manage.py runserver
```

From `frontend/` run:
```powershell
npm install
npm run dev
```

## Notes and limitations
- AI suggestions are not automatically sent to customers. Human review is required.
- SLA values are fixed defaults in this phase; there is no scheduled background escalation worker yet. Overdue status is calculated when records are returned.
- The dashboard overview still contains its earlier sample analytics. The Complaints page is the live ticket-management view in this phase.
- Before production, add automated API tests, configurable business-level SLA policies, pagination, audit history, notification delivery, and background escalation jobs.
