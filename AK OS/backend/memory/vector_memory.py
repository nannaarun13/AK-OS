class VectorMemory:
    def __init__(self):
        # Defer heavy imports until first use
        self.available = False
        self.error = None
        self.client = None
        self.collection = None
        self.encoder = None

    def _ensure_available(self):
        if self.available or self.error:
            return
        try:
            import chromadb
            from sentence_transformers import SentenceTransformer
            # initialize client and encoder lazily
            self.client = chromadb.Client()
            self.collection = self.client.get_or_create_collection("ak_memory")
            self.encoder = SentenceTransformer("all-MiniLM-L6-v2")
            self.available = True
        except Exception as exc:
            self.error = exc

    def remember(self, text):
        self._ensure_available()
        if not self.available:
            return {"status": "unavailable", "error": str(self.error)}

        embedding = self.encoder.encode(text).tolist()
        self.collection.add(
            documents=[text],
            embeddings=[embedding],
            ids=[str(hash(text))]
        )
        return {"status": "remembered"}

    def search(self, query):
        self._ensure_available()
        if not self.available:
            return {"status": "unavailable", "error": str(self.error)}

        embedding = self.encoder.encode(query).tolist()
        return self.collection.query(
            query_embeddings=[embedding],
            n_results=5
        )


try:
    from core.lazy import LazyProxy

    def _make_vector_memory():
        from memory.vector_memory import VectorMemory as _VM
        return _VM()

    vector_memory = LazyProxy(_make_vector_memory)
except Exception:
    vector_memory = VectorMemory()
