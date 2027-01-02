# Phase 4 — AI Chatbot and Complaint Intelligence

## Delivered
- OpenAI Responses API integration in Django; API key stays server-side.
- Business-member protected chat endpoint.
- MongoDB conversation persistence partitioned by business and user.
- Server-owned conversation history; browser cannot submit arbitrary prior history.
- Complaint analysis endpoint returning category, sentiment, priority, summary, department suggestion, draft reply and human-review flag.
- React AI conversation page connected to backend.

## Endpoints
All endpoints require `Authorization: Bearer <access_token>`.

### POST `/api/businesses/{business_id}/ai/chat/`
Request: `{"message":"A customer says their order is late."}`. Optional `conversation_id` continues a conversation.

### POST `/api/businesses/{business_id}/ai/analyze-complaint/`
Request: `{"complaint":"My order is seven days late and support has not replied."}`.
Returns `category`, `sentiment`, `priority`, `summary`, `suggested_department`, `suggested_reply`, `needs_human_review`.

## Setup
1. `pip install -r requirements.txt` in backend.
2. Copy `.env.example` to `.env`.
3. Set `OPENAI_API_KEY`, optionally `OPENAI_MODEL`.
4. Set `MONGODB_URI` and `MONGODB_DATABASE` for chat persistence.
5. Run migrations and Django server; run Vite frontend.
6. Sign in, select a workspace, and open AI conversations.

## Limitations and safeguards
- Chat requires a valid OpenAI key and MongoDB connection. Complaint analysis requires an OpenAI key.
- Complaint analysis returns a suggested classification; it does not create or persist a ticket.
- AI drafts only; it does not issue refunds, change orders, send emails, or resolve tickets.
- Human review is required before customer-facing use.
- This phase does not yet retrieve uploaded company policies or ticket history (RAG is a later phase).
- Before production, add per-tenant rate limits, monitoring, cost controls, data-retention policies and privacy review.


> **Phase 11 update:** The current code uses local Ollama chat and `nomic-embed-text` embeddings. The earlier OpenAI API-key instructions in this historical phase document are superseded by `PHASE_11_FREE_LOCAL_AI.md`.
