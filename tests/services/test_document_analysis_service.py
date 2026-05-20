from unittest.mock import MagicMock, patch

import pytest

from app.schemas.decision import DecisionStatus
from app.schemas.document_analysis import ProcessedDocument, RuleAnalysisResult
from app.schemas.document_analysis import SensitiveFragment as RuleFragment
from app.schemas.ml_analysis import MLAnalysisDiagnostics, MLAnalysisResult
from app.schemas.ml_analysis import SensitiveFragment as MLFragment
from app.services.document_analysis_service import DocumentAnalysisService

_CONTENT = b"test content"
_FILE_NAME = "test.docx"
_SENDER = "alice"
_RECIPIENT = "bob"
_CHANNEL_ID = 1

def _processed() -> ProcessedDocument:
    return ProcessedDocument(
        normalized_text="тестовый текст",
        compact_text="тестовый текст",
        lines=["тестовый текст"],
    )

def _rule_result(matched: bool, fragments: list[RuleFragment] | None = None) -> RuleAnalysisResult:
    return RuleAnalysisResult(
        rule_name="test_rule",
        category="TEST",
        matched=matched,
        fragments=fragments or [],
    )

def _rule_fragment(text: str = "секретно") -> RuleFragment:
    return RuleFragment(fragment=text, category="TEST", source="rule-based")

def _ml_result(found: bool) -> MLAnalysisResult:
    fragments = (
        [MLFragment(text="внутренний проект", start_position=0, end_position=17, category="INTERNAL_INFO")]
        if found
        else []
    )
    return MLAnalysisResult(
        sensitive_data_found=found,
        fragments=fragments,
        diagnostics=MLAnalysisDiagnostics(model="test-model", inference_status="success"),
    )

def _audit_log_mock(id: int = 1) -> MagicMock:
    log = MagicMock()
    log.id = id
    return log

def _call(svc: DocumentAnalysisService, db: MagicMock):
    return svc.analyze(db, _CONTENT, _FILE_NAME, _SENDER, _RECIPIENT, _CHANNEL_ID)

@pytest.fixture
def svc() -> DocumentAnalysisService:
    return DocumentAnalysisService()

@pytest.fixture
def db() -> MagicMock:
    return MagicMock()

class TestOrchestratorCallsDecisionService:
    def test_decide_is_called(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", return_value=_ml_result(False)),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
            patch.object(svc._decision_service, "decide", wraps=svc._decision_service.decide) as mock_decide,
        ):
            _call(svc, db)
            mock_decide.assert_called_once()

    def test_both_results_passed_to_decide(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        rule_results = [_rule_result(True, [_rule_fragment()])]
        ml = _ml_result(True)
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=rule_results),
            patch.object(svc._ml_service, "analyze", return_value=ml),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
            patch.object(svc._decision_service, "decide", wraps=svc._decision_service.decide) as mock_decide,
        ):
            _call(svc, db)
            called_arg = mock_decide.call_args[0][0]
            assert called_arg.rule_results == rule_results
            assert called_arg.ml_result == ml

class TestOrchestratorDecisions:
    def test_deny_when_rule_matched(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(True, [_rule_fragment()])]),
            patch.object(svc._ml_service, "analyze", return_value=_ml_result(False)),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            report = _call(svc, db)
        assert report.decision == DecisionStatus.DENY

    def test_deny_when_ml_detected(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", return_value=_ml_result(True)),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            report = _call(svc, db)
        assert report.decision == DecisionStatus.DENY

    def test_allow_when_nothing_detected(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", return_value=_ml_result(False)),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            report = _call(svc, db)
        assert report.decision == DecisionStatus.ALLOW

class TestOrchestratorMLFailure:
    def test_ml_error_falls_back_to_failed_diagnostics(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", side_effect=ConnectionError("недоступен")),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            report = _call(svc, db)
            assert report.ml_result.diagnostics.inference_status == "failed"
            assert report.ml_result.sensitive_data_found is False

    def test_ml_error_produces_deny_by_degradation_policy(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", side_effect=ConnectionError("таймаут")),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            report = _call(svc, db)
            assert report.decision == DecisionStatus.DENY

    def test_ml_error_with_rule_match_still_denies(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(True, [_rule_fragment()])]),
            patch.object(svc._ml_service, "analyze", side_effect=ConnectionError("таймаут")),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            report = _call(svc, db)
            assert report.decision == DecisionStatus.DENY

class TestOrchestratorAudit:
    def test_audit_log_created_at_start(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", return_value=_ml_result(False)),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()) as mock_create,
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            _call(svc, db)
        mock_create.assert_called_once()
        args = mock_create.call_args[0]
        assert args[0] is db
        assert args[1] == _FILE_NAME
        assert args[3] == _SENDER
        assert args[4] == _RECIPIENT
        assert args[5] == _CHANNEL_ID

    def test_status_sequence_on_success(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", return_value=_ml_result(False)),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status") as mock_update,
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            _call(svc, db)
        statuses = [c.args[2] for c in mock_update.call_args_list]
        assert statuses == ["PARSED", "PROCESSED", "ANALYSED"]

    def test_status_failed_on_parse_error(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", side_effect=ValueError("формат не поддерживается")),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status") as mock_update,
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            with pytest.raises(ValueError):
                _call(svc, db)
        statuses = [c.args[2] for c in mock_update.call_args_list]
        assert statuses == ["FAILED"]

    def test_status_failed_on_process_error(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", side_effect=ValueError("пустой документ")),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock()),
            patch.object(svc._audit_service, "update_status") as mock_update,
            patch.object(svc._audit_service, "save_decision_report"),
        ):
            with pytest.raises(ValueError):
                _call(svc, db)
        statuses = [c.args[2] for c in mock_update.call_args_list]
        assert "PARSED" in statuses
        assert statuses[-1] == "FAILED"

    def test_report_saved_after_decision(self, svc: DocumentAnalysisService, db: MagicMock) -> None:
        with (
            patch.object(svc._parser, "parse", return_value="raw"),
            patch.object(svc._processor, "process", return_value=_processed()),
            patch.object(svc._rule_service, "analyze", return_value=[_rule_result(False)]),
            patch.object(svc._ml_service, "analyze", return_value=_ml_result(False)),
            patch.object(svc._audit_service, "create_audit_log", return_value=_audit_log_mock(id=7)),
            patch.object(svc._audit_service, "update_status"),
            patch.object(svc._audit_service, "save_decision_report") as mock_save,
        ):
            _call(svc, db)
        mock_save.assert_called_once()
        call_args = mock_save.call_args[0]
        assert call_args[0] is db
        assert call_args[1] == 7
