from ai.router import router

from core.logger import (
    log_agent,
    log_error
)

from core.audit_logger import (
    audit_logger
)


class CodingAgent:

    def __init__(self):

        self.name = "CodingAgent"

        self.stats = {
            "requests": 0,
            "errors": 0
        }

    # =====================================
    # PROMPT BUILDER
    # =====================================

    def build_prompt(
        self,
        task
    ):

        return f"""
You are AK OS Coding Agent.

You are a senior software engineer.

Requirements:

- Production ready code
- Error handling
- Clean architecture
- Python best practices
- Security conscious
- Performance optimized
- Explain only when necessary

TASK:

{task}
"""

    # =====================================
    # GENERATE CODE
    # =====================================

    def execute(
        self,
        task
    ):

        try:

            self.stats["requests"] += 1

            task = str(task).strip()

            if not task:
                return "Coding task missing."

            prompt = self.build_prompt(task)

            audit_logger.write(
                "coding_request",
                {
                    "task": task[:500]
                }
            )

            log_agent(
                "CodingAgent",
                task[:100]
            )

            try:

                result = router.generate(
                    prompt=prompt,
                    provider="ollama"
                )

            except Exception:

                result = router.generate(
                    prompt=prompt,
                    provider="auto"
                )

            if isinstance(result, dict):

                response = result.get(
                    "response",
                    str(result)
                )

            else:

                response = str(result)

            audit_logger.write(
                "coding_response",
                {
                    "length": len(response)
                }
            )

            return response

        except Exception as e:

            self.stats["errors"] += 1

            log_error(str(e))

            return (
                "Coding Agent Error\n\n"
                f"{str(e)}"
            )

    # =====================================
    # BUG FIX
    # =====================================

    def fix_code(
        self,
        code,
        error=None
    ):

        prompt = f"""
Analyze and repair this code.

Error:
{error}

Code:
{code}

Return fixed production-ready code.
"""

        return self.execute(prompt)

    # =====================================
    # EXPLAIN
    # =====================================

    def explain_code(
        self,
        code
    ):

        return self.execute(
            f"Explain this code:\n{code}"
        )

    # =====================================
    # REFACTOR
    # =====================================

    def refactor_code(
        self,
        code
    ):

        return self.execute(
            f"Refactor this code:\n{code}"
        )

    # =====================================
    # PROJECT ANALYSIS
    # =====================================

    def analyze_project(
        self,
        scan_result
    ):

        return self.execute(
            f"""
Analyze this project scan:

{scan_result}

Find:

- Bugs
- Missing imports
- Missing packages
- Security issues
- Performance issues
- Architecture issues
"""
        )

    # =====================================
    # ROUTER COMPATIBILITY
    # =====================================

    def run(
        self,
        task
    ):

        return self.execute(task)

    # =====================================
    # HEALTH
    # =====================================

    def health(
        self
    ):

        return {
            "agent": self.name,
            "status": "online",
            "requests": self.stats["requests"],
            "errors": self.stats["errors"]
        }


# ==========================================
# SINGLETON
# ==========================================

from core.lazy import LazyProxy

coding_agent = LazyProxy(
    CodingAgent
)


if __name__ == "__main__":

    agent = CodingAgent()

    print(
        agent.health()
    )