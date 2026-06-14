"""
AK OS Security Core
Location: core/security.py

Features:
- Prompt safety validation
- Action permission validation
- Command risk scoring
- File protection
- Dangerous path detection
- Audit-friendly responses
"""

import re
from pathlib import Path

# Dangerous commands
BLOCKED_COMMANDS = {
    "format c",
    "delete system32",
    "wipe computer",
    "factory reset",
    "destroy pc",
    "rm -rf /",
    "shutdown -s",
    "shutdown /s",
    "diskpart clean",
    "del /f /s /q",
}

# Allowed AK OS actions
ALLOWED_ACTIONS = {
    "search",
    "remember",
    "code",
    "read_pdf",
    "scan_project",
    "analyze_project",
    "voice_command",
    "open_file",
    "read_file",
    "create_file",
    "backup_project",
    "generate_code",
}

# Protected folders
PROTECTED_PATHS = [
    "C:\\Windows",
    "C:\\Program Files",
    "C:\\Program Files (x86)",
    "/etc",
    "/boot",
    "/sys",
]


def is_safe(prompt: str) -> bool:
    """
    Check whether prompt contains dangerous instructions.
    """
    if not prompt:
        return False

    prompt = str(prompt).lower()

    for command in BLOCKED_COMMANDS:
        # Regex to catch variations with spaces or case
        pattern = re.compile(r"\b" + re.escape(command) + r"\b", re.IGNORECASE)
        if pattern.search(prompt):
            return False

    return True


def allowed(action: str) -> bool:
    """
    Check whether action is allowed.
    """
    if not action:
        return False

    return str(action).lower() in ALLOWED_ACTIONS


def get_risk_score(text: str) -> int:
    """
    Risk Score:
    0 = Safe
    100 = Critical
    """
    if not text:
        return 100

    text = text.lower()
    score = 0

    for command in BLOCKED_COMMANDS:
        if command in text:
            score += 50

    keywords = [
        "delete",
        "remove",
        "erase",
        "destroy",
        "shutdown",
        "format",
        "wipe",
        "kill process",
    ]

    for keyword in keywords:
        if keyword in text:
            score += 10

    return min(score, 100)


def is_protected_path(path: str) -> bool:
    """
    Prevent accidental modification of protected locations.
    """
    if not path:
        return True

    try:
        resolved = Path(path).resolve()
        for protected in PROTECTED_PATHS:
            protected_path = Path(protected).resolve()
            if str(resolved).startswith(str(protected_path)):
                return True
    except Exception:
        return True  # Fail safe: treat unknown paths as protected

    return False


def validate_file_operation(path: str) -> dict:
    """
    Validate file operations.
    """
    if is_protected_path(path):
        return {
            "allowed": False,
            "reason": "Protected system path",
        }

    return {
        "allowed": True,
        "reason": "OK",
    }


def security_report(text: str) -> dict:
    """
    Generate detailed security report.
    """
    safe = is_safe(text)
    risk = get_risk_score(text)

    detected_commands = [cmd for cmd in BLOCKED_COMMANDS if cmd in text.lower()]
    detected_keywords = [
        kw
        for kw in [
            "delete",
            "remove",
            "erase",
            "destroy",
            "shutdown",
            "format",
            "wipe",
            "kill process",
        ]
        if kw in text.lower()
    ]

    return {
        "safe": safe,
        "risk_score": risk,
        "approved": safe and risk < 50,
        "blocked_commands_detected": detected_commands,
        "keywords_detected": detected_keywords,
        "reason": (
            "Blocked command found"
            if detected_commands
            else "Suspicious keywords detected"
            if detected_keywords
            else "OK"
        ),
    }
