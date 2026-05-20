import re

from app.services.rules.regex_rule import RegexAnalysisRule

class BankCardRule(RegexAnalysisRule):

    rule_id: str = "bank_card"
    rule_name: str = "Bank card detection"
    category: str = "BANK_CARD"
    pattern: re.Pattern[str] = re.compile(
        r"(?<!\d)\d{4}[ ]\d{4}[ ]\d{4}[ ]\d{4}(?!\d)"
        r"|(?<!\d)\d{4}-\d{4}-\d{4}-\d{4}(?!\d)"
        r"|(?<!\d)\d{16}(?!\d)"
    )
