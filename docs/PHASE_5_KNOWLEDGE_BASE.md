# Phase 5 — Business Knowledge Base (RAG)

## Features
- Business-owner/admin-only PDF and TXT upload (10 MB limit).
- PDF text extraction with page numbers; UTF-8 text extraction for TXT.
- Text chunking with overlap and OpenAI `text-embedding-3-small` embeddings.
- Persistent ChromaDB vector storage, one collection per business.
- Tenant-filtered retrieval in the existing AI chat endpoint.
- AI responses receive retrieved business context and are instructed to cite document title/page and acknowledge missing information.
- Document listing, deletion, and vector cleanup.

## Backend setup
1. Install `requirements.txt` (includes `chromadb` and `pypdf`).
2. Set `OPENAI_API_KEY`, `OPENAI_EMBEDDING_MODEL`, and `CHROMA_PERSIST_DIRECTORY` in `backend/.env`.
3. Run `py manage.py makemigrations knowledge_base` then `py manage.py migrate`.
4. Run `py manage.py runserver`.

## Endpoints (JWT required)
- `GET /api/businesses/{business_id}/knowledge/` — list documents for an active business member.
- `POST /api/businesses/{business_id}/knowledge/` — multipart upload field `file`; owner/admin only.
- `DELETE /api/businesses/{business_id}/knowledge/{document_id}/` — delete document and its vectors; owner/admin only.
- `POST /api/businesses/{business_id}/ai/chat/` — now retrieves relevant chunks from that business's knowledge collection before generating the answer. Response includes a `sources` array.

## Supported formats and limitations
- PDF and TXT only; 10 MB maximum.
- PDFs must contain selectable text. Image-only scanned PDFs require OCR and are not supported in this phase.
- Indexing is synchronous during upload; large documents may take time and incur embedding API costs. A background task queue is recommended before production.
- ChromaDB persistence is local to the backend host in this phase. For multi-instance production deployment, use a managed/shared vector database or a persistent volume.
- Deleting a document removes its file and vectors.
- Human staff must verify policy-sensitive answers. RAG retrieval is not a guarantee of factual correctness.

## Security notes
- Tenant identity is derived from the authenticated URL membership check; uploads are linked to the resolved business record.
- Separate Chroma collection per business plus business_id metadata filter.
- Only owners/admins can upload/delete; active members can list and use the knowledge in AI chat.
- Keep API keys server-side and exclude `.env`, `media/`, and `chroma_data/` from Git.


> **Phase 11 update:** The current code uses local Ollama chat and `nomic-embed-text` embeddings. The earlier OpenAI API-key instructions in this historical phase document are superseded by `PHASE_11_FREE_LOCAL_AI.md`.
