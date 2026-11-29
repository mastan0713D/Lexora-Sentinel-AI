
import pytest

from app.agents.severity_engine import (
    SEVERITY_POLICY_VERSION,
    classify_deviation_severity,
)


def test_same_period_is_informational():
    result = classify_deviation_severity({
        "comparison_status": "SAME_PERIOD"
    })

    assert result["severity_status"] == "CLASSIFIED"
    assert result["severity_level"] == "INFORMATIONAL"


@pytest.mark.parametrize(
    "comparison_status",
    [
        "CONTRACT_PERIOD_LONGER",
        "CONTRACT_PERIOD_SHORTER",
        "INCOMPARABLE_PERIOD_UNITS",
        "NOT_EVIDENCED",
        "REQUIRES_MANUAL_COMPARISON",
        "UNKNOWN_RULE",
        "CATEGORY_MISMATCH",
        "RENEWAL_NOTICE_SHORTER",
        "RENEWAL_TERM_MISMATCH",
        "RENEWAL_CONDITIONS_MATCH",
        "RENEWAL_DETAILS_INCOMPLETE",
    ],
)
def test_unsupported_comparisons_remain_unclassified(
    comparison_status,
):
    result = classify_deviation_severity({
        "comparison_status": comparison_status
    })

    assert result["severity_status"] == "UNCLASSIFIED"
    assert result["severity_level"] == "UNCLASSIFIED"


def test_missing_comparison_status_is_unclassified():
    result = classify_deviation_severity({})

    assert result["severity_status"] == "UNCLASSIFIED"


def test_invalid_comparison_input_is_unclassified():
    result = classify_deviation_severity(None)

    assert result["severity_status"] == "UNCLASSIFIED"
    assert result["requires_human_review"] is True


def test_severity_policy_version():
    result = classify_deviation_severity({
        "comparison_status": "SAME_PERIOD"
    })

    assert result["policy_version"] == SEVERITY_POLICY_VERSION


def test_every_classification_requires_human_review():
    result = classify_deviation_severity({
        "comparison_status": "SAME_PERIOD"
    })

    assert result["requires_human_review"] is True
    assert result["uncertainty"] is True
