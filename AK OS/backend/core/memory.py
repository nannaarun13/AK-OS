import json
from pathlib import Path
from typing import Any, Dict, List

MEMORY_FILE = Path("data/memory.json")


class MemoryManager:
    def __init__(self, memory_file: str | Path = MEMORY_FILE):
        self.memory_file = Path(memory_file)

        self.memory_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    def load(self) -> List[Dict[str, Any]]:
        if not self.memory_file.exists():
            return []

        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def save(self, data: List[Dict[str, Any]]) -> None:
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)

        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def remember(self, user: str, ai: str) -> None:
        memory = self.load()

        memory.append({
            "user": user,
            "ai": ai
        })

        memory = memory[-500:]
        self.save(memory)

    def recent(self, limit: int = 5) -> List[Dict[str, Any]]:
        return self.load()[-limit:]


memory_manager = MemoryManager()


def load_memory() -> List[Dict[str, Any]]:
    return memory_manager.load()


def save_memory(data: List[Dict[str, Any]]) -> None:
    memory_manager.save(data)


def remember(user: str, ai: str) -> None:
    memory_manager.remember(user, ai)


def get_recent_memory(limit: int = 5) -> List[Dict[str, Any]]:
    return memory_manager.recent(limit)


if __name__ == "__main__":
    remember("Hello", "Hi there")
    print(get_recent_memory())
