from unittest.mock import MagicMock, patch

import pytest

from app.schemas.decision import (
    DecisionDiagnostics,
    DecisionReport,
    DecisionStatus,
)
from app.schemas.ml_analysis import MLAnalysisDiagnostics, MLAnalysisResult
from app.services.audit_service import AuditService

def _make_report(
    decision: DecisionStatus = DecisionStatus.ALLOW,
    reason: str = "Чувствительная информация не обнаружена",
    raw_response: str | None = None,
) -> DecisionReport:
    return DecisionReport(
        decision=decision,
        reason=reason,
        rule_results=[],
        ml_result=MLAnalysisResult(
            sensitive_data_found=False,
            fragments=[],
            diagnostics=MLAnalysisDiagnostics(
                model="test-model",
                inference_status="success",
                raw_response=raw_response,
            ),
        ),
        sensitive_fragments=[],
        diagnostics=DecisionDiagnostics(
            total_rule_matches=0,
            ml_fragments_count=0,
            total_fragments=0,
            ml_analysis_success=True,
        ),
    )

def _make_audit_log(id: int = 1) -> MagicMock:
    log = MagicMock()
    log.id = id
    log.status_id = 1
    log.result_id = None
    log.reason = None
    return log

@pytest.fixture
def svc() -> AuditService:
    return AuditService()

@pytest.fixture
def db() -> MagicMock:
    return MagicMock()

class TestCreateAuditLog:
    def test_returns_created_audit_log(self, svc: AuditService, db: MagicMock) -> None:
        returned = _make_audit_log(id=42)
        with (
            patch.object(svc, "_get_status_id", return_value=1),
            patch.object(svc._audit_repo, "create", return_value=returned),
        ):
            result = svc.create_audit_log(db, "file.docx", "abc", "alice", "bob", 1)
        assert result.id == 42

    def test_queries_received_status(self, svc: AuditService, db: MagicMock) -> None:
        with (
            patch.object(svc, "_get_status_id", return_value=1) as mock_status,
            patch.object(svc._audit_repo, "create", return_value=_make_audit_log()),
        ):
            svc.create_audit_log(db, "file.docx", "abc", "alice", "bob", 1)
        mock_status.assert_called_once_with(db, "RECEIVED")

    def test_creates_via_repository(self, svc: AuditService, db: MagicMock) -> None:
        with (
            patch.object(svc, "_get_status_id", return_value=1),
            patch.object(svc._audit_repo, "create", return_value=_make_audit_log()) as mock_create,
        ):
            svc.create_audit_log(db, "file.docx", "abc", "alice", "bob", 1)
        mock_create.assert_called_once()

class TestUpdateStatus:
    def test_updates_status_and_commits(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=3),
        ):
            svc.update_status(db, 1, "PARSED")
        assert audit_log.status_id == 3
        db.commit.assert_called_once()

    def test_does_nothing_when_log_not_found(self, svc: AuditService, db: MagicMock) -> None:
        with patch.object(svc._audit_repo, "get_by_id", return_value=None):
            svc.update_status(db, 999, "PARSED")
        db.commit.assert_not_called()

    def test_passes_correct_status_name(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=2) as mock_status,
        ):
            svc.update_status(db, 1, "PROCESSED")
        mock_status.assert_called_once_with(db, "PROCESSED")

class TestSaveDecisionReport:
    def test_audit_log_set_completed(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=5) as mock_status,
            patch.object(svc, "_get_result_id", return_value=1),
            patch.object(svc._report_repo, "create"),
        ):
            svc.save_decision_report(db, 1, _make_report())
        mock_status.assert_called_with(db, "COMPLETED")
        assert audit_log.status_id == 5

    def test_result_allowed_for_allow_decision(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=5),
            patch.object(svc, "_get_result_id", return_value=10) as mock_result,
            patch.object(svc._report_repo, "create"),
        ):
            svc.save_decision_report(db, 1, _make_report(DecisionStatus.ALLOW))
        mock_result.assert_called_once_with(db, "ALLOWED")

    def test_result_blocked_for_deny_decision(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=5),
            patch.object(svc, "_get_result_id", return_value=20) as mock_result,
            patch.object(svc._report_repo, "create"),
        ):
            svc.save_decision_report(db, 1, _make_report(DecisionStatus.DENY))
        mock_result.assert_called_once_with(db, "BLOCKED")

    def test_reason_saved_to_audit_log(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        report = _make_report(reason="По результатам ML анализа")
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=5),
            patch.object(svc, "_get_result_id", return_value=1),
            patch.object(svc._report_repo, "create"),
        ):
            svc.save_decision_report(db, 1, report)
        assert audit_log.reason == "По результатам ML анализа"

    def test_commits_audit_log_changes(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=5),
            patch.object(svc, "_get_result_id", return_value=1),
            patch.object(svc._report_repo, "create"),
        ):
            svc.save_decision_report(db, 1, _make_report())
        db.commit.assert_called_once()

    def test_report_saved_to_db(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=5),
            patch.object(svc, "_get_result_id", return_value=1),
            patch.object(svc._report_repo, "create") as mock_create,
        ):
            svc.save_decision_report(db, 1, _make_report())
        mock_create.assert_called_once()

    def test_raw_response_stripped_from_ml(self, svc: AuditService, db: MagicMock) -> None:
        audit_log = _make_audit_log()
        report = _make_report(raw_response="секретный_ответ_модели")
        captured: list = []
        with (
            patch.object(svc._audit_repo, "get_by_id", return_value=audit_log),
            patch.object(svc, "_get_status_id", return_value=5),
            patch.object(svc, "_get_result_id", return_value=1),
            patch.object(svc._report_repo, "create", side_effect=lambda db, r: captured.append(r)),
        ):
            svc.save_decision_report(db, 1, report)
        assert captured, "create не был вызван"
        stored_ml = captured[0].ml_result
        assert "raw_response" not in stored_ml.get("diagnostics", {})
