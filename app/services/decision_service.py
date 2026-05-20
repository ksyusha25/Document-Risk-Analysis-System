from app.schemas.decision import (
    AnalysisResult,
    ConsolidatedSensitiveFragment,
    DecisionDiagnostics,
    DecisionReport,
    DecisionStatus,
)

_REASON_RULE = "Сработали правила/регулярные выражения"
_REASON_ML = "По результатам ML анализа"
_REASON_ML_FAILED = "ML-анализ завершился ошибкой"
_REASON_CLEAN = "Чувствительная информация не обнаружена"
_NOTE_ML_DEGRADATION = (
    "ML-анализ завершился ошибкой, решение принято с учетом политики безопасной деградации"
)

class DecisionService:

    def decide(self, analysis_result: AnalysisResult) -> DecisionReport:
        rule_based_detected = any(r.matched for r in analysis_result.rule_results)
        ml_detected = analysis_result.ml_result.sensitive_data_found
        ml_failed = analysis_result.ml_result.diagnostics.inference_status == "failed"

        status = (
            DecisionStatus.DENY
            if (rule_based_detected or ml_detected or ml_failed)
            else DecisionStatus.ALLOW
        )

        sources: list[str] = []
        if rule_based_detected:
            sources.append(_REASON_RULE)
        if ml_detected:
            sources.append(_REASON_ML)
        if ml_failed:
            sources.append(_REASON_ML_FAILED)
        reason = "; ".join(sources) if sources else _REASON_CLEAN

        notes: list[str] = [_NOTE_ML_DEGRADATION] if ml_failed else []

        rule_fragments: list[ConsolidatedSensitiveFragment] = [
            ConsolidatedSensitiveFragment(
                text=f.text,
                category=f.category,
                source="rule-based",
                start_position=f.start_position,
                end_position=f.end_position,
            )
            for result in analysis_result.rule_results
            for f in result.fragments
        ]

        ml_fragments: list[ConsolidatedSensitiveFragment] = [
            ConsolidatedSensitiveFragment(
                text=f.text,
                category=f.category,
                source="ml",
                start_position=f.start_position,
                end_position=f.end_position,
            )
            for f in analysis_result.ml_result.fragments
        ]

        consolidated = rule_fragments + ml_fragments

        diagnostics = DecisionDiagnostics(
            total_rule_matches=sum(len(r.fragments) for r in analysis_result.rule_results),
            ml_fragments_count=len(analysis_result.ml_result.fragments),
            total_fragments=len(consolidated),
            ml_analysis_success=(
                analysis_result.ml_result.diagnostics.inference_status == "success"
            ),
            notes=notes,
        )

        return DecisionReport(
            decision=status,
            reason=reason,
            rule_results=analysis_result.rule_results,
            ml_result=analysis_result.ml_result,
            sensitive_fragments=consolidated,
            diagnostics=diagnostics,
        )
