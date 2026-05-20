import pytest

from app.schemas.decision import AnalysisResult, DecisionStatus
from app.schemas.document_analysis import RuleAnalysisResult
from app.schemas.document_analysis import SensitiveFragment as RuleFragment
from app.schemas.ml_analysis import MLAnalysisDiagnostics, MLAnalysisResult
from app.schemas.ml_analysis import SensitiveFragment as MLFragment
from app.services.decision_service import DecisionService

def _ml_diagnostics(status: str = "success") -> MLAnalysisDiagnostics:
    return MLAnalysisDiagnostics(model="test-model", inference_status=status)

def _ml_result(
    found: bool,
    fragments: list[MLFragment] | None = None,
    status: str = "success",
) -> MLAnalysisResult:
    return MLAnalysisResult(
        sensitive_data_found=found,
        fragments=fragments or [],
        diagnostics=_ml_diagnostics(status),
    )

def _rule_result(
    matched: bool,
    fragments: list[RuleFragment] | None = None,
    category: str = "TEST",
) -> RuleAnalysisResult:
    return RuleAnalysisResult(
        rule_name="test_rule",
        category=category,
        matched=matched,
        fragments=fragments or [],
    )

def _rule_fragment(text: str = "sensitive", category: str = "TEST") -> RuleFragment:
    return RuleFragment(fragment=text, category=category, source="rule-based")

def _ml_fragment(text: str = "ml sensitive", category: str = "INTERNAL_INFO") -> MLFragment:
    return MLFragment(text=text, start_position=0, end_position=len(text), category=category)

@pytest.fixture
def svc() -> DecisionService:
    return DecisionService()

class TestDecisionStatus:
    def test_allow_when_nothing_found(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=False),
        )
        report = svc.decide(result)
        assert report.decision == DecisionStatus.ALLOW

    def test_deny_when_only_rule_based_found(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment()])],
            ml_result=_ml_result(found=False),
        )
        report = svc.decide(result)
        assert report.decision == DecisionStatus.DENY

    def test_deny_when_only_ml_found(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment()]),
        )
        report = svc.decide(result)
        assert report.decision == DecisionStatus.DENY

    def test_deny_when_both_found(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment()])],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment()]),
        )
        report = svc.decide(result)
        assert report.decision == DecisionStatus.DENY

    def test_deny_on_rule_matched_even_without_ml_fragments(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment()])],
            ml_result=_ml_result(found=False),
        )
        report = svc.decide(result)
        assert report.decision == DecisionStatus.DENY

    def test_allow_with_empty_rule_results(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[],
            ml_result=_ml_result(found=False),
        )
        report = svc.decide(result)
        assert report.decision == DecisionStatus.ALLOW

class TestDecisionReason:
    def test_reason_clean_when_nothing_found(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=False),
        )
        assert svc.decide(result).reason == "Чувствительная информация не обнаружена"

    def test_reason_rule_based_only(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment()])],
            ml_result=_ml_result(found=False),
        )
        assert svc.decide(result).reason == "Сработали правила/регулярные выражения"

    def test_reason_ml_only(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment()]),
        )
        assert svc.decide(result).reason == "По результатам ML анализа"

    def test_reason_both_sources(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment()])],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment()]),
        )
        expected = "Сработали правила/регулярные выражения; По результатам ML анализа"
        assert svc.decide(result).reason == expected

class TestFragmentConsolidation:
    def test_rule_fragment_mapped_correctly(self, svc: DecisionService) -> None:
        frag = _rule_fragment(text="ИНН 123456789012", category="INN")
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[frag])],
            ml_result=_ml_result(found=False),
        )
        report = svc.decide(result)
        assert len(report.sensitive_fragments) == 1
        cf = report.sensitive_fragments[0]
        assert cf.text == "ИНН 123456789012"
        assert cf.category == "INN"
        assert cf.source == "rule-based"

    def test_ml_fragment_mapped_correctly(self, svc: DecisionService) -> None:
        frag = _ml_fragment(text="внутренняя политика", category="INTERNAL_INFO")
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=True, fragments=[frag]),
        )
        report = svc.decide(result)
        assert len(report.sensitive_fragments) == 1
        cf = report.sensitive_fragments[0]
        assert cf.text == "внутренняя политика"
        assert cf.category == "INTERNAL_INFO"
        assert cf.source == "ml"

    def test_fragments_from_both_sources_combined(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[
                _rule_result(matched=True, fragments=[_rule_fragment("r1"), _rule_fragment("r2")])
            ],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment("m1")]),
        )
        report = svc.decide(result)
        assert len(report.sensitive_fragments) == 3
        sources = [f.source for f in report.sensitive_fragments]
        assert sources.count("rule-based") == 2
        assert sources.count("ml") == 1

    def test_rule_fragments_come_before_ml_fragments(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment("rule")])],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment("ml")]),
        )
        report = svc.decide(result)
        assert report.sensitive_fragments[0].source == "rule-based"
        assert report.sensitive_fragments[1].source == "ml"

    def test_no_fragments_when_nothing_found(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=False),
        )
        assert svc.decide(result).sensitive_fragments == []

class TestDecisionDiagnostics:
    def test_counts_are_correct(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[
                _rule_result(matched=True, fragments=[_rule_fragment(), _rule_fragment()])
            ],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment()]),
        )
        diag = svc.decide(result).diagnostics
        assert diag.total_rule_matches == 2
        assert diag.ml_fragments_count == 1
        assert diag.total_fragments == 3

    def test_ml_analysis_success_true(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[],
            ml_result=_ml_result(found=False, status="success"),
        )
        assert svc.decide(result).diagnostics.ml_analysis_success is True

    def test_ml_analysis_success_false_on_failed(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[],
            ml_result=_ml_result(found=False, status="failed"),
        )
        assert svc.decide(result).diagnostics.ml_analysis_success is False

    def test_notes_empty_by_default(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[],
            ml_result=_ml_result(found=False),
        )
        assert svc.decide(result).diagnostics.notes == []

    def test_zero_counts_when_nothing_found(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=False),
        )
        diag = svc.decide(result).diagnostics
        assert diag.total_rule_matches == 0
        assert diag.ml_fragments_count == 0
        assert diag.total_fragments == 0

class TestDecisionMLFailure:
    def test_deny_when_ml_failed_and_rule_not_matched(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=False, status="failed"),
        )
        assert svc.decide(result).decision == DecisionStatus.DENY

    def test_deny_when_ml_failed_and_rule_matched(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment()])],
            ml_result=_ml_result(found=False, status="failed"),
        )
        assert svc.decide(result).decision == DecisionStatus.DENY

    def test_allow_when_ml_success_false_and_rule_not_matched(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=False, status="success"),
        )
        assert svc.decide(result).decision == DecisionStatus.ALLOW

    def test_deny_when_ml_success_true_and_rule_not_matched(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=True, fragments=[_ml_fragment()]),
        )
        assert svc.decide(result).decision == DecisionStatus.DENY

    def test_reason_ml_failed_only(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=False)],
            ml_result=_ml_result(found=False, status="failed"),
        )
        assert svc.decide(result).reason == "ML-анализ завершился ошибкой"

    def test_reason_rule_and_ml_failed(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[_rule_result(matched=True, fragments=[_rule_fragment()])],
            ml_result=_ml_result(found=False, status="failed"),
        )
        expected = "Сработали правила/регулярные выражения; ML-анализ завершился ошибкой"
        assert svc.decide(result).reason == expected

    def test_degradation_note_added_when_ml_failed(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[],
            ml_result=_ml_result(found=False, status="failed"),
        )
        notes = svc.decide(result).diagnostics.notes
        assert len(notes) == 1
        assert "деградац" in notes[0].lower()

    def test_no_note_when_ml_success(self, svc: DecisionService) -> None:
        result = AnalysisResult(
            rule_results=[],
            ml_result=_ml_result(found=False, status="success"),
        )
        assert svc.decide(result).diagnostics.notes == []
