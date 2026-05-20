import pytest

from app.services.rules.account_number_rule import AccountNumberRule

@pytest.fixture
def rule() -> AccountNumberRule:
    return AccountNumberRule()

class TestAccountNumberRuleMetadata:
    def test_rule_id(self, rule: AccountNumberRule) -> None:
        assert rule.rule_id == "account_number"

    def test_category(self, rule: AccountNumberRule) -> None:
        assert rule.category == "ACCOUNT_NUMBER"

    def test_source(self, rule: AccountNumberRule) -> None:
        assert rule.source == "rule-based"

class TestAccountNumberRuleMatches:
    def test_detects_valid_account_number(self, rule: AccountNumberRule) -> None:
        result = rule.apply("Счёт: 40702810900000000001", [])
        assert result.matched
        assert len(result.fragments) == 1
        assert result.fragments[0].fragment == "40702810900000000001"

    def test_fragment_positions_are_correct(self, rule: AccountNumberRule) -> None:
        text = "Счёт: 40702810900000000001 конец"
        result = rule.apply(text, [])
        f = result.fragments[0]
        assert text[f.start_position:f.end_position] == "40702810900000000001"

    def test_fragment_category(self, rule: AccountNumberRule) -> None:
        result = rule.apply("40702810900000000001", [])
        assert result.fragments[0].category == "ACCOUNT_NUMBER"

    def test_fragment_source(self, rule: AccountNumberRule) -> None:
        result = rule.apply("40702810900000000001", [])
        assert result.fragments[0].source == "rule-based"

    def test_detects_multiple_accounts(self, rule: AccountNumberRule) -> None:
        text = "40702810900000000001 и 40702810900000000002"
        result = rule.apply(text, [])
        assert result.matched
        assert len(result.fragments) == 2
        numbers = {f.fragment for f in result.fragments}
        assert numbers == {"40702810900000000001", "40702810900000000002"}

    def test_account_at_start_of_text(self, rule: AccountNumberRule) -> None:
        result = rule.apply("40702810900000000001 — основной счёт", [])
        assert result.matched

    def test_account_at_end_of_text(self, rule: AccountNumberRule) -> None:
        result = rule.apply("Основной счёт: 40702810900000000001", [])
        assert result.matched

class TestAccountNumberRuleNoMatch:
    def test_no_match_on_empty_text(self, rule: AccountNumberRule) -> None:
        result = rule.apply("", [])
        assert not result.matched
        assert result.fragments == []

    def test_no_match_wrong_prefix(self, rule: AccountNumberRule) -> None:
        result = rule.apply("30102810900000000001", [])
        assert not result.matched

    def test_no_match_too_short(self, rule: AccountNumberRule) -> None:

        result = rule.apply("4070281090000000001", [])
        assert not result.matched

    def test_no_match_too_long(self, rule: AccountNumberRule) -> None:

        result = rule.apply("407028109000000000012", [])
        assert not result.matched

    def test_no_match_embedded_in_longer_number(self, rule: AccountNumberRule) -> None:
        result = rule.apply("X40702810900000000001Y", [])
        assert not result.matched

    def test_no_match_plain_text(self, rule: AccountNumberRule) -> None:
        result = rule.apply("Номер заказа: 12345", [])
        assert not result.matched
