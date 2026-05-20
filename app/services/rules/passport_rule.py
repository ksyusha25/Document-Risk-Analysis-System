import re

from app.services.rules.regex_rule import RegexAnalysisRule

class PassportRule(RegexAnalysisRule):

    rule_id: str = "passport"
    rule_name: str = "Russian passport detection"
    category: str = "PASSPORT"

    pattern: re.Pattern[str] = re.compile(
        r"(?<!\d)(?:\d{2}[ ]\d{2}[ ]\d{6}|\d{4}[ ]\d{6})(?!\d)"
    )
