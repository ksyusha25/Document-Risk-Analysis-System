from app.services.rules.account_number_rule import AccountNumberRule
from app.services.rules.bank_card_rule import BankCardRule
from app.services.rules.base import AnalysisRule
from app.services.rules.bik_rule import BikRule
from app.services.rules.email_rule import EmailRule
from app.services.rules.inn_rule import InnRule
from app.services.rules.passport_rule import PassportRule
from app.services.rules.phone_rule import PhoneRule
from app.services.rules.snils_rule import SnilsRule

class RuleRegistry:

    def __init__(self) -> None:
        self._rules: dict[str, AnalysisRule] = {}
        self.register(EmailRule())
        self.register(InnRule())
        self.register(SnilsRule())
        self.register(PassportRule())
        self.register(PhoneRule())
        self.register(BankCardRule())
        self.register(BikRule())
        self.register(AccountNumberRule())

    def register(self, rule: AnalysisRule) -> None:
        self._rules[rule.rule_id] = rule

    def get_active_rules(self) -> list[AnalysisRule]:
        return list(self._rules.values())
