from ai.router import router

import traceback
import datetime

from core.logger import (
log_info,
log_error,
log_agent
)

from core.audit_logger import audit_logger

# =========================================================

# BRAIN

# =========================================================

class Brain:

```
def __init__(self):

    self.created_at = str(
        datetime.datetime.now()
    )

    self.memory = []

    self.max_memory = 1000

    self.stats = {
        "requests": 0,
        "errors": 0
    }

    log_info("AK OS Brain Initialized")

# =====================================================
# THINK
# =====================================================

def think(self, prompt):

    try:

        if not prompt:
            return "Prompt is empty."

        self.stats["requests"] += 1

        log_agent(
            "Brain",
            f"Processing prompt: {str(prompt)[:100]}"
        )

        audit_logger.write(
            "brain_prompt",
            {
                "prompt": str(prompt)[:500]
            }
        )

        print("\n" + "=" * 60)
        print("[BRAIN] Processing Prompt")
        print(f"[PROMPT] {prompt}")
        print("=" * 60)

        result = router.generate(prompt)

        if not isinstance(result, dict):
            response = str(result)

            self.memory.append({
                "time": str(
                    datetime.datetime.now()
                ),
                "provider": "unknown",
                "prompt": prompt,
                "response": response[:1000]
            })

            self.memory = self.memory[
                -self.max_memory:
            ]

            return response

        provider = result.get(
            "provider",
            "unknown"
        )

        response = result.get(
            "response",
            "No response generated"
        )

        self.memory.append({

            "time": str(
                datetime.datetime.now()
            ),

            "provider": provider,

            "prompt": prompt,

            "response": str(response)[:1000]

        })

        self.memory = self.memory[
            -self.max_memory:
        ]

        audit_logger.write(
            "brain_response",
            {
                "provider": provider,
                "response_preview":
                    str(response)[:500]
            }
        )

        print(
            f"[BRAIN] Provider Used: "
            f"{provider}"
        )

        return response

    except Exception as e:

        traceback.print_exc()

        self.stats["errors"] += 1

        log_error(str(e))

        audit_logger.write(
            "brain_error",
            {
                "error": str(e)
            }
        )

        return (

            "AK OS Brain Failure\n\n"

            f"Error:\n{e}"
        )

# =====================================================
# CHAT
# =====================================================

def chat(self, prompt):

    return self.think(prompt)

# =====================================================
# MEMORY
# =====================================================

def get_memory(self):

    return {

        "total": len(
            self.memory
        ),

        "memory": self.memory

    }

# =====================================================
# CLEAR MEMORY
# =====================================================

def clear_memory(self):

    self.memory = []

    audit_logger.write(
        "memory_cleared",
        {}
    )

    return {

        "status":
            "memory cleared"

    }

# =====================================================
# HEALTH
# =====================================================

def health(self):

    router_health = router.health()

    return {

        "status": "online",

        "brain":
            "AK OS Brain Active",

        "router":
            router_health,

        "memory_items":
            len(self.memory),

        "created_at":
            self.created_at,

        "total_requests":
            self.stats["requests"],

        "errors":
            self.stats["errors"]

    }
```

# =========================================================

# GLOBAL INSTANCE (LAZY)

# =========================================================

try:

```
from core.lazy import LazyProxy

def _make_brain():

    return Brain()

brain = LazyProxy(
    _make_brain
)

def think(prompt):

    return brain.think(
        prompt
    )
```

except Exception:

```
brain = Brain()

def think(prompt):

    return brain.think(
        prompt
    )
```

# =========================================================

# TEST MODE

# =========================================================

if **name** == "**main**":

```
print("\n" + "=" * 60)
print("AK OS BRAIN TEST")
print("=" * 60)

while True:

    user_prompt = input(
        "\nYou: "
    )

    if user_prompt.lower() in [

        "exit",
        "quit",
        "stop"

    ]:

        print(
            "\nAK OS Shutdown"
        )

        break

    result = brain.think(
        user_prompt
    )

    print(
        f"\nAI:\n{result}"
    )
