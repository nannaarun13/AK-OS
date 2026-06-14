from __future__ import annotations

import os
import json
import logging
import threading
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from core.logger import log_info, log_error, log_agent
from core.audit_logger import audit_logger

try:
    from dotenv import load_dotenv
except Exception:
    def load_dotenv() -> bool:
        return False

try:
    import requests
except Exception:
    requests = None

load_dotenv()

# =====================================================
# OPTIONAL PROVIDERS
# =====================================================

try:
    from ai.openai_client import ask_openai
except Exception:
    def ask_openai(prompt: str) -> Optional[str]:
        return None

try:
    from ai.gemini_client import ask_gemini
except Exception:
    def ask_gemini(prompt: str) -> Optional[str]:
        return None

# =====================================================
# CONFIG
# =====================================================

OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "phi3")

AI_DIR: Path = Path(__file__).resolve().parent
HISTORY_FILE: Path = AI_DIR / "history.json"

# =====================================================
# ROUTER
# =====================================================

class AIRouter:
    """
    AI Router for managing multiple providers (Ollama, OpenAI, Gemini).
    Provides auto-detection, fallback, structured logging, history tracking,
    and health reporting.
    """

    def __init__(self) -> None:
        self.created_at: str = str(datetime.now())
        self.history: list[Dict[str, Any]] = []
        self._lock = threading.Lock()

        self.providers: Dict[str, Any] = {
            "ollama": self.ask_ollama_provider,
            "gemini": self.ask_gemini_provider,
            "openai": self.ask_openai_provider,
        }

        self.provider_stats: Dict[str, Dict[str, int]] = {
            "ollama": {"success": 0, "fail": 0},
            "gemini": {"success": 0, "fail": 0},
            "openai": {"success": 0, "fail": 0},
        }

        self.task_routes: Dict[str, str] = {
            "code": "ollama",
            "python": "ollama",
            "debug": "ollama",
            "fix": "ollama",
            "fastapi": "ollama",
            "api": "ollama",
            "database": "ollama",
            "story": "gemini",
            "poem": "gemini",
            "creative": "gemini",
            "hello": "ollama",
            "hi": "ollama",
        }

        self.load_history()
        self._self_test()
        log_info("AI Router Initialized")

    # =================================================
    # HISTORY
    # =================================================

    def load_history(self) -> None:
        try:
            if HISTORY_FILE.exists():
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
        except Exception:
            self.history = []

    def save_history(self) -> None:
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def _update_history(self, provider: str, prompt: str, response: str) -> None:
        with self._lock:
            self.history.append({
                "time": str(datetime.now()),
                "provider": provider,
                "prompt": prompt,
                "response": str(response)[:500],
            })
            self.history = self.history[-500:]
            self.save_history()

    # =================================================
    # PROVIDER DETECTION
    # =================================================

    def detect_provider(self, prompt: str) -> str:
        if not prompt:
            return "ollama"
        lower = prompt.lower()
        for keyword, provider in self.task_routes.items():
            if keyword in lower:
                return provider
        return "ollama"

    # =================================================
    # PROVIDERS
    # =================================================

    def ask_openai_provider(self, prompt: str) -> Optional[str]:
        try:
            result = ask_openai(prompt)
            if result:
                self.provider_stats["openai"]["success"] += 1
            else:
                self.provider_stats["openai"]["fail"] += 1
            return result
        except Exception:
            self.provider_stats["openai"]["fail"] += 1
            traceback.print_exc()
            return None

    def ask_gemini_provider(self, prompt: str) -> Optional[str]:
        try:
            result = ask_gemini(prompt)
            if result:
                self.provider_stats["gemini"]["success"] += 1
            else:
                self.provider_stats["gemini"]["fail"] += 1
            return result
        except Exception:
            self.provider_stats["gemini"]["fail"] += 1
            traceback.print_exc()
            return None

    def ask_ollama_provider(self, prompt: str) -> Optional[str]:
        if requests is None:
            log_error("Requests package not available for Ollama provider")
            return None
        retries = 2
        for attempt in range(retries):
            try:
                response = requests.post(
                    OLLAMA_URL,
                    json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
                    timeout=60,
                )
                if response.status_code != 200:
                    self.provider_stats["ollama"]["fail"] += 1
                    continue
                data = response.json()
                result = data.get("response")
                if result:
                    self.provider_stats["ollama"]["success"] += 1
                    return result
            except Exception:
                self.provider_stats["ollama"]["fail"] += 1
                traceback.print_exc()
        return None

    # =================================================
    # GENERATE
    # =================================================

    def generate(self, prompt: str, provider: Optional[str] = None) -> Dict[str, Any]:
        timestamp = str(datetime.now())
        if not prompt:
            return {
                "provider": "none",
                "response": "Prompt cannot be empty.",
                "success": False,
                "timestamp": timestamp,
            }

        if provider is None or provider == "auto":
            provider = self.detect_provider(prompt)

        response = None
        if provider in self.providers:
            response = self.providers[provider](prompt)

        if not response:
            for fallback in ["ollama", "gemini", "openai"]:
                if fallback == provider:
                    continue
                response = self.providers[fallback](prompt)
                if response:
                    provider = fallback
                    break

        success = bool(response)
        if not success:
            response = "All AI providers failed."

        self._update_history(provider, prompt, response)

        log_agent("Router", f"Provider={provider}, Success={success}")
        audit_logger.write("router_generate", {"provider": provider, "success": success})

        return {
            "provider": provider,
            "response": response,
            "success": success,
            "timestamp": timestamp,
        }

    # =================================================
    # HEALTH
    # =================================================

    def health(self) -> Dict[str, Any]:
        return {
            "status": "online",
            "model": OLLAMA_MODEL,
            "history_count": len(self.history),
            "providers": self.provider_stats,
            "created_at": self.created_at,
        }

    # =================================================
    # SELF TEST
    # =================================================

    def _self_test(self) -> None:
        try:
            test_prompt = "hello"
            result = self.generate(test_prompt, provider="ollama")
            log_info(f"Self-test result: {result}")
        except Exception as e:
            log_error(f"Self-test failed: {e}")
            traceback.print_exc()


# =====================================================
# GLOBAL
# =====================================================

from core.lazy import LazyProxy

router = LazyProxy(AIRouter)
