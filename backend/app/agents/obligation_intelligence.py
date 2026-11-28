
"""
Obligation Intelligence Engine.

Classifies contract obligations using original contract wording.

This engine supports human review and does not make
automatic legal conclusions.
"""

import re
from datetime import date, datetime
from typing import Any


# Conditional language takes priority over mandatory language.
CONDITIONAL_PATTERNS = [
    r"\bif\b",
    r"\bunless\b",
    r"\bprovided\s+that\b",
    r"\bsubject\s+to\b",
    r"\bin\s+the\s+event\s+that\b",
    r"\bon\s+condition\s+that\b",
    r"\bwhere\b",
]

MANDATORY_PATTERNS = [
    r"\bmust\b",
    r"\bshall\b",
    r"\bis\s+required\s+to\b",
    r"\bare\s+required\s+to\b",
    r"\bhas\s+to\b",
    r"\bhave\s+to\b",
    r"\bis\s+obligated\s+to\b",
    r"\bare\s+obligated\s+to\b",
]


def classify_obligation(contract_text: str) -> dict[str, Any]:
    """
    Classify an obligation using contract text.

    Returns:
        classification:
            MANDATORY, CONDITIONAL or UNCLASSIFIED

        uncertainty:
            Always True because human verification is required.

        source:
            CONTRACT_TEXT
    """

    if not isinstance(contract_text, str) or not contract_text.strip():
        return {
            "classification": "UNCLASSIFIED",
            "uncertainty": True,
            "source": "CONTRACT_TEXT",
            "reason": "Contract text is missing or invalid.",
        }

    text = re.sub(r"\s+", " ", contract_text).strip().lower()

    # Check conditional language first.
    for pattern in CONDITIONAL_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return {
                "classification": "CONDITIONAL",
                "uncertainty": True,
                "source": "CONTRACT_TEXT",
                "reason": (
                    "Conditional language was identified "
                    "in the original contract text."
                ),
            }

    # Check mandatory language.
    for pattern in MANDATORY_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return {
                "classification": "MANDATORY",
                "uncertainty": True,
                "source": "CONTRACT_TEXT",
                "reason": (
                    "Mandatory language was identified "
                    "in the original contract text."
                ),
            }

    return {
        "classification": "UNCLASSIFIED",
        "uncertainty": True,
        "source": "CONTRACT_TEXT",
        "reason": (
            "No supported mandatory or conditional "
            "language pattern was identified."
        ),
    }

def classify_deadline_signals(contract_text: str) -> list[dict[str, Any]]:
    """
    Identify and classify deadline signals from original contract text.

    Supported types:
        PAYMENT_DEADLINE
        CURE_PERIOD
        NOTICE_PERIOD
        RENEWAL_DATE
        FIXED_DEADLINE
        GENERAL_PERIOD

    Every result is marked uncertain because human verification
    is required.
    """

    if not isinstance(contract_text, str) or not contract_text.strip():
        return []

    text = re.sub(r"\s+", " ", contract_text).strip()
    results: list[dict[str, Any]] = []

    date_pattern = (
        r"\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+"
        r"\d{4}"
    )

    def add_result(
        deadline_type: str,
        period: str | None = None,
        date: str | None = None,
    ) -> None:
        record: dict[str, Any] = {
            "deadline_type": deadline_type,
            "source": "CONTRACT_TEXT",
            "uncertainty": True,
        }

        if period is not None:
            record["period"] = period

        if date is not None:
            record["date"] = date

        results.append(record)

    # 1. Identify notice periods.
    notice_pattern = re.compile(
        r"\b(?:on|upon)\s+"
        r"(?P<period>\d+\s+(?:(?:calendar|business)\s+)?days?)"
        r"\s*['’]?s?\s+prior\s+written\s+notice\b",
        re.IGNORECASE,
    )

    for match in notice_pattern.finditer(text):
        add_result(
            "NOTICE_PERIOD",
            period=match.group("period"),
        )

    # 2. Identify periods expressed using "within".
    period_pattern = re.compile(
        r"\bwithin\s+"
        r"(?P<period>\d+\s+(?:(?:calendar|business)\s+)?days?)\b",
        re.IGNORECASE,
    )

    for match in period_pattern.finditer(text):
        period = match.group("period")

        # Look at the text immediately following the period.
        following_text = text[match.end():match.end() + 100]

        # Cure period: within X days after written notice.
        if re.match(
            r"\s+after\s+(?:written\s+)?notice\b",
            following_text,
            re.IGNORECASE,
        ):
            add_result("CURE_PERIOD", period=period)
            continue

        # Payment deadline: payment, invoice, fee or amount context.
        if re.search(
            r"\b(pay|payment|invoice|fee|fees|amount|remit)\b",
            text,
            re.IGNORECASE,
        ):
            add_result("PAYMENT_DEADLINE", period=period)
        else:
            add_result("GENERAL_PERIOD", period=period)

    # 3. Identify renewal dates.
    renewal_pattern = re.compile(
        rf"\b(?:renew|renewal|renewed)\b"
        rf".{{0,50}}?\bon\s+(?P<date>{date_pattern})",
        re.IGNORECASE,
    )

    renewal_matches = list(renewal_pattern.finditer(text))

    for match in renewal_matches:
        add_result(
            "RENEWAL_DATE",
            date=match.group("date"),
        )

    # 4. Identify fixed deadlines.
    fixed_pattern = re.compile(
        rf"\b(?:by|before|no later than)\s+"
        rf"(?P<date>{date_pattern})",
        re.IGNORECASE,
    )

    for match in fixed_pattern.finditer(text):
        add_result(
            "FIXED_DEADLINE",
            date=match.group("date"),
        )

    return results


def assess_deadline_risk(
    deadline: dict[str, Any],
    reference_date: date,
    warning_days: int = 30,
) -> dict[str, Any]:
    """
    Assess deadline timing using an explicitly supplied reference date.

    This function identifies date-based urgency only.
    It does not determine legal enforceability or automatically
    conclude that a contractual obligation has been breached.
    """

    deadline_type = (
        deadline.get("deadline_type", "UNKNOWN")
        if isinstance(deadline, dict)
        else "UNKNOWN"
    )

    result = {
        "deadline_type": deadline_type,
        "status": "NEEDS_REVIEW",
        "days_remaining": None,
        "source": "CONTRACT_TEXT",
        "uncertainty": True,
        "requires_human_review": True,
    }

    # Validate the input.
    if not isinstance(deadline, dict):
        return result

    if not isinstance(reference_date, date) or isinstance(
        reference_date, datetime
    ):
        return result

    if (
        not isinstance(warning_days, int)
        or isinstance(warning_days, bool)
        or warning_days < 0
    ):
        return result

    raw_date = deadline.get("date")

    if not isinstance(raw_date, str) or not raw_date.strip():
        return result

    # Parse supported date formats.
    parsed_date = None

    supported_formats = [
        "%d %B %Y",
        "%d %b %Y",
        "%Y-%m-%d",
    ]

    for date_format in supported_formats:
        try:
            parsed_date = datetime.strptime(
                raw_date.strip(),
                date_format,
            ).date()
            break
        except ValueError:
            continue

    # An unrecognized date must be reviewed.
    if parsed_date is None:
        return result

    days_remaining = (parsed_date - reference_date).days

    result["days_remaining"] = days_remaining

    if days_remaining < 0:
        result["status"] = "OVERDUE"

    elif days_remaining == 0:
        result["status"] = "DUE_TODAY"

    elif days_remaining <= warning_days:
        result["status"] = "DUE_SOON"

    else:
        result["status"] = "UPCOMING"

    return result

def analyze_renewal_intelligence(
    contract_text: str,
    reference_date: date,
) -> dict[str, Any]:
    """
    Analyze renewal and non-renewal notice information.

    Calculates a notice deadline only when both an expiration
    date and a supported notice period are identified.

    This is date arithmetic, not a legal conclusion.
    Human verification is always required.
    """

    result = {
        "renewal_type": "UNKNOWN",
        "renewal_period": None,
        "expiration_date": None,
        "notice_period_days": None,
        "notice_deadline": None,
        "notice_deadline_status": "NEEDS_REVIEW",
        "source": "CONTRACT_TEXT",
        "uncertainty": True,
        "requires_human_review": True,
    }

    if not isinstance(contract_text, str) or not contract_text.strip():
        return result

    if not isinstance(reference_date, date) or isinstance(
        reference_date, datetime
    ):
        return result

    text = re.sub(r"\s+", " ", contract_text).strip()

    # 1. Detect automatic or manual renewal.
    automatic_pattern = re.compile(
    r"\b(?:automatically\s+renews?|"
    r"auto[\s-]?renews?|"
    r"shall\s+renew\s+automatically)\b",
    re.IGNORECASE,
    )

    manual_pattern = re.compile(
        r"\b(?:may\s+be\s+renewed|renewed\s+by\s+mutual\s+"
        r"(?:written\s+)?agreement|renewal\s+requires\s+"
        r"(?:mutual\s+)?written\s+agreement)\b",
        re.IGNORECASE,
    )

    if automatic_pattern.search(text):
        result["renewal_type"] = "AUTOMATIC"
    elif manual_pattern.search(text):
        result["renewal_type"] = "MANUAL"

    # 2. Detect renewal duration.
    duration_pattern = re.compile(
    r"\b(?:renew(?:s|ed|al)?|renewal\s+term)"
    r".{0,60}?\bfor\s+"
    r"(?P<duration>"
    r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
    r"\s+(?:years?|months?|days?))\b",
    re.IGNORECASE,
    )

    duration_match = duration_pattern.search(text)

    if duration_match:
        duration = re.sub(
            r"\s+",
            " ",
            duration_match.group("duration"),
        ).lower()

        word_numbers = {
            "one": "1",
            "two": "2",
            "three": "3",
            "four": "4",
            "five": "5",
            "six": "6",
            "seven": "7",
            "eight": "8",
            "nine": "9",
            "ten": "10",
        }

        parts = duration.split()

        if parts[0] in word_numbers:
            parts[0] = word_numbers[parts[0]]

        result["renewal_period"] = " ".join(parts)

    # 3. Detect expiration date.
    date_pattern = (
        r"\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+"
        r"\d{4}"
    )

    expiration_pattern = re.compile(
        rf"\b(?:expires?|expiration|expiry)\b"
        rf".{{0,40}}?\b(?:on|date)?\s*"
        rf"(?P<date>{date_pattern})",
        re.IGNORECASE,
    )

    expiration_match = expiration_pattern.search(text)

    expiration_date = None

    if expiration_match:
        raw_date = expiration_match.group("date")

        try:
            expiration_date = datetime.strptime(
                raw_date,
                "%d %B %Y",
            ).date()
        except ValueError:
            expiration_date = None

    if expiration_date:
        result["expiration_date"] = expiration_date.isoformat()

    # 4. Detect a notice period in days.
    notice_pattern = re.compile(
        r"\b(?P<days>\d+)\s+"
        r"(?:(?:calendar|business)\s+)?days?"
        r"\s*['’]?s?\s+prior\s+written\s+notice\b",
        re.IGNORECASE,
    )

    notice_match = notice_pattern.search(text)

    if notice_match:
        result["notice_period_days"] = int(
            notice_match.group("days")
        )

    # 5. Calculate the last notice date.
    if expiration_date and result["notice_period_days"] is not None:
        from datetime import timedelta

        notice_deadline = expiration_date - timedelta(
            days=result["notice_period_days"]
        )

        result["notice_deadline"] = notice_deadline.isoformat()

        days_remaining = (notice_deadline - reference_date).days

        if days_remaining < 0:
            result["notice_deadline_status"] = "OVERDUE"
        elif days_remaining == 0:
            result["notice_deadline_status"] = "DUE_TODAY"
        elif days_remaining <= 30:
            result["notice_deadline_status"] = "DUE_SOON"
        else:
            result["notice_deadline_status"] = "UPCOMING"

    return result
