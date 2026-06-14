model = None
load_error = None


def _get_model():
    """Lazily import and construct the SentenceTransformer model."""
    global model, load_error
    if model is not None:
        return model

    try:
        from sentence_transformers import SentenceTransformer as _ST
    except Exception as exc:
        load_error = exc
        raise RuntimeError(f"sentence-transformers unavailable: {exc}") from exc

    model = _ST("all-MiniLM-L6-v2")
    return model


def embed(text):
    return _get_model().encode(text).tolist()


def available():
    try:
        import importlib
        return importlib.util.find_spec("sentence_transformers") is not None
    except Exception:
        return False
