from __future__ import annotations

import logging
import time
import threading
import traceback
from typing import Any, Dict, Optional

print("=" * 80)
print("CUSTOM ORCHESTRATOR LOADED")
print("=" * 80)

from core.logger import (
    log_agent,
    log_error
)

from core.security import (
    is_safe
)

try:
    from core.audit_logger import audit_logger
except ImportError:
    class _DummyAudit:
        def write(self, *args, **kwargs):
            pass

    audit_logger = _DummyAudit()

try:
    from core.governance import governance, ActionClass
except ImportError:
    governance = None
    ActionClass = None


class OrchestratorAgent:
    """
    AK OS OrchestratorAgent
    Handles command routing, agent management, security validation,
    audit logging, health monitoring, error handling, and AI fallback.
    """

    def __init__(self) -> None:
        self.logger = logging.getLogger("OrchestratorAgent")
        self.start_time: float = time.time()
        self.execution_history: list[Dict[str, Any]] = []
        self.agents: Dict[str, Any] = {}
        self.stats: Dict[str, int] = {
            "total_commands": 0,
            "total_errors": 0
        }
        self._lock = threading.Lock()
        self._init_agents()

    def _safe_construct(self, agent_cls: Any, name: str) -> Optional[Any]:
        try:
            agent = agent_cls()
            self.logger.info("Loaded agent: %s", name)
            return agent
        except Exception as e:
            log_error(f"Failed to load agent {name}: {e}")
            self.stats["total_errors"] += 1
            return None

    def _init_agents(self) -> None:
        # Load each agent independently, failures do not block others
        try:
            from agents.memory_agent import MemoryAgent
            self.agents["memory"] = self._safe_construct(MemoryAgent, "MemoryAgent")
        except ImportError as e:
            log_error(f"Failed to import MemoryAgent: {e}")
            self.stats["total_errors"] += 1

        try:
            from agents.browser_agent import BrowserAgent
            self.agents["browser"] = self._safe_construct(BrowserAgent, "BrowserAgent")
        except ImportError as e:
            log_error(f"Failed to import BrowserAgent: {e}")
            self.stats["total_errors"] += 1

        try:
            from agents.system_agent import SystemAgent
            self.agents["system"] = self._safe_construct(SystemAgent, "SystemAgent")
        except ImportError as e:
            log_error(f"Failed to import SystemAgent: {e}")
            self.stats["total_errors"] += 1

        try:
            from agents.project_agent import ProjectAgent
            self.agents["project"] = self._safe_construct(ProjectAgent, "ProjectAgent")
        except ImportError as e:
            log_error(f"Failed to import ProjectAgent: {e}")
            self.stats["total_errors"] += 1

        try:
            from agents.knowledge_agent import KnowledgeAgent
            self.agents["knowledge"] = self._safe_construct(KnowledgeAgent, "KnowledgeAgent")
        except ImportError as e:
            log_error(f"Failed to import KnowledgeAgent: {e}")
            self.stats["total_errors"] += 1

        try:
            from agents.coding_agent import CodingAgent
            self.agents["coding"] = self._safe_construct(CodingAgent, "CodingAgent")
        except ImportError as e:
            log_error(f"Failed to import CodingAgent: {e}")
            self.stats["total_errors"] += 1

    def normalize(self, command: str) -> str:
        normalized = command.strip().lower()
        replacements = {
            "launch": "open",
            "execute": "run",
            "terminate": "close"
        }
        for key, val in replacements.items():
            normalized = normalized.replace(key, val)
        return normalized

    def _remember_history(self, command: str, result: Any) -> None:
        with self._lock:
            self.execution_history.append({
                "timestamp": time.time(),
                "command": command,
                "result": result
            })
            if len(self.execution_history) > 500:
                self.execution_history.pop(0)

    def _run_agent(self, agent_name: str, command: str) -> Any:
        agent = self.agents.get(agent_name)
        if agent is None:
            log_error(f"Agent {agent_name} not available")
            self.stats["total_errors"] += 1
            return {"error": f"Agent {agent_name} not available"}
        try:
            result = agent.run(command)
            log_agent(agent_name, command)
            return result
        except Exception as e:
            log_error(f"Error running agent {agent_name}: {e}")
            self.stats["total_errors"] += 1
            return {"error": str(e)}

    def _run_project(self, command: str) -> Any:
        return self._run_agent("project", command)

    def run(self, command: str) -> Any:
        command = self.normalize(command)

        print("=" * 60)
        print("ORCHESTRATOR RECEIVED:", command)
        print("=" * 60)

        if not is_safe(command):
            audit_logger.write("orchestrator_command", {"command": command})
            return {"security": "Command blocked by security policy"}

        audit_logger.write("orchestrator_command", {"command": command})
        self.stats["total_commands"] += 1

        try:
            if "memory" in command:
                print("Selected Agent: Memory")
                result = self._run_agent("memory", command)

            elif "project" in command:
                print("Selected Agent: Project")
                result = self._run_project(command)

            elif "browser" in command or command.startswith("open "):
                print("Selected Agent: Browser")
                result = self._run_agent("browser", command)

            elif "system" in command:
                print("Selected Agent: System")
                result = self._run_agent("system", command)

            elif "code" in command or "python" in command:
                print("Selected Agent: Coding")
                result = self._run_agent("coding", command)

            elif "knowledge" in command or "info" in command:
                print("Selected Agent: Knowledge")
                result = self._run_agent("knowledge", command)

            else:
                print("No agent matched. Using AI Router fallback.")
                try:
                    from ai.router import router
                    if hasattr(router, "generate"):
                        result = router.generate(command)
                    elif hasattr(router, "run"):
                        result = router.run(command)
                    else:
                        result = {"error": "AI Router has no generate() or run() method"}
                except Exception as ai_error:
                    log_error(f"AI Router Error: {ai_error}")
                    result = {"error": str(ai_error)}

        except Exception as e:
            traceback.print_exc()
            log_error(f"Orchestrator error: {e}")
            self.stats["total_errors"] += 1
            result = {"error": str(e)}

        self._remember_history(command, result)

        if governance and ActionClass:
            governance.record_action(
                ActionClass.EXECUTED,
                "orchestrator.run",
                {"command": command, "result_type": type(result).__name__},
            )

        print("RESULT:")
        print(result)
        print("=" * 60)

        return result

    def health(self) -> Dict[str, Any]:
        uptime = time.time() - self.start_time
        history_count = len(self.execution_history)
        agent_status = {
            name: ("online" if agent is not None else "unavailable")
            for name, agent in self.agents.items()
        }
        return {
            "status": "online",
            "uptime_seconds": int(uptime),
            "history_count": history_count,
            "total_commands": self.stats["total_commands"],
            "errors": self.stats["total_errors"],
            "agents": agent_status
        }

    def shutdown(self) -> None:
        for name, agent in self.agents.items():
            if agent is not None and hasattr(agent, "shutdown"):
                try:
                    agent.shutdown()
                    self.logger.info("Shutdown agent: %s", name)
                except Exception as e:
                    log_error(f"Error shutting down agent {name}: {e}")
                    self.stats["total_errors"] += 1
        self.logger.info("OrchestratorAgent shutdown complete")


orchestrator = OrchestratorAgent()