import json
import os
import datetime


MEMORY_FILE = "memory/memory_store.json"


class MemoryManager:

    def __init__(self):

        os.makedirs("memory", exist_ok=True)

    def load(self):

        if not os.path.exists(MEMORY_FILE):

            return []

        try:

            with open(

                MEMORY_FILE,
                "r",
                encoding="utf-8"

            ) as f:

                return json.load(f)

        except:

            return []

    def save(self, memory):

        with open(

            MEMORY_FILE,
            "w",
            encoding="utf-8"

        ) as f:

            json.dump(

                memory,
                f,
                indent=4,
                ensure_ascii=False

            )

    def remember(self, user, ai):

        memory = self.load()

        memory.append({

            "time": str(datetime.datetime.now()),
            "user": user,
            "ai": ai

        })

        memory = memory[-500:]

        self.save(memory)