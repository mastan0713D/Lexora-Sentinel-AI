
import pytest

from app.agents.risk_policy import (
    APPROVED_RISK_POLICY,
    RISK_POLICY_VERSION,
    get_approved_risk_rule,
    get_policy_metadata,
)


def test_policy_version_is_defined():
    assert RISK_POLICY_VERSION == "1.0.0"


def test_policy_contains_11_approved_rules():
    assert len(APPROVED_RISK_POLICY) == 11


def test_liability_rule_returns_correct_score():
    rule = get_approved_risk_rule("LIAB-01")

    assert rule is not None
    assert rule["risk_points"] == 80
    assert rule["category"] == "liability"


def test_payment_rule_returns_correct_score():
    rule = get_approved_risk_rule("PAY-01")

    assert rule is not None
    assert rule["risk_points"] == 40


def test_unknown_rule_returns_none():
    assert get_approved_risk_rule("UNKNOWN-01") is None


@pytest.mark.parametrize("invalid_rule_id", [None, 123, True, ""])
def test_invalid_rule_id_returns_none(invalid_rule_id):
    assert get_approved_risk_rule(invalid_rule_id) is None


def test_every_approved_rule_requires_human_review():
    for rule_id in APPROVED_RISK_POLICY:
        rule = get_approved_risk_rule(rule_id)

        assert rule is not None
        assert rule["requires_human_review"] is True


def test_every_rule_has_valid_risk_points():
    for rule in APPROVED_RISK_POLICY.values():
        points = rule["risk_points"]

        assert isinstance(points, int)
        assert not isinstance(points, bool)
        assert 0 <= points <= 100


def test_policy_metadata():
    metadata = get_policy_metadata()

    assert metadata["policy_version"] == "1.0.0"
    assert metadata["total_rules"] == 11
    assert metadata["requires_human_review"] is True
    assert metadata["policy_type"] == "DEMONSTRATION"


def test_rule_contains_policy_version():
    rule = get_approved_risk_rule("TERM-01")

    assert rule["policy_version"] == RISK_POLICY_VERSION
