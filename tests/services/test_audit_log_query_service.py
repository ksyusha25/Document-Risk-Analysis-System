from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from app.services.audit_log_query_service import AuditLogQueryService

def _report(
    decision_reason: str = "Чувствительная информация не обнаружена",
    sensitive_fragments: list | None = None,
    rule_results: list | None = None,
    ml_result: dict | None = None,
) -> MagicMock:
    r = MagicMock()
    r.decision_reason = decision_reason
    r.sensitive_fragments = sensitive_fragments
    r.rule_results = rule_results
    r.ml_result = ml_result
    r.created_at = datetime(2024, 1, 1, tzinfo=timezone.utc)
    return r

def _log(
    id: int = 1,
    file_name: str = "doc.docx",
    sender: str = "alice",
    recipient: str = "bob",
    status_name: str = "COMPLETED",
    result_name: str | None = "ALLOWED",
    channel_name: str = "email",
    reason: str | None = None,
    exception_id: int | None = None,
    timestamp: datetime | None = None,
) -> MagicMock:
    log = MagicMock()
    log.id = id
    log.file_name = file_name
    log.file_hash = "abc123"
    log.sender = sender
    log.recipient = recipient
    log.reason = reason
    log.exception_id = exception_id
    log.timestamp = timestamp or datetime(2024, 1, id, tzinfo=timezone.utc)

    log.status = MagicMock()
    log.status.name = status_name

    if result_name is not None:
        log.result = MagicMock()
        log.result.name = result_name
    else:
        log.result = None

    log.channel = MagicMock()
    log.channel.name = channel_name

    return log

@pytest.fixture
def svc() -> AuditLogQueryService:
    return AuditLogQueryService()

@pytest.fixture
def db() -> MagicMock:
    return MagicMock()

class TestFirstPage:
    def test_returns_items_and_pagination_meta(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        logs = [_log(id=1), _log(id=2)]
        with patch.object(svc._repo, "list_with_filters", return_value=(logs, 2)):
            response = svc.list_audit_logs(db, page=1, page_size=20)
        assert len(response.items) == 2
        assert response.page == 1
        assert response.page_size == 20
        assert response.total == 2

    def test_first_page_uses_zero_offset(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db, page=1, page_size=10)
        _, kwargs = mock_list.call_args
        assert kwargs["offset"] == 0
        assert kwargs["limit"] == 10

    def test_second_page_offset_correct(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db, page=2, page_size=10)
        _, kwargs = mock_list.call_args
        assert kwargs["offset"] == 10

    def test_item_fields_mapped_correctly(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        ts = datetime(2024, 6, 1, tzinfo=timezone.utc)
        log = _log(id=7, file_name="report.pdf", sender="ivan", recipient="maria",
                   status_name="COMPLETED", result_name="BLOCKED",
                   channel_name="chat", reason="По результатам ML анализа",
                   exception_id=3, timestamp=ts)
        with patch.object(svc._repo, "list_with_filters", return_value=([log], 1)):
            response = svc.list_audit_logs(db)
        item = response.items[0]
        assert item.id == 7
        assert item.file_name == "report.pdf"
        assert item.sender == "ivan"
        assert item.recipient == "maria"
        assert item.channel == "chat"
        assert item.status == "COMPLETED"
        assert item.result == "BLOCKED"
        assert item.reason == "По результатам ML анализа"
        assert item.exception_id == 3
        assert item.timestamp == ts

class TestFilterByStatus:
    def test_status_passed_to_repo(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db, status="COMPLETED")
        _, kwargs = mock_list.call_args
        assert kwargs["status"] == "COMPLETED"

    def test_status_none_by_default(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db)
        _, kwargs = mock_list.call_args
        assert kwargs["status"] is None

class TestFilterByResult:
    def test_result_passed_to_repo(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db, result="BLOCKED")
        _, kwargs = mock_list.call_args
        assert kwargs["result"] == "BLOCKED"

    def test_result_none_mapped_correctly(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        log = _log(result_name=None)
        with patch.object(svc._repo, "list_with_filters", return_value=([log], 1)):
            response = svc.list_audit_logs(db)
        assert response.items[0].result is None

class TestFilterBySender:
    def test_sender_passed_to_repo(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db, sender="ivan")
        _, kwargs = mock_list.call_args
        assert kwargs["sender"] == "ivan"

class TestTotal:
    def test_total_reflects_repo_count(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 57)):
            response = svc.list_audit_logs(db)
        assert response.total == 57

    def test_page_size_capped_at_100(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            response = svc.list_audit_logs(db, page_size=999)
        assert response.page_size == 100
        _, kwargs = mock_list.call_args
        assert kwargs["limit"] == 100

class TestSorting:
    def test_order_from_repo_preserved(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        newer = _log(id=2, timestamp=datetime(2024, 6, 2, tzinfo=timezone.utc))
        older = _log(id=1, timestamp=datetime(2024, 6, 1, tzinfo=timezone.utc))
        with patch.object(svc._repo, "list_with_filters", return_value=([newer, older], 2)):
            response = svc.list_audit_logs(db)
        assert response.items[0].timestamp > response.items[1].timestamp

    def test_recipient_filter_passed_to_repo(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db, recipient="maria")
        _, kwargs = mock_list.call_args
        assert kwargs["recipient"] == "maria"

    def test_file_name_filter_passed_to_repo(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "list_with_filters", return_value=([], 0)) as mock_list:
            svc.list_audit_logs(db, file_name="contract")
        _, kwargs = mock_list.call_args
        assert kwargs["file_name"] == "contract"

class TestGetAuditLog:
    def test_returns_detail_for_existing_log(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        log = _log(id=5)
        with (
            patch.object(svc._repo, "get_detail_by_id", return_value=log),
            patch.object(svc._report_repo, "get_by_audit_log_id", return_value=None),
        ):
            result = svc.get_audit_log(db, 5)
        assert result is not None
        assert result.id == 5

    def test_returns_none_for_nonexistent_log(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        with patch.object(svc._repo, "get_detail_by_id", return_value=None):
            result = svc.get_audit_log(db, 999)
        assert result is None

    def test_status_result_channel_mapped_from_names(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        log = _log(status_name="FAILED", result_name="BLOCKED", channel_name="messenger")
        with (
            patch.object(svc._repo, "get_detail_by_id", return_value=log),
            patch.object(svc._report_repo, "get_by_audit_log_id", return_value=None),
        ):
            result = svc.get_audit_log(db, 1)
        assert result.status == "FAILED"
        assert result.result == "BLOCKED"
        assert result.channel == "messenger"

    def test_exception_id_is_none_for_normal_analysis(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        log = _log(exception_id=None)
        with (
            patch.object(svc._repo, "get_detail_by_id", return_value=log),
            patch.object(svc._report_repo, "get_by_audit_log_id", return_value=None),
        ):
            result = svc.get_audit_log(db, 1)
        assert result.exception_id is None

    def test_report_included_when_available(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        log = _log()
        fragments = [{"text": "секретно", "category": "TEST", "source": "rule-based"}]
        rep = _report(decision_reason="Сработали правила", sensitive_fragments=fragments)
        with (
            patch.object(svc._repo, "get_detail_by_id", return_value=log),
            patch.object(svc._report_repo, "get_by_audit_log_id", return_value=rep),
        ):
            result = svc.get_audit_log(db, 1)
        assert result.report is not None
        assert result.report.decision_reason == "Сработали правила"
        assert result.report.sensitive_fragments == fragments

    def test_report_is_none_when_not_saved(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        log = _log()
        with (
            patch.object(svc._repo, "get_detail_by_id", return_value=log),
            patch.object(svc._report_repo, "get_by_audit_log_id", return_value=None),
        ):
            result = svc.get_audit_log(db, 1)
        assert result.report is None

    def test_all_base_fields_present(self, svc: AuditLogQueryService, db: MagicMock) -> None:
        ts = datetime(2024, 3, 15, tzinfo=timezone.utc)
        log = _log(id=9, file_name="contract.pdf", sender="ivan", recipient="maria",
                   reason="test reason", exception_id=None, timestamp=ts)
        with (
            patch.object(svc._repo, "get_detail_by_id", return_value=log),
            patch.object(svc._report_repo, "get_by_audit_log_id", return_value=None),
        ):
            result = svc.get_audit_log(db, 9)
        assert result.id == 9
        assert result.file_name == "contract.pdf"
        assert result.file_hash == "abc123"
        assert result.sender == "ivan"
        assert result.recipient == "maria"
        assert result.reason == "test reason"
        assert result.timestamp == ts
