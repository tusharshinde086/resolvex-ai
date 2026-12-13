# ResolveX AI architecture

## Multi-tenant model
A business is a tenant. A user can belong to multiple businesses through `business_memberships`. Roles: owner, admin, agent, analyst. A request's tenant context is resolved from the authenticated user and an authorized membership. Never authorize based on a raw `business_id` sent by the browser.

## Request flow: complaint intake
1. Customer submits a complaint through a business-specific portal or agent creates it.
2. Django validates the customer and creates a ticket in MySQL.
3. AI orchestration service receives only necessary ticket text and tenant-scoped knowledge context.
4. Model returns structured category, sentiment, priority rationale, summary and suggested reply.
5. Backend validates the structured response and persists the analysis in MySQL; optional detailed event/audit payload is written to MongoDB Atlas.
6. Agent reviews the suggestion and approves any customer-facing response.

## Request flow: knowledge-base answer (RAG)
1. Business admin uploads FAQ, policy or PDF document.
2. Backend validates file type/size, stores the original in private object/file storage, extracts text and chunks it.
3. Embeddings are generated and stored in a tenant-filtered vector collection (ChromaDB for the initial deployment).
4. At chat time, retrieve only chunks belonging to the authenticated business.
5. Send question + retrieved passages to the LLM with an instruction to answer only from supplied evidence; otherwise say the answer is not in the knowledge base.
6. Return answer with document citations and log model/version/usage metadata.

## Data placement
- MySQL: users, businesses, memberships, customers, departments, tickets, messages, feedback, document metadata and structured AI analysis.
- MongoDB Atlas: conversation event stream, provider request metadata, AI audit events and sync/outbox records. Avoid duplicating unnecessary personal data.
- ChromaDB: embeddings and chunk metadata with mandatory `business_id` filter.

## Security controls
- Tenant-scoped querysets and object-level permission checks on every endpoint.
- Unique constraints include tenant scope where appropriate.
- Rate-limit login, public chat and AI endpoints.
- Encrypt secrets at rest; HTTPS in transit; redact sensitive data from logs.
- Restrict document MIME types and size; scan uploads before processing.
- Keep AI provider key on server only. AI-generated suggestions require agent approval before external actions.
- Add automated cross-tenant isolation tests before production.
