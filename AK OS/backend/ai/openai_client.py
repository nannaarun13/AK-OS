import os

try:
    from dotenv import load_dotenv
except Exception:
    def load_dotenv():
        return False

load_dotenv()

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


class OpenAIClient:

    def __init__(self):

        self.api_key = os.getenv(
            "OPENAI_API_KEY"
        )

        self.model = os.getenv(
            "OPENAI_MODEL",
            "gpt-4o-mini"
        )

        self.client = None

        if (
            OpenAI
            and
            self.api_key
        ):

            try:

                self.client = OpenAI(
                    api_key=self.api_key
                )

            except Exception:

                self.client = None

    def generate(
        self,
        prompt
    ):

        if not self.client:

            return None

        try:

            response = (
                self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
            )

            return (
                response
                .choices[0]
                .message
                .content
            )

        except Exception:

            return None

    def health(self):

        return {
            "provider": "openai",
            "enabled":
            self.client is not None
        }


from core.lazy import LazyProxy

# Delay constructing the OpenAIClient until first use to avoid network/API setup at import time.
_openai_client = LazyProxy(OpenAIClient)


def ask_openai(prompt):

    return _openai_client.generate(
        prompt
    )
