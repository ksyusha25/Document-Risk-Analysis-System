import re

from app.services.rules.regex_rule import RegexAnalysisRule

class InnRule(RegexAnalysisRule):

    rule_id: str = "inn"
    rule_name: str = "INN detection"
    category: str = "INN"

    pattern: re.Pattern[str] = re.compile(r"(?<!\d)(?:\d{10}|\d{12})(?!\d)")
