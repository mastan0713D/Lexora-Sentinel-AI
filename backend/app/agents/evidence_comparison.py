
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


RENEWAL_NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
}


def _extract_renewal_type(text: str) -> str | None:
    """Identify explicit automatic or mutual/manual renewal."""

    automatic = re.search(
        r"\b(?:automatically\s+renew\w*|auto[- ]renew\w*|"
        r"automatic\s+renewal)\b",
        text,
        re.IGNORECASE,
    )

    manual = re.search(
        r"\b(?:renewal\s+requires|may\s+be\s+renewed|"
        r"renewed\s+by\s+mutual|mutual\s+written\s+agreement|"
        r"written\s+amendment\s+signed\s+by\s+both\s+parties)\b",
        text,
        re.IGNORECASE,
    )

    if automatic and not manual:
        return "AUTOMATIC"

    if manual and not automatic:
        return "MANUAL"

    return None


def _renewal_sentences(text: str) -> list[str]:
    """Return sentences containing renewal-related wording."""

    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text)
        if re.search(r"\brenew\w*\b", sentence, re.IGNORECASE)
    ]


def _extract_renewal_duration(text: str) -> dict[str, Any] | None:
    """Extract an explicitly stated renewal duration in months."""

    pattern = re.compile(
        r"\b(?P<number>\d+|one|two|three|four|five|six|"
        r"seven|eight|nine|ten|eleven|twelve)"
        r"\s*[- ]?\s*(?P<unit>years?|months?)\b",
        re.IGNORECASE,
    )

    for sentence in _renewal_sentences(text):
        match = pattern.search(sentence)

        if not match:
            continue

        raw_number = match.group("number").lower()

        number = (
            int(raw_number)
            if raw_number.isdigit()
            else RENEWAL_NUMBER_WORDS.get(raw_number)
        )

        if number is None:
            return None

        unit = match.group("unit").lower()

        months = number * 12 if unit.startswith("year") else number

        return {
            "value": months,
            "unit": "months",
        }

    return None


def _extract_renewal_notice(text: str) -> dict[str, Any] | None:
    """Extract a notice period associated with renewal."""

    for sentence in _renewal_sentences(text):

        if not re.search(
            r"\b(?:notice|notify|non[- ]renewal)\b",
            sentence,
            re.IGNORECASE,
        ):
            continue

        periods = extract_day_periods(sentence)

        if not periods:
            continue

        return periods[0]

    return None


def _has_renewal_notice_timing(text: str) -> bool:
    """Check whether notice is tied to the current term's end."""

    return bool(
        re.search(
            r"\b(?:before|prior\s+to)\b"
            r".{0,60}\b(?:current\s+term\s+ends?|"
            r"end\s+of\s+(?:the\s+)?(?:current\s+)?term|"
            r"expiration|expiry|expiry\s+date)\b",
            text,
            re.IGNORECASE,
        )
    )


def _compare_renewal_rule(
    contract_text: str,
    rule_id: str,
) -> dict[str, Any]:

    renewal_type = _extract_renewal_type(contract_text)
    duration = _extract_renewal_duration(contract_text)
    notice = _extract_renewal_notice(contract_text)
    timing_present = _has_renewal_notice_timing(contract_text)

    base = {
        "rule_id": rule_id,
        "renewal_type": renewal_type,
        "renewal_duration_months": (
            duration["value"] if duration else None
        ),
        "notice_period_days": (
            notice["value"] if notice else None
        ),
        "notice_period_unit": (
            notice["unit"] if notice else None
        ),
        "notice_timing_present": timing_present,
        "requires_human_review": True,
    }

    if rule_id == "REN-01" and renewal_type != "AUTOMATIC":
        return {
            **base,
            "comparison_status": "REQUIRES_MANUAL_COMPARISON",
            "explanation": (
                "The contract does not establish an unambiguous "
                "automatic renewal condition."
            ),
        }

    if renewal_type is None:
        return {
            **base,
            "comparison_status": "RENEWAL_DETAILS_INCOMPLETE",
            "explanation": (
                "Automatic versus mutual renewal is unclear or absent."
            ),
        }

    if (
        duration is None
        or notice is None
        or not timing_present
    ):
        return {
            **base,
            "comparison_status": "RENEWAL_DETAILS_INCOMPLETE",
            "explanation": (
                "Renewal duration, notice period or notice timing "
                "is missing or unclear."
            ),
        }

    if notice["unit"] != "calendar":
        return {
            **base,
            "comparison_status": "RENEWAL_DETAILS_INCOMPLETE",
            "explanation": (
                "The renewal notice period is not explicitly stated "
                "in calendar days."
            ),
        }

    if rule_id == "REN-01":

        if duration["value"] != 12:
            return {
                **base,
                "comparison_status": "RENEWAL_TERM_MISMATCH",
                "explanation": (
                    "The contract renewal duration differs from "
                    "the approved one-year renewal term."
                ),
            }

        if notice["value"] < 60:
            return {
                **base,
                "comparison_status": "RENEWAL_NOTICE_SHORTER",
                "explanation": (
                    "The contract provides less than 60 calendar "
                    "days for written non-renewal notice."
                ),
            }

        return {
            **base,
            "comparison_status": "RENEWAL_CONDITIONS_MATCH",
            "explanation": (
                "The extracted automatic renewal duration and "
                "notice conditions meet the stated REN-01 requirements. "
                "Human verification is still required."
            ),
        }

    return {
        **base,
        "comparison_status": "RENEWAL_DETAILS_COMPLETE",
        "explanation": (
            "The renewal type, duration and notice information "
            "were identified. Human verification remains required."
        ),
    }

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
        # Phase 9.4: Approved renewal evidence comparison.
    if rule_id in {"REN-01", "REN-02"}:
        return _compare_renewal_rule(
            contract_text=contract_text,
            rule_id=rule_id,
        )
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
