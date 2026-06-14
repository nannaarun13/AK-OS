"""
Simple authentication module for Heavy-AI-OS.
Provides token validation and device identity stubs.
"""

from typing import Optional
try:
    from core.logger import logger
except ImportError:
    from logger import logger

ALLOWED_TOKENS = set()

class AuthError(Exception):
    pass

class AuthManager:
    """Basic auth manager for API access and device sync"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def validate_token(self, token: Optional[str]) -> bool:
        if not token:
            logger.warning("Missing auth token")
            return False
        if token in ALLOWED_TOKENS:
            return True
        logger.warning("Invalid auth token")
        return False
    
    def register_device(self, device_id: str):
        ALLOWED_TOKENS.add(device_id)
        logger.info(f"Device registered: {device_id}")
        return device_id

try:
    from core.lazy import LazyProxy

    def _make_auth_manager():
        return AuthManager()

    auth_manager = LazyProxy(_make_auth_manager)
except Exception:
    auth_manager = AuthManager()
