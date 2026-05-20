import re
from abc import abstractmethod

from app.schemas.document_analysis import RuleAnalysisResult, SensitiveFragment
from app.services.rules.base import AnalysisRule

class RegexAnalysisRule(AnalysisRule):

    @property
    @abstractmethod
    def pattern(self) -> re.Pattern[str]:
        pass

    def apply(self, text: str, lines: list[str]) -> RuleAnalysisResult:
        fragments = [
            SensitiveFragment(
                text=match.group(),
                category=self.category,
                source=self.source,
                start_position=match.start(),
                end_position=match.end(),
            )
            for match in self.pattern.finditer(text)
        ]
        return RuleAnalysisResult(
            rule_name=self.rule_name,
            category=self.category,
            matched=bool(fragments),
            fragments=fragments,
        )
