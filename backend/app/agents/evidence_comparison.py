
"""
Clause-to-rule evidence comparison.

This module creates review candidates, not legal decisions.
"""

import re
from typing import Any


RULE_PATTERNS = {
    "PAY-01": {"category": "payment", "description": "Standard invoice payment period"},
    "PAY-02": {"category": "payment", "description": "Invoice dispute notification period"},
    "PAY-03": {"category": "payment", "description": "Missing commercial details"},
    "TERM-01": {"category": "termination", "description": "Material breach cure period"},
    "TERM-02": {"category": "termination", "description": "Convenience termination notice"},
    "REN-01": {"category": "renewal", "description": "Automatic renewal"},
    "REN-02": {"category": "renewal", "description": "Incomplete renewal language"},
    "CONF-01": {"category": "confidentiality", "description": "Confidentiality protection"},
    "LIAB-01": {"category": "liability", "description": "Liability cap"},
    "DISP-01": {"category": "governing_law", "description": "Governing law and dispute process"},
    "SLA-01": {"category": "service_level_agreement", "description": "Service levels"},
}


def extract_day_periods(text: str) -> list[dict[str, Any]]:
    """
    Extract day values and their units.

    Examples:
    30 days -> unspecified unit
    30 calendar days -> calendar
    10 business days -> business
    thirty (30) calendar days -> calendar
    """

    if not text:
        return []

    pattern = re.compile(
        r"\b(?:[A-Za-z]+\s*)?"
        r"\(\s*(\d+)\s*\)\s*"
        r"(?:(business|calendar)\s+)?days?\b"
        r"|\b(\d+)\s+"
        r"(?:(business|calendar)\s+)?days?\b",
        re.IGNORECASE,
    )

    periods = []

    for match in pattern.finditer(text):
        groups = match.groups()

        if groups[0]:
            value = int(groups[0])
            unit = groups[1]
        else:
            value = int(groups[2])
            unit = groups[3]

        periods.append({
            "value": value,
            "unit": unit.lower() if unit else "unspecified",
        })

    return periods



def compare_day_period(
    contract_text: str,
    playbook_text: str,
) -> dict[str, Any]:
    """
    Compare day periods without treating business days
    and calendar days as equivalent.
    """

    contract_periods = extract_day_periods(contract_text)
    playbook_periods = extract_day_periods(playbook_text)

    if not contract_periods or not playbook_periods:
        return {
            "comparison_status": "NOT_EVIDENCED",
            "contract_period_days": None,
            "playbook_period_days": None,
            "contract_period_unit": None,
            "playbook_period_unit": None,
            "difference_days": None,
            "explanation": "A period could not be extracted from both sources.",
            "requires_human_review": True,
        }

    contract = contract_periods[0]
    playbook = playbook_periods[0]

    contract_unit = contract["unit"]
    playbook_unit = playbook["unit"]

    base_result = {
        "contract_period_days": contract["value"],
        "playbook_period_days": playbook["value"],
        "contract_period_unit": contract_unit,
        "playbook_period_unit": playbook_unit,
        "difference_days": None,
        "requires_human_review": True,
    }

    # Do not compare different or unspecified units.
    if contract_unit != playbook_unit:
        return {
            **base_result,
            "comparison_status": "INCOMPARABLE_PERIOD_UNITS",
            "explanation": (
                "The contract and playbook use different or unspecified "
                "day units. A direct numerical comparison is unsafe."
            ),
        }

    difference = contract["value"] - playbook["value"]

    if difference == 0:
        status = "SAME_PERIOD"
    elif difference > 0:
        status = "CONTRACT_PERIOD_LONGER"
    else:
        status = "CONTRACT_PERIOD_SHORTER"

    return {
        **base_result,
        "comparison_status": status,
        "difference_days": difference,
        "explanation": (
            f"Contract period: {contract['value']} {contract_unit} days. "
            f"Playbook period: {playbook['value']} {playbook_unit} days. "
            f"Difference: {abs(difference)} days."
        ),
    }


def compare_payment_period(
    contract_text: str,
    playbook_text: str,
) -> dict[str, Any]:
    """
    Backward-compatible payment comparison function.
    """
    return compare_day_period(
        contract_text,
        playbook_text,
    )


def compare_clause_with_rule(
    category: str,
    contract_text: str,
    rule_id: str,
    playbook_text: str,
) -> dict[str, Any]:

    rule = RULE_PATTERNS.get(rule_id)

    if not rule:
        return {
            "comparison_status": "UNKNOWN_RULE",
            "rule_id": rule_id,
            "requires_human_review": True,
        }

    if rule["category"] != category:
        return {
            "comparison_status": "CATEGORY_MISMATCH",
            "rule_id": rule_id,
            "requires_human_review": True,
        }

    # Payment period and termination cure-period comparison.
    if rule_id in {"PAY-01", "TERM-01"}:

        contract_periods = extract_day_periods(contract_text)
        playbook_periods = extract_day_periods(playbook_text)

        # Neither source contains a measurable period.
        # Keep the comparison for manual reviewer assessment.
        if not contract_periods and not playbook_periods:
            return {
                "comparison_status": "REQUIRES_MANUAL_COMPARISON",
                "rule_id": rule_id,
                "rule_description": rule["description"],
                "explanation": (
                    "No measurable day period was identified in either "
                    "the contract or approved playbook. Manual comparison "
                    "is required."
                ),
                "requires_human_review": True,
            }

        comparison = compare_day_period(
            contract_text,
            playbook_text,
        )

        return {
            **comparison,
            "rule_id": rule_id,
            "rule_description": rule["description"],
        }

    return {
        "comparison_status": "REQUIRES_MANUAL_COMPARISON",
        "rule_id": rule_id,
        "rule_description": rule["description"],
        "explanation": (
            "The approved rule was identified, but an automated "
            "comparison for this rule is not implemented yet."
        ),
        "requires_human_review": True,
    }
