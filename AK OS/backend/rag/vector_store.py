from pathlib import Path


class NullCollection:
    def __init__(self, reason):
        self.reason = reason

    def add(self, *args, **kwargs):
        raise RuntimeError(f"Vector store unavailable: {self.reason}")

    def query(self, *args, **kwargs):
        raise RuntimeError(f"Vector store unavailable: {self.reason}")


_client = None
collection = None


def _ensure_collection():
    """Lazily ensure a ChromaDB collection is available.

    Imports `chromadb` only when first required to avoid import-time overhead.
    """
    global _client, collection
    if collection is not None:
        return collection

    try:
        import chromadb
    except Exception as exc:
        collection = NullCollection(exc)
        return collection

    vector_path = Path(__file__).resolve().parent.parent / "knowledge" / "vector_db"
    vector_path.mkdir(parents=True, exist_ok=True)
    if _client is None:
        _client = chromadb.PersistentClient(path=str(vector_path))
    collection = _client.get_or_create_collection("ak_memory")
    return collection


def add(*args, **kwargs):
    col = _ensure_collection()
    return col.add(*args, **kwargs)


def query(*args, **kwargs):
    col = _ensure_collection()
    return col.query(*args, **kwargs)


def available():
    try:
        import importlib
        return importlib.util.find_spec("chromadb") is not None
    except Exception:
        return False
