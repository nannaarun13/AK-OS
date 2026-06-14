import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


def _split_paths(value: str):
    return [item.strip() for item in value.split(os.pathsep) if item.strip()]


class Config:
    OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
    MODEL_NAME = os.getenv("MODEL_NAME", "phi3")
    API_PORT = int(os.getenv("API_PORT", "7002"))

    VECTOR_DB_PATH = os.getenv(
        "AKOS_VECTOR_DB_PATH",
        str(BASE_DIR / "knowledge" / "vector_db")
    )
    EMBEDDING_MODEL = os.getenv(
        "AKOS_EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    REQUIRE_CONFIRMATION_FOR_DANGEROUS_ACTIONS = (
        os.getenv("AKOS_REQUIRE_CONFIRMATION", "true").lower()
        in {"1", "true", "yes", "on"}
    )
    ALLOWED_FILE_DIRECTORIES = _split_paths(
        os.getenv(
            "AKOS_ALLOWED_FILE_DIRECTORIES",
            os.pathsep.join([
                str(Path.home() / "Desktop"),
                str(Path.home() / "Documents"),
                str(Path.home() / "Downloads"),
                str(BASE_DIR),
            ])
        )
    )
    BLOCKED_APPLICATIONS = [
        app.strip()
        for app in os.getenv("AKOS_BLOCKED_APPLICATIONS", "").split(",")
        if app.strip()
    ]


class Settings:
    OLLAMA_URL = Config.OLLAMA_URL
    MODEL_NAME = Config.MODEL_NAME
    API_PORT = Config.API_PORT


try:
    from core.lazy import LazyProxy

    def _make_settings():
        return Settings()

    settings = LazyProxy(_make_settings)
except Exception:
    settings = Settings()
