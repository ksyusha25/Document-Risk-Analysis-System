from app.schemas.document_analysis import ProcessedDocument, RuleAnalysisResult
from app.services.rules.registry import RuleRegistry

class RuleBasedDetectionService:

    def __init__(self, registry: RuleRegistry | None = None) -> None:
        self._registry = registry if registry is not None else RuleRegistry()

    def analyze(
        self, processed_document: ProcessedDocument
    ) -> list[RuleAnalysisResult]:
        rules = self._registry.get_active_rules()
        if not rules:
            return []
        return [
            rule.apply(processed_document.normalized_text, processed_document.lines)
            for rule in rules
        ]
