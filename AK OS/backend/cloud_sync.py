import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List


BASE_DIR = Path(__file__).resolve().parent
CLOUD_MEMORY = Path(
    os.getenv("AKOS_CLOUD_MEMORY_FILE", str(BASE_DIR / "memory" / "cloud_memory.json"))
)


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def load_cloud_memory() -> List[Dict[str, Any]]:
    _ensure_parent(CLOUD_MEMORY)

    if not CLOUD_MEMORY.exists():
        save_cloud_memory([])
        return []

    try:
        with open(CLOUD_MEMORY, "r", encoding="utf-8") as handle:
            data = json.load(handle)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_cloud_memory(data) -> None:
    _ensure_parent(CLOUD_MEMORY)
    temp_path = CLOUD_MEMORY.with_suffix(CLOUD_MEMORY.suffix + ".tmp")

    with open(temp_path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=4, ensure_ascii=False)

    temp_path.replace(CLOUD_MEMORY)


def cloud_save(text):
    value = str(text or "").strip()

    if not value:
        return "Cloud memory text cannot be empty"

    data = load_cloud_memory()
    data.append({
        "text": value,
        "time": datetime.now().isoformat()
    })
    data = data[-1000:]
    save_cloud_memory(data)

    return "Saved to cloud memory"


def cloud_search(query):
    needle = str(query or "").lower().strip()
    if not needle:
        return "Search query cannot be empty"

    results = [
        item.get("text", "")
        for item in load_cloud_memory()
        if needle in item.get("text", "").lower()
    ]

    return "\n".join(results) if results else "No cloud memory found"


def get_cloud_data():
    data = load_cloud_memory()

    if not data:
        return "Cloud memory empty"

    text = "".join(f"- {item.get('text', '')}\n" for item in data)
    return text[:4000]
