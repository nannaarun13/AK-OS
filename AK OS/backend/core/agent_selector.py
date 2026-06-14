from agents.coding_agent import coding_agent

try:
    from core.lazy import LazyProxy
    def _make_orchestrator():
        from agents.orchestrator_agent import OrchestratorAgent as _O
        return _O()

    def _make_memory():
        from agents.memory_agent import MemoryAgent as _M
        return _M()

    browser = LazyProxy(_make_orchestrator)
    memory = LazyProxy(_make_memory)
except Exception:
    from agents.orchestrator_agent import OrchestratorAgent
    from agents.memory_agent import MemoryAgent
    browser = OrchestratorAgent()
    memory = MemoryAgent()

def execute(intent, command):

    if intent == "browser":
        return browser.run(command)

    if intent == "memory":
        return memory.run(command)

    if intent == "coding":
        if hasattr(coding_agent, "run"):
            return coding_agent.run(command)
        return coding_agent(command)

    return None
