from fastapi import APIRouter

try:
    from agents.orchestrator_agent import OrchestratorAgent
except ImportError:
    from backend.agents.orchestrator_agent import OrchestratorAgent

router = APIRouter()
try:
    from core.lazy import LazyProxy

    def _make_orchestrator():
        from agents.orchestrator_agent import OrchestratorAgent as _Orch
        return _Orch()

    orchestrator = LazyProxy(_make_orchestrator)
except Exception:
    orchestrator = OrchestratorAgent()


@router.get("/ask")
def ask(prompt: str):
    try:
        result = orchestrator.run(prompt)
        return {"status": "success", "prompt": prompt, "response": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}
