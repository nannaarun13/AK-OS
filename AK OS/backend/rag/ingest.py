from rag.chunker import chunk_text
from rag.embeddings import embed
import rag.vector_store as vector_store


def ingest_document(text):
    try:
        chunks = chunk_text(text)

        for i, chunk in enumerate(chunks):
            vector_store.add(
                ids=[str(i)],
                documents=[chunk],
                embeddings=[embed(chunk)],
            )
        return {"status": "ingested", "chunks": len(chunks)}
    except Exception as exc:
        return {"status": "unavailable", "error": str(exc)}
