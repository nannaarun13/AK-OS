try:
    import requests
except Exception:
    requests = None


class OllamaClient:

    def __init__(self):

        self.base_url = "http://127.0.0.1:11434"

        self.model = "phi3"

    def generate(self, prompt):

        try:
            if requests is None:
                return "Ollama unavailable: requests is not installed"

            response = requests.post(

                f"{self.base_url}/api/generate",

                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },

                timeout=120
            )

            data = response.json()

            return data.get("response", "No response")

        except Exception as e:

            return f"Ollama Error: {str(e)}"
