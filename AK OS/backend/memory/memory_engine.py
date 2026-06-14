import json
import os
from datetime import datetime


class MemoryEngine:

    def __init__(self):

        self.memory_dir = "memory"

        self.memory_file = os.path.join(
            self.memory_dir,
            "memory.json"
        )

        os.makedirs(
            self.memory_dir,
            exist_ok=True
        )

        if not os.path.exists(
            self.memory_file
        ):
            self._write_memory([])

    # =====================================
    # INTERNAL HELPERS
    # =====================================

    def _write_memory(self, data):

        with open(
            self.memory_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                data,
                f,
                indent=4,
                ensure_ascii=False
            )

    # =====================================
    # LOAD MEMORY
    # =====================================

    def load_memory(self):

        try:

            with open(
                self.memory_file,
                "r",
                encoding="utf-8"
            ) as f:

                return json.load(f)

        except json.JSONDecodeError:

            self._write_memory([])

            return []

        except Exception:

            return []

    # =====================================
    # SAVE MEMORY
    # =====================================

    def save_memory(
        self,
        user,
        ai
    ):

        user = str(user).strip()

        if not user:
            return False

        memories = self.load_memory()

        memories.append(
            {
                "time": datetime.now().isoformat(),
                "user": user,
                "ai": ai
            }
        )

        # Keep last 1000 memories
        memories = memories[-1000:]

        self._write_memory(memories)

        return True

    # =====================================
    # SEARCH MEMORY
    # =====================================

    def search_memory(self, query):

        query = query.lower().strip()

        if not query:
            return "Search query missing."

        memories = self.load_memory()

        results = []

        for memory in memories:

            user_text = (
                memory.get("user", "")
                .lower()
            )

            ai_text = (
                memory.get("ai", "")
                .lower()
            )

            if (
                query in user_text
                or
                query in ai_text
            ):
                results.append(memory)

        if not results:
            return (
                f"No memory found for: "
                f"{query}"
            )

        output = []

        for i, memory in enumerate(
            results[-10:],
            start=1
        ):

            output.append(
                f"""
MEMORY #{i}
TIME : {memory.get('time')}
USER : {memory.get('user')}
AI   : {memory.get('ai')}
"""
            )

        return "\n".join(output)

    # =====================================
    # SHOW MEMORY
    # =====================================

    def show_memory(self):

        memories = self.load_memory()

        if not memories:
            return "No memories stored."

        output = []

        for i, memory in enumerate(
            memories[-10:],
            start=1
        ):

            output.append(
                f"""
MEMORY #{i}
TIME : {memory.get('time')}
USER : {memory.get('user')}
AI   : {memory.get('ai')}
"""
            )

        return "\n".join(output)

    # =====================================
    # MEMORY COUNT
    # =====================================

    def memory_count(self):

        return len(
            self.load_memory()
        )

    # =====================================
    # CLEAR MEMORY
    # =====================================

    def clear_memory(self):

        self._write_memory([])

        return "Memory cleared."

    # =====================================
    # EXPORT MEMORY
    # =====================================

    def export_memory(
        self,
        export_file="memory/export.json"
    ):

        memories = self.load_memory()

        with open(
            export_file,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                memories,
                f,
                indent=4,
                ensure_ascii=False
            )

        return (
            f"Memory exported to "
            f"{export_file}"
        )

    # =====================================
    # HEALTH
    # =====================================

    def health(self):

        return {
            "status": "online",
            "memory_count": self.memory_count(),
            "memory_file": self.memory_file
        }