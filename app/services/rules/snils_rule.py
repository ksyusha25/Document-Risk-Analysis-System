import re

from app.services.rules.regex_rule import RegexAnalysisRule

class SnilsRule(RegexAnalysisRule):

    rule_id: str = "snils"
    rule_name: str = "SNILS detection"
    category: str = "SNILS"

    pattern: re.Pattern[str] = re.compile(
        r"(?<!\d)(?:\d{3}-\d{3}-\d{3}[ ]\d{2}|\d{11})(?!\d)"
    )
