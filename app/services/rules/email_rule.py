import re

from app.schemas.document_analysis import RuleAnalysisResult, SensitiveFragment
from app.services.rules.regex_rule import RegexAnalysisRule

class EmailRule(RegexAnalysisRule):

    rule_id: str = "email"
    rule_name: str = "Email address detection"
    category: str = "EMAIL"
    pattern: re.Pattern[str] = re.compile(
        r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
    )

    def apply(self, text: str, lines: list[str]) -> RuleAnalysisResult:

        fragments = []
        for match in self.pattern.finditer(text):
            end = match.end()
            if end < len(text) and text[end] == "@":
                continue
            fragments.append(
                SensitiveFragment(
                    text=match.group(),
                    category=self.category,
                    source=self.source,
                    start_position=match.start(),
                    end_position=end,
                )
            )
        return RuleAnalysisResult(
            rule_name=self.rule_name,
            category=self.category,
            matched=bool(fragments),
            fragments=fragments,
        )
