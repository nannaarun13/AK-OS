import json
import logging
import time
from pathlib import Path
from typing import Any, Dict

from core.audit_logger import audit_logger
from core.logger import log_agent
from core.backup_manager import backup_manager

try:
    from memory.memory_manager import MemoryManager
except ImportError:
    MemoryManager = None


class MemoryAgent:
    """
    AK OS Persistent Memory System
    """

    def __init__(self, memory_file: str | Path | None = None):
        self.logger = logging.getLogger("AKOS.MemoryAgent")

        self.base_dir = Path(__file__).resolve().parent.parent
        self.memory_dir = self.base_dir / "memory"
        self.memory_dir.mkdir(parents=True, exist_ok=True)

        self.memory_file = Path(memory_file) if memory_file else self.memory_dir / "memory.json"
        self.start_time = time.time()
        self.data = self.load()

    # ==========================================
    # DEFAULT
    # ==========================================
    def _default_data(self) -> Dict[str, Any]:
        return {
            "memory": {},
            "aliases": {},
            "history": []
        }

    # ==========================================
    # LOAD
    # ==========================================
    def load(self) -> Dict[str, Any]:
        try:
            if self.memory_file.exists():
                with open(self.memory_file, "r", encoding="utf-8") as handle:
                    data = json.load(handle)

                if isinstance(data, dict):
                    data.setdefault("memory", {})
                    data.setdefault("aliases", {})
                    data.setdefault("history", [])
                    return data
        except Exception as exc:
            self.logger.error("Failed loading memory: %s", exc)

        return self._default_data()

    # ==========================================
    # SAVE
    # ==========================================
    def save(self) -> None:
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.memory_file.with_suffix(self.memory_file.suffix + ".tmp")

        with open(temp_path, "w", encoding="utf-8") as handle:
            json.dump(self.data, handle, indent=4, ensure_ascii=False)

        temp_path.replace(self.memory_file)

    # ==========================================
    # MEMORY
    # ==========================================
    def remember(self, key: str, value: Any) -> str:
        key = str(key or "").strip().lower()
        if not key:
            return "Memory key cannot be empty."

        try:
            if backup_manager and self.memory_file.exists():
                backup_manager.create_file_backup(self.memory_file)
        except Exception:
            pass

        self.data["memory"][key] = value
        self.save()

        audit_logger.write("memory_saved", {"key": key})
        log_agent("MemoryAgent", f"Saved {key}")

        return f"Remembered {key}"

    def recall(self, key: str) -> Any:
        key = str(key or "").strip().lower()
        return self.data["memory"].get(key)

    def forget(self, key: str) -> str:
        key = str(key or "").strip().lower()
        if key in self.data["memory"]:
            del self.data["memory"][key]
            self.save()
            audit_logger.write("memory_deleted", {"key": key})
            return f"Forgot {key}"
        return f"{key} not found"

    # ==========================================
    # SEARCH
    # ==========================================
    def search_memory(self, text: str) -> Dict[str, Any]:
        text = str(text).lower()
        results = {}
        for key, value in self.data["memory"].items():
            if text in key.lower() or text in str(value).lower():
                results[key] = value
        return results

    # ==========================================
    # ALIASES
    # ==========================================
    def add_alias(self, alias: str, actual: str) -> str:
        alias = str(alias).strip().lower()
        actual = str(actual).strip()
        self.data["aliases"][alias] = actual
        self.save()
        return f"Alias saved: {alias}"

    def get_alias(self, alias: str) -> Any:
        return self.data["aliases"].get(str(alias).strip().lower())

    # ==========================================
    # HISTORY
    # ==========================================
    def add_history(self, command: str) -> None:
        self.data["history"].append({
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "command": str(command)
        })
        self.data["history"] = self.data["history"][-500:]
        self.save()

    def get_history(self, limit: int = 20) -> list[Dict[str, Any]]:
        return self.data["history"][-int(limit):]

    def clear_history(self) -> str:
        self.data["history"] = []
        self.save()
        return "Memory history cleared"

    # ==========================================
    # PROJECTS
    # ==========================================
    def save_project(self, name: str, path: str) -> str:
        return self.remember(f"project_{name}", path)

    def get_project(self, name: str) -> Any:
        return self.recall(f"project_{name}")

    def save_project_meta(self, project: str, data: Any) -> str:
        return self.remember(f"project_meta_{project}", data)

    def get_project_meta(self, project: str) -> Any:
        return self.recall(f"project_meta_{project}")

    # ==========================================
    # AGENT MEMORY
    # ==========================================
    def remember_agent(self, agent: str, key: str, value: Any) -> str:
        return self.remember(f"agent_{agent}_{key}", value)

    def recall_agent(self, agent: str, key: str) -> Any:
        return self.recall(f"agent_{agent}_{key}")

    # ==========================================
    # USER PREFERENCES
    # ==========================================
    def save_preference(self, key: str, value: Any) -> str:
        return self.remember(f"pref_{key}", value)

    def get_preference(self, key: str) -> Any:
        return self.recall(f"pref_{key}")

    # ==========================================
    # LIST
    # ==========================================
    def list_memory(self) -> Dict[str, Any]:
        return self.data["memory"]

    def list_aliases(self) -> Dict[str, str]:
        return self.data["aliases"]

    def get_all(self) -> Dict[str, Any]:
        return self.data

    # ==========================================
    # STATS
    # ==========================================
    def stats(self) -> Dict[str, int]:
        return {
            "memory_items": len(self.data["memory"]),
            "aliases": len(self.data["aliases"]),
            "history": len(self.data["history"])
        }

    # ==========================================
    # HEALTH
    # ==========================================
    def health(self) -> Dict[str, Any]:
        return {
            "status": "online",
            "uptime_seconds": round(time.time() - self.start_time, 2),
            "memory_items": len(self.data["memory"]),
            "aliases": len(self.data["aliases"]),
            "history_count": len(self.data["history"])
        }

    # ==========================================
    # SHUTDOWN
    # ==========================================
    def shutdown(self) -> str:
        self.save()
        return "MemoryAgent shutdown complete"
