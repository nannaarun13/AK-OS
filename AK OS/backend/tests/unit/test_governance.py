import json
from pathlib import Path

from core.governance import ActionClass, ConstitutionalGovernance, MANIFEST_PATH


def test_load_manifest_from_repo():
    gov = ConstitutionalGovernance.load()
    assert gov.version == "1.0.0-OMEGA"
    assert gov.status == "ratified"
    assert gov.priority_order[0] == "user_safety"
    assert "executed" in gov.action_classes


def test_record_action_validates_class():
    gov = ConstitutionalGovernance.load()
    record = gov.record_action(ActionClass.EXECUTED, "test.op", {"ok": True})
    assert record["action_class"] == "executed"
    assert record["constitution_version"] == gov.version


def test_propose_amendment_writes_pending_file(tmp_path, monkeypatch):
    pending = tmp_path / "amendments.pending.jsonl"
    monkeypatch.setattr("core.governance.AMENDMENTS_FILE", pending)

    gov = ConstitutionalGovernance.load()
    entry = gov.propose_amendment("Test amendment", proposer="unit-test")

    assert entry["status"] == "proposed"
    assert pending.exists()
    lines = pending.read_text(encoding="utf-8").strip().splitlines()
    assert json.loads(lines[-1])["summary"] == "Test amendment"


def test_manifest_file_exists():
    assert MANIFEST_PATH.exists()


def test_dashboard_snapshot_structure():
    gov = ConstitutionalGovernance.load()
    snapshot = gov.dashboard_snapshot(services={"OrchestratorAgent": {"status": "online"}})
    assert "maturity" in snapshot
    assert "overall" in snapshot["maturity"]
    assert "compliance_checks" in snapshot
    assert isinstance(snapshot["compliance_checks"], list)
