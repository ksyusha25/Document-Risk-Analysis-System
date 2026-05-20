from abc import ABC, abstractmethod

from app.schemas.document_analysis import RuleAnalysisResult

class AnalysisRule(ABC):

    source: str = "rule-based"

    @property
    @abstractmethod
    def rule_id(self) -> str:
        pass

    @property
    @abstractmethod
    def rule_name(self) -> str:
        pass

    @property
    @abstractmethod
    def category(self) -> str:
        pass

    @abstractmethod
    def apply(self, text: str, lines: list[str]) -> RuleAnalysisResult:
        pass
