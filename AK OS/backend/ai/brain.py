from ai.ollama_client import OllamaClient
from core.lazy import LazyProxy


class AKBrain:

    def __init__(self):
        # Lazily instantiate the underlying model client to avoid heavy startup costs
        self.ai = LazyProxy(OllamaClient)

    def think(self, prompt):
        return self.ai.generate(prompt)