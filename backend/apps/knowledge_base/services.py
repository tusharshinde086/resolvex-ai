import os
import re
from pathlib import Path

import chromadb
import ollama
from django.conf import settings
from pypdf import PdfReader


def _ollama_client():
    host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").strip()
    return ollama.Client(host=host)


def _embedding_model():
    return os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text").strip()


def _embed_texts(texts):
    if not texts:
        return []
    response = _ollama_client().embed(model=_embedding_model(), input=texts)
    return response.embeddings


def _chroma_client():
    path = Path(os.getenv("CHROMA_PERSIST_DIRECTORY", str(settings.BASE_DIR / "chroma_data")))
    path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(path))


def _collection_name(business_id):
    # Version suffix isolates new local embedding dimensions from older OpenAI vectors.
    return "business_" + re.sub(r"[^a-zA-Z0-9_-]", "", str(business_id).replace("-", "")) + "_nomic_v1"


def _extract_pages(file_path, file_type):
    if file_type == "txt":
        text = Path(file_path).read_text(encoding="utf-8-sig", errors="replace")
        return [(1, text)]
    reader = PdfReader(file_path)
    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported. Upload an unlocked PDF.")
    return [(index + 1, page.extract_text() or "") for index, page in enumerate(reader.pages)]


def _make_chunks(pages, chunk_size=1100, overlap=160):
    chunks = []
    for page_number, page_text in pages:
        clean = re.sub(r"\s+", " ", page_text).strip()
        if not clean:
            continue
        start = 0
        while start < len(clean):
            end = min(start + chunk_size, len(clean))
            snippet = clean[start:end].strip()
            if snippet:
                chunks.append((page_number, snippet))
            if end >= len(clean):
                break
            start = max(end - overlap, start + 1)
    return chunks


def index_document(document):
    pages = _extract_pages(document.file.path, document.file_type)
    chunks = _make_chunks(pages)
    if not chunks:
        raise ValueError("No readable text was found. Scanned image-only PDFs need OCR and are not supported in this phase.")
    texts = [item[1] for item in chunks]
    vectors = []
    for offset in range(0, len(texts), 32):
        vectors.extend(_embed_texts(texts[offset:offset + 32]))
    collection = _chroma_client().get_or_create_collection(
        name=_collection_name(document.business_id),
        metadata={"hnsw:space": "cosine"},
    )
    ids = [f"{document.id}_{i}" for i in range(len(chunks))]
    metadatas = [{
        "business_id": str(document.business_id),
        "document_id": str(document.id),
        "document_title": document.title[:250],
        "page": int(page),
    } for page, _ in chunks]
    collection.upsert(ids=ids, embeddings=vectors, documents=texts, metadatas=metadatas)
    return len(chunks)


def delete_document_vectors(document):
    try:
        collection = _chroma_client().get_collection(_collection_name(document.business_id))
        collection.delete(where={"document_id": str(document.id)})
    except Exception:
        # A missing collection means there are no vectors to remove.
        pass


def retrieve_business_context(business_id, question, limit=5):
    """Retrieve only from the current business's local-embedding collection."""
    try:
        collection = _chroma_client().get_collection(_collection_name(business_id))
    except Exception:
        return []
    if collection.count() == 0:
        return []
    vector = _embed_texts([question[:6000]])[0]
    result = collection.query(
        query_embeddings=[vector],
        n_results=min(limit, collection.count()),
        where={"business_id": str(business_id)},
        include=["documents", "metadatas", "distances"],
    )
    snippets = []
    docs = (result.get("documents") or [[]])[0]
    metas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]
    for text, meta, distance in zip(docs, metas, distances):
        if text and meta:
            snippets.append({
                "text": text,
                "source": meta.get("document_title", "Business document"),
                "page": meta.get("page"),
                "relevance_distance": float(distance) if distance is not None else None,
            })
    return snippets
