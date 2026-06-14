"""
Permissions and Safety Layer for Heavy-AI-OS
Prevents dangerous automation actions
"""

from typing import List, Dict, Any, Callable
from dataclasses import dataclass
from enum import Enum
try:
    from core.config import Config
    from core.logger import logger
except ImportError:
    from config import Config
    from logger import logger

class PermissionLevel(Enum):
    """Permission levels"""
    SAFE = "safe"           # Always allowed
    CONFIRMATION = "confirmation"  # Requires user confirmation
    DANGEROUS = "dangerous" # Blocked by default
    FORBIDDEN = "forbidden" # Never allowed

@dataclass
class Permission:
    """Represents a permission"""
    name: str
    description: str
    level: PermissionLevel
    resource: str = None

class PermissionManager:
    """Manages AI automation permissions"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize permission manager"""
        self.confirmations_required = {}
        self.blocked_actions = set()
        self.user_preferences = {}
        
        # Define dangerous actions
        self.dangerous_actions = {
            "delete_file": Permission(
                "delete_file",
                "Delete a file from disk",
                PermissionLevel.DANGEROUS
            ),
            "modify_system_settings": Permission(
                "modify_system_settings",
                "Modify system settings",
                PermissionLevel.DANGEROUS
            ),
            "install_software": Permission(
                "install_software",
                "Install new software",
                PermissionLevel.DANGEROUS
            ),
            "execute_command": Permission(
                "execute_command",
                "Execute system command",
                PermissionLevel.DANGEROUS
            ),
            "access_sensitive_files": Permission(
                "access_sensitive_files",
                "Access sensitive system files",
                PermissionLevel.DANGEROUS
            ),
            "close_application": Permission(
                "close_application",
                "Force close an application",
                PermissionLevel.DANGEROUS
            ),
            "modify_passwords": Permission(
                "modify_passwords",
                "Modify password or credentials",
                PermissionLevel.DANGEROUS
            )
        }
    
    def check_permission(self, action: str, resource: str = None) -> bool:
        """Check if an action is permitted"""
        
        # Check if action is in blocked list
        if action in self.blocked_actions:
            logger.warning(f"Action blocked: {action}")
            return False
        
        # Check if dangerous action
        if action in self.dangerous_actions:
            perm = self.dangerous_actions[action]
            
            if perm.level == PermissionLevel.FORBIDDEN:
                logger.error(f"Action forbidden: {action}")
                return False
            
            if perm.level == PermissionLevel.DANGEROUS and Config.REQUIRE_CONFIRMATION_FOR_DANGEROUS_ACTIONS:
                logger.warning(f"Action requires confirmation: {action}")
                return False
        
        # Check file path restrictions
        if resource and self._is_restricted_path(resource):
            logger.error(f"Access to restricted path: {resource}")
            return False
        
        return True
    
    def _is_restricted_path(self, path: str) -> bool:
        """Check if path is restricted"""
        import os
        
        # Normalize path
        path = os.path.normpath(path).lower()
        
        # Check against allowed directories
        for allowed_dir in Config.ALLOWED_FILE_DIRECTORIES:
            if path.startswith(os.path.normpath(allowed_dir).lower()):
                return False
        
        return True
    
    def request_confirmation(self, action: str, details: str = "") -> bool:
        """Request user confirmation for action"""
        message = f"⚠️  Confirmation required: {action}"
        if details:
            message += f"\nDetails: {details}"
        
        logger.warning(message)
        # This would be connected to user confirmation mechanism
        # For now, return False (deny)
        return False
    
    def is_application_allowed(self, app_name: str) -> bool:
        """Check if application is allowed"""
        blocked = [app.strip().lower() for app in Config.BLOCKED_APPLICATIONS if app.strip()]
        return app_name.lower() not in blocked
    
    def sanitize_command(self, command: str) -> str:
        """Sanitize command to remove dangerous operations"""
        # Remove common destructive commands
        dangerous_keywords = [
            "rm -rf",
            "format",
            "delete",
            "drop database",
            "truncate"
        ]
        
        cmd_lower = command.lower()
        for keyword in dangerous_keywords:
            if keyword in cmd_lower:
                logger.error(f"Dangerous command detected: {keyword}")
                raise PermissionError(f"Command contains dangerous operation: {keyword}")
        
        return command
    
    def log_action(self, action: str, resource: str = None, allowed: bool = True):
        """Log action attempt"""
        status = "ALLOWED" if allowed else "BLOCKED"
        message = f"[PERMISSION] {status}: {action}"
        if resource:
            message += f" on {resource}"
        
        if allowed:
            logger.debug(message)
        else:
            logger.warning(message)
    
    def allow_action(self, action: str):
        """Explicitly allow an action"""
        if action in self.blocked_actions:
            self.blocked_actions.remove(action)
        logger.info(f"Action allowed: {action}")
    
    def block_action(self, action: str):
        """Explicitly block an action"""
        self.blocked_actions.add(action)
        logger.warning(f"Action blocked: {action}")
    
    def set_user_preference(self, action: str, preference: bool):
        """Set user preference for an action"""
        self.user_preferences[action] = preference
        logger.info(f"User preference set - {action}: {preference}")
    
    def get_user_preference(self, action: str, default: bool = False) -> bool:
        """Get user preference for an action"""
        return self.user_preferences.get(action, default)

# Global permission manager instance
permission_manager = PermissionManager()

# Safety decorator
def require_permission(action: str):
    """Decorator to enforce permissions on functions"""
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            resource = kwargs.get('resource', None)
            
            if not permission_manager.check_permission(action, resource):
                permission_manager.log_action(action, resource, False)
                raise PermissionError(f"Action not permitted: {action}")
            
            permission_manager.log_action(action, resource, True)
            return func(*args, **kwargs)
        
        return wrapper
    return decorator
