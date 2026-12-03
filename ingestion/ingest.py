"""Run: python -m ingestion.ingest. Reconciles changed and deleted PDFs."""
import hashlib

from pypdf import PdfReader

from backend.config import CHAT_MODEL, COLLECTION, EMBEDDING_MODEL, PDF_DIR
from ingestion.qa import generate_pairs
from backend.store import database, embed


def chunks(text, size=1200, overlap=200):
    text = " ".join(text.split())
    for start in range(0, len(text), size - overlap):
        piece = text[start:start + size]
        if piece.strip():
            yield piece
        if start + size >= len(text):
            break


def read_pdfs():
    records = []
    for path in sorted(PDF_DIR.glob("*.pdf")):
        reader = PdfReader(path)
        extracted = False
        for page_number, page in enumerate(reader.pages, 1):
            for index, text in enumerate(chunks(page.extract_text() or "")):
                extracted = True
                identity = f"{path.name}:{page_number}:{index}:{text}"
                records.append({
                    "id": hashlib.sha256(identity.encode()).hexdigest(),
                    "text": text,
                    "metadata": {"source": path.name, "page": page_number},
                })
        if not extracted:
            raise ValueError(f"No readable text in {path.name}. Use a text PDF or run OCR first.")
    if not records:
        raise ValueError(f"No PDF content found in {PDF_DIR}.")
    return records


def ingest():
    records = read_pdfs()  # Validate PDFs before changing the existing collection.
    collection = database().get_or_create_collection(
        COLLECTION, embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}},
        metadata={"embedding_model": EMBEDDING_MODEL},
    )
    if (collection.metadata or {}).get("embedding_model") != EMBEDDING_MODEL:
        raise ValueError("Embedding model changed. Stop the app, remove data/chroma, then ingest again.")
    saved = collection.get(include=["metadatas"])
    by_parent = {}
    for record_id, metadata in zip(saved["ids"], saved["metadatas"]):
        by_parent.setdefault(metadata["parent_id"], []).append(record_id)
    wanted = set()
    added = 0
    for record in records:
        # A new generation model or prompt version regenerates this passage's Q&A.
        parent_id = hashlib.sha256(f"qa-v1:{CHAT_MODEL}:{record['id']}".encode()).hexdigest()
        if parent_id in by_parent:
            wanted.update(by_parent[parent_id])
            continue
        print(f"Generating Q&A: {record['metadata']['source']}, page {record['metadata']['page']}", flush=True)
        pairs = generate_pairs(record["text"])
        if not pairs:
            raise ValueError("No Q&A pairs generated; existing index content was retained.")
        documents = [f"Question: {p['question']}\nAnswer: {p['answer']}" for p in pairs]
        ids = [hashlib.sha256(f"{parent_id}:{i}".encode()).hexdigest() for i in range(len(pairs))]
        # One write per passage: a completed passage can be reused on the next run.
        collection.upsert(
            ids=ids, documents=documents, embeddings=embed(documents),
            metadatas=[{**record["metadata"], "parent_id": parent_id,
                        "original_text": record["text"], "evidence": p["evidence"]}
                       for p in pairs],
        )
        wanted.update(ids)
        added += len(ids)
    stale = sorted(set(saved["ids"]) - wanted)
    if stale:
        collection.delete(ids=stale)
    return len(wanted), added


if __name__ == "__main__":
    try:
        total, added = ingest()
        print(f"Ready: {total} Q&A pairs indexed; {added} newly embedded.")
    except Exception as exc:
        raise SystemExit(f"Ingestion failed: {exc}") from exc
