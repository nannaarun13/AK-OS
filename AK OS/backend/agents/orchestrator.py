import logging
from datetime import datetime

try:
    from agents.orchestrator_agent import OrchestratorAgent
except ImportError:
    from orchestrator_agent import OrchestratorAgent


class AgentOrchestrator:
    """
    Legacy Adapter: Maintains backward compatibility for scripts
    expecting the old AgentOrchestrator signature.
    """

    def __init__(self):
        self.logger = logging.getLogger("AKOS.LegacyOrchestrator")
        self.core_orchestrator = OrchestratorAgent()

        # Provide backward-compatible agent references if available
        self.agents = {}
        if hasattr(self.core_orchestrator, "agents"):
            self.agents.update(self.core_orchestrator.agents)

        self.logger.info("Legacy AgentOrchestrator proxy initialized.")

    def register(self, name: str, agent: object) -> None:
        self.agents[name] = agent
        self.logger.info(f"Registered external agent plugin: {name}")

    def unregister(self, name: str) -> bool:
        if name in self.agents:
            del self.agents[name]
            self.logger.info(f"Unregistered agent: {name}")
            return True
        return False

    def list_agents(self) -> list[str]:
        return list(self.agents.keys())

    def has_agent(self, name: str) -> bool:
        return name in self.agents

    def execute(self, agent_name: str, task: str) -> dict:
        """
        Legacy execute method. Routes all tasks through auto_route
        for safety and consistency.
        """
        return self.auto_route(task)

    def auto_route(self, task: str) -> dict:
        try:
            result = self.core_orchestrator.run(task)
            return {
                "status": "success",
                "task": task,
                "result": result,
                "timestamp": str(datetime.now())
            }
        except Exception as e:
            self.logger.error(f"Legacy routing error: {e}")
            return {
                "status": "error",
                "task": task,
                "error": str(e),
                "timestamp": str(datetime.now())
            }

    def get_history(self) -> dict:
        return {
            "total": len(self.core_orchestrator.execution_history),
            "history": self.core_orchestrator.execution_history
        }

    def health(self) -> dict:
        return self.core_orchestrator.health()


# Global instance for old scripts importing `from orchestrator import orchestrator`
try:
    from core.lazy import LazyProxy
    orchestrator = LazyProxy(AgentOrchestrator)
except Exception:
    orchestrator = AgentOrchestrator()
