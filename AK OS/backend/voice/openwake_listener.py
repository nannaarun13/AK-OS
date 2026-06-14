model = None
load_error = None

try:
    from openwakeword.model import Model
except Exception as exc:
    Model = None
    load_error = exc


def _get_model():
    global model
    if Model is None:
        raise RuntimeError(f"openwakeword unavailable: {load_error}")
    if model is None:
        model = Model()
    return model


def detect(audio_chunk):
    try:
        return _get_model().predict(audio_chunk)
    except Exception as exc:
        return {
            "status": "unavailable",
            "error": str(exc)
        }
