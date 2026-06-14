from core.logger import (
    log_agent,
    log_error
)

from core.audit_logger import (
    audit_logger
)

import logging
import time
import importlib.util

from typing import Any, Dict


class KnowledgeAgent:
    """
    AK OS Knowledge Agent

    Features:
    - RAG Retrieval
    - Knowledge Search
    - Audit Logging
    - Statistics
    - Health Monitoring
    - Future Vector Search Support
    """

    def __init__(self):

        self.logger = logging.getLogger(
            "AKOS.KnowledgeAgent"
        )

        self.start_time = time.time()

        self.stats = {
            "queries": 0,
            "errors": 0
        }

    # =====================================
    # SEARCH
    # =====================================

    def search(
        self,
        query
    ):

        try:

            self.stats["queries"] += 1

            audit_logger.write(
                "knowledge_query",
                {
                    "query": str(query)[:500]
                }
            )

            log_agent(
                "KnowledgeAgent",
                str(query)[:100]
            )

            from rag.retriever import retrieve

            result = retrieve(query)

            audit_logger.write(
                "knowledge_result",
                {
                    "success": True
                }
            )

            return result

        except Exception as exc:

            self.stats["errors"] += 1

            log_error(str(exc))

            self.logger.warning(
                "Knowledge retrieval unavailable: %s",
                exc
            )

            return {
                "status": "unavailable",
                "message": (
                    "Knowledge retrieval "
                    "dependencies "
                    "are not available."
                ),
                "error": str(exc)
            }

    # =====================================
    # ASK
    # =====================================

    def ask(
        self,
        query
    ):

        return self.search(query)

    # =====================================
    # ROUTER
    # =====================================

    def run(
        self,
        task
    ):

        return self.search(task)

    # =====================================
    # HEALTH
    # =====================================

    def health(
        self
    ) -> Dict[str, Any]:

        try:

            chroma_spec = importlib.util.find_spec(
                "chromadb"
            )

            st_spec = importlib.util.find_spec(
                "sentence_transformers"
            )

            rag_available = bool(
                chroma_spec and st_spec
            )

        except Exception:

            rag_available = False

        return {
            "status": "online",
            "service": "knowledge_agent",
            "rag_available": rag_available,
            "uptime_seconds": round(
                time.time() - self.start_time,
                2
            ),
            "queries": self.stats["queries"],
            "errors": self.stats["errors"]
        }

    # =====================================
    # SHUTDOWN
    # =====================================

    def service_shutdown(
        self
    ):

        audit_logger.write(
            "knowledge_shutdown",
            {}
        )

        return (
            "KnowledgeAgent "
            "service stopped"
        )


try:

    from core.lazy import LazyProxy

    knowledge = LazyProxy(
        KnowledgeAgent
    )

except Exception:

    knowledge = KnowledgeAgent()


if __name__ == "__main__":

    agent = KnowledgeAgent()

    print(
        agent.search(
            "What is AK OS?"
        )
    )

    print(
        agent.health()
    )