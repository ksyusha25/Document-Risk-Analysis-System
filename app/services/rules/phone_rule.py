import re

from app.services.rules.regex_rule import RegexAnalysisRule

class PhoneRule(RegexAnalysisRule):

    rule_id: str = "phone"
    rule_name: str = "Phone number detection"
    category: str = "PHONE"
    pattern: re.Pattern[str] = re.compile(
        r"\+7[ ]\(\d{3}\)[ ]\d{3}-\d{2}-\d{2}(?!\d)"
        r"|\+7[ ]\d{3}[ ]\d{3}-\d{2}-\d{2}(?!\d)"
        r"|(?<!\d)8[ ]\d{3}[ ]\d{3}-\d{2}-\d{2}(?!\d)"
        r"|\+7\d{10}(?!\d)"
        r"|(?<!\d)8\d{10}(?!\d)"
    )
