from rag.vector_store import collection
from rag.embeddings import embed

def retrieve(query):

    try:
        results = collection.query(
            query_embeddings=[
                embed(query)
            ],
            n_results=5
        )

        return results["documents"]
    except Exception as exc:
        return {
            "status": "unavailable",
            "error": str(exc)
        }
