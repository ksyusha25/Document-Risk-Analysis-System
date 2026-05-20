import re

from app.services.rules.regex_rule import RegexAnalysisRule

class AccountNumberRule(RegexAnalysisRule):

    rule_id: str = "account_number"
    rule_name: str = "Account Number detection"
    category: str = "ACCOUNT_NUMBER"
    pattern: re.Pattern[str] = re.compile(r"\b407\d{17}\b")
