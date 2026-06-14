from typing import Any

from core.lazy import LazyProxy


def _make_orchestrator() -> Any:
	# Import inside factory to avoid heavy work at module import time
	from .orchestrator_agent import OrchestratorAgent
	return OrchestratorAgent()


def _make_project_agent() -> Any:
	from .project_agent import ProjectAgent
	return ProjectAgent()


# Expose lazy singletons for backward compatibility and safe import-time behavior
orchestrator = LazyProxy(_make_orchestrator)
project_agent = LazyProxy(_make_project_agent)
