# API contract (planned Django REST API)
Base URL: `/api/v1/`. Authentication: JWT access token in `Authorization: Bearer <token>`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register/` | Register user and first business |
| POST | `/auth/login/` | Obtain JWT tokens |
| GET | `/businesses/current/` | Current authorized business |
| GET/POST | `/tickets/` | List/create tenant-scoped tickets |
| GET/PATCH | `/tickets/{id}/` | Retrieve/update authorized ticket |
| POST | `/tickets/{id}/messages/` | Add ticket message |
| POST | `/ai/chat/` | Ask tenant-aware AI assistant |
| POST | `/ai/tickets/{id}/analyze/` | Analyse sentiment/category/priority |
| POST | `/ai/tickets/{id}/draft-reply/` | Generate suggested reply |
| GET | `/analytics/dashboard/` | KPI and trend aggregates |
| POST | `/knowledge/documents/` | Upload tenant knowledge document |
| GET | `/knowledge/documents/` | List current tenant documents |

## AI chat request
```json
{
  "message": "What is our return policy?",
  "conversation_id": "optional-client-generated-id"
}
```
The server resolves the tenant from the JWT membership. Do not accept a browser-supplied business ID as authorization context.

## AI chat response
```json
{
  "answer": "Items can be returned within 7 days when unused...",
  "citations": [{"document_id": 12, "title": "Returns Policy", "page": 2}],
  "requires_human_review": false
}
```
