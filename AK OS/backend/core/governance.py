"""
AK OS Constitutional Governance Core
Loads the ratified manifest and enforces action classification + audit trails.
"""

from __future__ import annotations

import json
import logging
import threading
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger("AKOS.Governance")

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_DIR.parent
MANIFEST_PATH = REPO_ROOT / "governance" / "constitution.manifest.json"
AMENDMENTS_FILE = REPO_ROOT / "governance" / "amendments.pending.jsonl"
AUDIT_FILE = BACKEND_DIR / "logs" / "audit.jsonl"
CURSOR_RULE_PATH = REPO_ROOT / ".cursor" / "rules" / "akos-constitution.mdc"

DEFAULT_MANIFEST = {
    "document": "AKOS_OMEGA_INFINITE_CONSTITUTION",
    "version": "1.0.0-OMEGA",
    "status": "ratified",
    "priority_order": [
        "user_safety",
        "user_authority",
        "security",
        "privacy",
        "truthfulness",
        "reliability",
        "compliance",
        "transparency",
        "sustainability",
        "performance",
        "innovation",
        "expansion",
    ],
    "action_classes": [
        "planned",
        "simulated",
        "recommended",
        "authorized",
        "executed",
    ],
    "expansion_cycle": [
        "discover",
        "evaluate",
        "validate",
        "govern",
        "recommend",
        "integrate",
    ],
}


class ActionClass(str, Enum):
    PLANNED = "planned"
    SIMULATED = "simulated"
    RECOMMENDED = "recommended"
    AUTHORIZED = "authorized"
    EXECUTED = "executed"


class ConstitutionalGovernance:
    def __init__(self, manifest: dict[str, Any]) -> None:
        self._manifest = manifest
        self._lock = threading.RLock()
        self._loaded_at = datetime.now(timezone.utc).isoformat()

    @property
    def version(self) -> str:
        return str(self._manifest.get("version", "unknown"))

    @property
    def status(self) -> str:
        return str(self._manifest.get("status", "unknown"))

    @property
    def priority_order(self) -> list[str]:
        return list(self._manifest.get("priority_order", DEFAULT_MANIFEST["priority_order"]))

    @property
    def action_classes(self) -> list[str]:
        return list(self._manifest.get("action_classes", DEFAULT_MANIFEST["action_classes"]))

    def summary(self) -> dict[str, Any]:
        return {
            "document": self._manifest.get("document"),
            "version": self.version,
            "status": self.status,
            "effective_date": self._manifest.get("effective_date"),
            "loaded_at": self._loaded_at,
            "source_path": str(MANIFEST_PATH),
            "priority_order": self.priority_order,
            "action_classes": self.action_classes,
            "expansion_cycle": self._manifest.get("expansion_cycle", []),
        }

    def validate_action_class(self, action_class: str) -> bool:
        return action_class in self.action_classes

    def record_action(
        self,
        action_class: ActionClass | str,
        operation: str,
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        label = action_class.value if isinstance(action_class, ActionClass) else str(action_class)
        if not self.validate_action_class(label):
            raise ValueError(f"Invalid action class: {label}")

        record = {
            "constitution_version": self.version,
            "action_class": label,
            "operation": operation,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "details": details or {},
        }

        try:
            from core.audit_logger import audit_logger

            audit_logger.constitutional_action(record)
        except Exception as exc:
            logger.warning("Failed to audit constitutional action: %s", exc)

        return record

    def propose_amendment(self, summary: str, proposer: str = "user") -> dict[str, Any]:
        entry = {
            "constitution_version": self.version,
            "summary": summary,
            "proposer": proposer,
            "status": "proposed",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        with self._lock:
            AMENDMENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(AMENDMENTS_FILE, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry) + "\n")

        try:
            from core.audit_logger import audit_logger

            audit_logger.amendment_proposed(entry)
        except Exception as exc:
            logger.warning("Failed to audit amendment proposal: %s", exc)

        return entry

    def _read_audit_events(self, limit: int = 200) -> list[dict[str, Any]]:
        if not AUDIT_FILE.exists():
            return []
        events: list[dict[str, Any]] = []
        try:
            with open(AUDIT_FILE, encoding="utf-8") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        events.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except Exception as exc:
            logger.warning("Failed to read audit log: %s", exc)
            return []
        return events[-limit:]

    def _read_pending_amendments(self) -> list[dict[str, Any]]:
        if not AMENDMENTS_FILE.exists():
            return []
        entries: list[dict[str, Any]] = []
        try:
            with open(AMENDMENTS_FILE, encoding="utf-8") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except Exception as exc:
            logger.warning("Failed to read amendments: %s", exc)
        return entries

    def _service_online_ratio(self, services: dict[str, Any] | None) -> float:
        if not services:
            return 0.0
        total = len(services)
        if total == 0:
            return 0.0
        online = sum(
            1
            for item in services.values()
            if isinstance(item, dict) and item.get("status") in {"online", "unknown"}
        )
        return online / total

    def dashboard_snapshot(self, services: dict[str, Any] | None = None) -> dict[str, Any]:
        events = self._read_audit_events()
        amendments = self._read_pending_amendments()
        constitutional_events = [
            event for event in events if event.get("event_type") == "constitutional_action"
        ]
        security_events = [
            event for event in events if event.get("event_type") == "security_event"
        ]

        online_ratio = self._service_online_ratio(services)
        manifest_ok = MANIFEST_PATH.exists()
        cursor_rule_ok = CURSOR_RULE_PATH.exists()

        try:
            from core.config import Config

            confirmation_required = Config.REQUIRE_CONFIRMATION_FOR_DANGEROUS_ACTIONS
        except Exception:
            confirmation_required = True

        maturity = {
            "governance": 95 if self.status == "ratified" and manifest_ok else 60,
            "security": min(
                100,
                70 + (10 if confirmation_required else 0) + (10 if security_events else 0) + (10 if manifest_ok else 0),
            ),
            "architecture": round(online_ratio * 100),
            "reliability": min(100, 65 + min(len(constitutional_events) * 3, 25) + round(online_ratio * 10)),
            "compliance": round(
                sum(
                    [
                        25 if self.status == "ratified" else 0,
                        25 if manifest_ok else 0,
                        25 if cursor_rule_ok else 0,
                        25 if AUDIT_FILE.exists() else 0,
                    ]
                )
            ),
        }
        overall = round(sum(maturity.values()) / len(maturity))

        compliance_checks = [
            {"id": "constitution_ratified", "label": "Constitution ratified", "passed": self.status == "ratified"},
            {"id": "manifest_present", "label": "Manifest on disk", "passed": manifest_ok},
            {"id": "cursor_rule_active", "label": "Cursor governance rule", "passed": cursor_rule_ok},
            {"id": "audit_logging", "label": "Audit log active", "passed": AUDIT_FILE.exists()},
            {"id": "action_classification", "label": "Action classes defined", "passed": len(self.action_classes) >= 5},
            {"id": "dangerous_action_gate", "label": "Dangerous action confirmation", "passed": confirmation_required},
        ]

        recent_actions = []
        for event in reversed(constitutional_events[-10:]):
            details = event.get("details", {})
            recent_actions.append(
                {
                    "timestamp": event.get("timestamp"),
                    "action_class": details.get("action_class"),
                    "operation": details.get("operation"),
                }
            )

        return {
            "constitution": self.summary(),
            "maturity": {**maturity, "overall": overall},
            "compliance_checks": compliance_checks,
            "metrics": {
                "constitutional_actions": len(constitutional_events),
                "security_events": len(security_events),
                "pending_amendments": len(amendments),
                "services_online_ratio": round(online_ratio, 2),
            },
            "pending_amendments": amendments[-5:],
            "recent_constitutional_actions": recent_actions,
            "services": services or {},
        }

    @classmethod
    def load(cls, manifest_path: Path | None = None) -> ConstitutionalGovernance:
        path = manifest_path or MANIFEST_PATH
        manifest = dict(DEFAULT_MANIFEST)

        if path.exists():
            try:
                with open(path, encoding="utf-8") as handle:
                    loaded = json.load(handle)
                manifest.update(loaded)
                logger.info("Constitution manifest loaded: %s (%s)", manifest.get("version"), path)
            except Exception as exc:
                logger.error("Failed to load manifest at %s: %s — using defaults", path, exc)
        else:
            logger.warning("Manifest not found at %s — using embedded defaults", path)

        return cls(manifest)


governance = ConstitutionalGovernance.load()
