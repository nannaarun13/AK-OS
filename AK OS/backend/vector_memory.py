"""
Vector Memory System for Heavy-AI-OS
Provides semantic memory with embeddings for intelligent recall
"""

import os
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

try:
    from core.config import Config
    from core.logger import logger
except ImportError:
    from config import Config
    from logger import logger

@dataclass
class MemoryEntry:
    """Represents a memory entry"""
    id: str
    content: str
    embedding: List[float] = None
    timestamp: datetime = None
    source: str = "unknown"
    importance: float = 0.5
    tags: List[str] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.tags is None:
            self.tags = []

class VectorMemory:
    """Vector-based semantic memory system"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize vector memory"""
        self.memory_entries: Dict[str, MemoryEntry] = {}
        self.backup_file = os.path.join(Config.VECTOR_DB_PATH, "memory_backup.json")
        
        os.makedirs(Config.VECTOR_DB_PATH, exist_ok=True)
        
        # Try to load ChromaDB, fallback to local storage
        try:
            import chromadb
            self.chroma_client = chromadb.Client()
            self.collection = self.chroma_client.get_or_create_collection(
                name="memory",
                metadata={"hnsw:space": "cosine"}
            )
            self.use_chroma = True
            logger.info("ChromaDB initialized for vector memory")
        except ImportError:
            logger.warning("ChromaDB not available, using local storage")
            self.use_chroma = False
            self.load_backup()
    
    def add_memory(self, content: str, source: str = "unknown", 
                   importance: float = 0.5, tags: List[str] = None) -> str:
        """Add a memory entry"""
        import uuid
        memory_id = str(uuid.uuid4())
        
        # Create embedding
        embedding = self._get_embedding(content)
        
        entry = MemoryEntry(
            id=memory_id,
            content=content,
            embedding=embedding,
            source=source,
            importance=importance,
            tags=tags or []
        )
        
        self.memory_entries[memory_id] = entry
        
        if self.use_chroma:
            self.collection.add(
                ids=[memory_id],
                embeddings=[embedding],
                documents=[content],
                metadatas=[{
                    "source": source,
                    "importance": importance,
                    "timestamp": entry.timestamp.isoformat(),
                    "tags": ",".join(tags or [])
                }]
            )
        
        self.save_backup()
        logger.debug(f"Memory added: {memory_id}")
        return memory_id
    
    def search_memory(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search memory semantically"""
        query_embedding = self._get_embedding(query)
        
        if self.use_chroma:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            memories = []
            for i, doc in enumerate(results['documents'][0]):
                memories.append({
                    "id": results['ids'][0][i],
                    "content": doc,
                    "distance": results['distances'][0][i],
                    "metadata": results['metadatas'][0][i]
                })
            return memories
        else:
            # Local similarity search
            return self._local_search(query_embedding, top_k)
    
    def _local_search(self, query_embedding: List[float], top_k: int) -> List[Dict[str, Any]]:
        """Local similarity search using cosine similarity"""
        from sklearn.metrics.pairwise import cosine_similarity
        
        if not self.memory_entries:
            return []
        
        # Calculate similarities
        similarities = []
        for memory_id, entry in self.memory_entries.items():
            if entry.embedding:
                similarity = cosine_similarity(
                    [query_embedding],
                    [entry.embedding]
                )[0][0]
                similarities.append((memory_id, similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top_k
        results = []
        for memory_id, similarity in similarities[:top_k]:
            entry = self.memory_entries[memory_id]
            results.append({
                "id": memory_id,
                "content": entry.content,
                "distance": 1 - similarity,  # Convert to distance
                "metadata": {
                    "source": entry.source,
                    "importance": entry.importance,
                    "timestamp": entry.timestamp.isoformat(),
                    "tags": ",".join(entry.tags)
                }
            })
        
        return results
    
    def _get_embedding(self, text: str) -> List[float]:
        """Get embedding for text"""
        try:
            from sentence_transformers import SentenceTransformer
            if not hasattr(self, '_embedder'):
                self._embedder = SentenceTransformer(Config.EMBEDDING_MODEL)
            embedding = self._embedder.encode(text).tolist()
            return embedding
        except ImportError:
            logger.warning("sentence-transformers not installed, using zero embedding")
            return [0.0] * 384  # Default embedding size
    
    def delete_memory(self, memory_id: str):
        """Delete a memory entry"""
        if memory_id in self.memory_entries:
            del self.memory_entries[memory_id]
            if self.use_chroma:
                self.collection.delete(ids=[memory_id])
            self.save_backup()
            logger.debug(f"Memory deleted: {memory_id}")
    
    def save_backup(self):
        """Save memory backup to disk"""
        try:
            backup_data = []
            for memory_id, entry in self.memory_entries.items():
                backup_data.append({
                    "id": entry.id,
                    "content": entry.content,
                    "source": entry.source,
                    "importance": entry.importance,
                    "tags": entry.tags,
                    "timestamp": entry.timestamp.isoformat()
                })
            
            with open(self.backup_file, 'w') as f:
                json.dump(backup_data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save memory backup: {e}")
    
    def load_backup(self):
        """Load memory from backup"""
        try:
            if os.path.exists(self.backup_file):
                with open(self.backup_file, 'r') as f:
                    backup_data = json.load(f)
                
                for entry_data in backup_data:
                    embedding = self._get_embedding(entry_data['content'])
                    entry = MemoryEntry(
                        id=entry_data['id'],
                        content=entry_data['content'],
                        embedding=embedding,
                        source=entry_data.get('source', 'unknown'),
                        importance=entry_data.get('importance', 0.5),
                        tags=entry_data.get('tags', [])
                    )
                    self.memory_entries[entry.id] = entry
                logger.info(f"Loaded {len(self.memory_entries)} memory entries from backup")
        except Exception as e:
            logger.error(f"Failed to load memory backup: {e}")
    
    def get_all_memories(self) -> List[Dict[str, Any]]:
        """Get all memories"""
        return [
            {
                "id": entry.id,
                "content": entry.content,
                "source": entry.source,
                "importance": entry.importance,
                "tags": entry.tags,
                "timestamp": entry.timestamp.isoformat()
            }
            for entry in self.memory_entries.values()
        ]
    
    def clear_all(self):
        """Clear all memories"""
        self.memory_entries.clear()
        if self.use_chroma:
            self.collection.delete(where={})  # Delete all
        logger.warning("All memories cleared")

# Global vector memory instance — initialize lazily to avoid heavy imports at import-time
try:
    from core.lazy import LazyProxy

    def _make_vector_memory():
        return VectorMemory()

    vector_memory = LazyProxy(_make_vector_memory)
except Exception:
    vector_memory = VectorMemory()
