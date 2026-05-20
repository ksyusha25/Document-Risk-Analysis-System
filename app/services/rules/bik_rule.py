import re

from app.schemas.document_analysis import RuleAnalysisResult, SensitiveFragment
from app.services.rules.regex_rule import RegexAnalysisRule

class BikRule(RegexAnalysisRule):

    rule_id: str = "bik"
    rule_name: str = "BIK detection"
    category: str = "BIK"

    pattern: re.Pattern[str] = re.compile(
        r"(?:БИК|bik|bank\s+identification\s+code)\s*:?\s*(\d{9})(?!\d)",
        re.IGNORECASE,
    )

    def apply(self, text: str, lines: list[str]) -> RuleAnalysisResult:
        fragments = []
        for match in self.pattern.finditer(text):
            fragments.append(
                SensitiveFragment(
                    text=match.group(1),
                    category=self.category,
                    source=self.source,
                    start_position=match.start(1),
                    end_position=match.end(1),
                )
            )
        return RuleAnalysisResult(
            rule_name=self.rule_name,
            category=self.category,
            matched=bool(fragments),
            fragments=fragments,
        )
