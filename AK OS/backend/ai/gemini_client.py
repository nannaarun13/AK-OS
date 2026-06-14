import os
import warnings

try:
    from dotenv import load_dotenv
except Exception:
    def load_dotenv():
        return False

load_dotenv()

warnings.filterwarnings("ignore")

try:
    import google.generativeai as genai
except Exception:
    genai = None


def ask_gemini(prompt):

    if genai is None:
        return None

    api_key = os.getenv(
        "GEMINI_API_KEY",
        ""
    )

    if not api_key:
        return None

    try:

        genai.configure(
            api_key=api_key
        )

        model = genai.GenerativeModel(
            "gemini-1.5-flash"
        )

        response = (
            model.generate_content(
                prompt
            )
        )

        return response.text

    except Exception:

        return None
