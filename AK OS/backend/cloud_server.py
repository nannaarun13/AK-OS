import os
from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel

from cloud_sync import cloud_save, cloud_search, load_cloud_memory

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None


MONGO_URL = os.getenv("AKOS_MONGO_URL", "")

app = FastAPI(
    title="AK OS Cloud Memory",
    version="1.0.1"
)


class MemoryData(BaseModel):
    text: str


class CloudMemoryRepository:
    def __init__(self):
        self.collection = None

        if MongoClient and MONGO_URL and "YOUR_MONGODB_CONNECTION_URL" not in MONGO_URL:
            try:
                client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=3000)
                client.admin.command("ping")
                self.collection = client["ak_ai_os"]["memory"]
            except Exception:
                self.collection = None

    @property
    def backend(self):
        return "mongodb" if self.collection is not None else "json"

    def save(self, text: str):
        if self.collection is None:
            return cloud_save(text)

        self.collection.insert_one({
            "text": text,
            "time": datetime.now().isoformat()
        })
        return "Saved to cloud memory"

    def search(self, query: str):
        if self.collection is None:
            result = cloud_search(query)
            return [] if result == "No cloud memory found" else result.splitlines()

        results = []
        for item in self.collection.find({}, {"_id": 0, "text": 1}):
            text = item.get("text", "")
            if query.lower() in text.lower():
                results.append(text)
        return results

    def all(self):
        if self.collection is None:
            return load_cloud_memory()

        return list(self.collection.find({}, {"_id": 0}))


try:
    from core.lazy import LazyProxy

    def _make_repository():
        return CloudMemoryRepository()

    repository = LazyProxy(_make_repository)
except Exception:
    repository = CloudMemoryRepository()


@app.get("/status")
def status():
    return {
        "status": "online",
        "backend": repository.backend
    }


@app.post("/save")
def save_memory(data: MemoryData):
    text = str(data.text or "").strip()

    if not text:
        return {
            "status": "error",
            "message": "Memory text cannot be empty"
        }

    return {
        "status": "saved",
        "backend": repository.backend,
        "message": repository.save(text)
    }


@app.get("/search/{query}")
def search_memory(query: str):
    return {
        "backend": repository.backend,
        "results": repository.search(query)
    }


@app.get("/memory")
def get_memory():
    return repository.all()
