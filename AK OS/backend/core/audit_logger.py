import json
import logging
import threading
from datetime import datetime
from pathlib import Path

# Base directory (two levels up from this file)
BASE_DIR = Path(__file__).resolve().parent.parent

# Audit logs directory
AUDIT_DIR = BASE_DIR / "logs"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

# JSON Lines audit file
AUDIT_FILE = AUDIT_DIR / "audit.jsonl"

# Logger setup
logger = logging.getLogger("AuditLogger")

# Thread lock for safe concurrent writes
_lock = threading.RLock()


class AuditLogger:
    @staticmethod
    def write(event_type: str, details: dict) -> None:
        """
        Write a structured audit record safely.
        """
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "details": details,
        }
        try:
            with _lock:
                with open(AUDIT_FILE, "a", encoding="utf-8") as f:
                    f.write(json.dumps(record) + "\n")
            logger.info("Audit logged: %s", event_type)
        except Exception as e:
            logger.error("Audit logger failure: %s", e)

    @staticmethod
    def command(command: str) -> None:
        AuditLogger.write("command_execution", {"command": command})

    @staticmethod
    def file_change(file_path: str) -> None:
        AuditLogger.write("file_change", {"file": file_path})

    @staticmethod
    def backup_created(path: str) -> None:
        AuditLogger.write("backup_created", {"backup": path})

    @staticmethod
    def project_scan(project_path: str) -> None:
        AuditLogger.write("project_scan", {"project": project_path})

    @staticmethod
    def repair(details: dict) -> None:
        AuditLogger.write("repair_operation", details)

    @staticmethod
    def security(details: dict) -> None:
        AuditLogger.write("security_event", details)

    @staticmethod
    def constitutional_action(record: dict) -> None:
        AuditLogger.write("constitutional_action", record)

    @staticmethod
    def amendment_proposed(entry: dict) -> None:
        AuditLogger.write("constitutional_amendment_proposed", entry)

    @staticmethod
    def constitution_loaded(summary: dict) -> None:
        AuditLogger.write("constitution_loaded", summary)


# Singleton instance
audit_logger = AuditLogger()
