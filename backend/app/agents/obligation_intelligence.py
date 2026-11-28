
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
    # Existing mandatory language
    r"\bmust\b",
    r"\bshall\b",
    r"\bis\s+required\s+to\b",
    r"\bare\s+required\s+to\b",
    r"\bhas\s+to\b",
    r"\bhave\s+to\b",
    r"\bis\s+obligated\s+to\b",
    r"\bare\s+obligated\s+to\b",

    # Additional contractual commitments
    r"\bwill\s+provide\b",
    r"\bwill\s+pay\b",
    r"\bwill\s+deliver\b",
    r"\bwill\s+maintain\b",
    r"\bwill\s+perform\b",
    r"\bwill\s+ensure\b",
    r"\bwill\s+submit\b",
    r"\bwill\s+protect\b",
    r"\bwill\s+notify\b",
    r"\bwill\s+return\b",
    r"\bwill\s+comply\b",
    r"\bwill\s+assign\b",

    # Agreement-based commitments
    r"\bagrees\s+to\b",
    r"\bundertakes\s+to\b",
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
    Extract contractual periods and deadline signals from original text.

    Supported types:
        PAYMENT_DEADLINE
        CURE_PERIOD
        NOTICE_PERIOD
        TERMINATION_NOTICE
        INITIAL_TERM
        RENEWAL_PERIOD
        SURVIVAL_PERIOD
        RENEWAL_DATE
        FIXED_DEADLINE
        GENERAL_PERIOD

    Relative periods are not converted into calendar dates.
    Every result requires human verification.
    """

    if not isinstance(contract_text, str) or not contract_text.strip():
        return []

    text = re.sub(r"\s+", " ", contract_text).strip()
    results: list[dict[str, Any]] = []

    number_words = {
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
        "thirteen": 13,
        "fourteen": 14,
        "fifteen": 15,
        "sixteen": 16,
        "seventeen": 17,
        "eighteen": 18,
        "nineteen": 19,
        "twenty": 20,
        "thirty": 30,
        "forty": 40,
        "fifty": 50,
        "sixty": 60,
        "ninety": 90,
    }

    number_pattern = (
        r"(?:\d+|"
        + "|".join(number_words)
        + r")"
    )

    duration_pattern = re.compile(
        rf"(?P<number>{number_pattern})"
        rf"(?:\s*\(\s*(?P<numeric>\d+)\s*\))?"
        rf"\s+(?P<unit>calendar\s+days?|business\s+days?|"
        rf"days?|months?|years?)",
        re.IGNORECASE,
    )

    def normalize_duration(match: re.Match) -> dict[str, Any]:
        number = match.group("numeric")

        if number is None:
            raw_number = match.group("number").lower()
            number = str(number_words.get(raw_number, raw_number))

        unit = re.sub(
            r"\s+",
            " ",
            match.group("unit").lower(),
        )

        return {
            "period": f"{number} {unit}",
            "duration_value": int(number),
            "duration_unit": unit,
        }

    def add_result(
        deadline_type: str,
        match: re.Match,
        trigger: str | None = None,
    ) -> None:
        duration = normalize_duration(match)

        record = {
            "deadline_type": deadline_type,
            **duration,
            "triggering_event": trigger,
            "source": "CONTRACT_TEXT",
            "source_text": match.group(0),
            "uncertainty": True,
            "requires_human_review": True,
            "absolute_date": None,
        }

        results.append(record)

    # 1. Payment deadlines:
    # "within thirty (30) calendar days after receipt of invoice"
    payment_pattern = re.compile(
        rf"\bwithin\s+{duration_pattern.pattern}"
        rf".{{0,80}}?\b(?:after|from)\s+"
        rf"(?:receipt|receiving)\s+"
        rf"(?:of\s+)?(?:the\s+)?(?:invoice|invoices)\b",
        re.IGNORECASE,
    )

    for match in payment_pattern.finditer(text):
        duration_match = duration_pattern.search(match.group(0))

        if duration_match:
            add_result(
                "PAYMENT_DEADLINE",
                duration_match,
                "INVOICE_RECEIPT",
            )

    # 2. Cure periods:
    # "within fifteen (15) days after written notice"
    cure_pattern = re.compile(
    r"\b(?:"
    r"within\s+"
    r"|remain(?:s|ed)?\s+uncured\s+for\s+"
    r")"
    r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
    r"seventeen|eighteen|nineteen|twenty|thirty|forty|"
    r"fifty|sixty|ninety)"
    r"(?:\s*\(\s*(\d+)\s*\))?"
    r"\s+(?:calendar\s+)?(?:days?|months?|years?)"
    r"\s+after\s+(?:written\s+)?(?:notice|notification)\b",
    re.IGNORECASE,
    )

    for match in cure_pattern.finditer(text):
        duration_match = duration_pattern.search(match.group(0))

        if duration_match:
            add_result(
                "CURE_PERIOD",
                duration_match,
                "WRITTEN_NOTICE",
            )

    # 3. Prior written notice.
    notice_pattern = re.compile(
        rf"\b{duration_pattern.pattern}"
        rf"\s*['’]?\s+prior\s+written\s+notice\b",
        re.IGNORECASE,
    )

    for match in notice_pattern.finditer(text):
        duration_match = duration_pattern.search(match.group(0))

        if duration_match:
            termination_context = bool(
                re.search(
                    r"\b(?:terminate|termination|cancel|non[- ]renewal)\b",
                    text[max(0, match.start() - 120):match.end() + 60],
                    re.IGNORECASE,
                )
            )

            add_result(
                "NOTICE_PERIOD",
                duration_match,
                "PRIOR_WRITTEN_NOTICE",
            )

        # 4. Initial agreement term.
    initial_term_pattern = re.compile(
        r"\b(?:initial|original)\s+"
        r"(?:(?:agreement\s+)?(?:term|period)\b.{0,40}?|)"
        r"(?:of\s+)?"
        r"(?:one|two|three|four|five|six|seven|eight|nine|ten|"
        r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
        r"seventeen|eighteen|nineteen|twenty|thirty|forty|"
        r"fifty|sixty|ninety|\d+)"
        r"(?:\s*\(\s*\d+\s*\))?"
        r"\s+(?:calendar\s+)?(?:days?|months?|years?)\b"
        r"(?:\s+(?:agreement\s+)?(?:term|period)\b)?",
        re.IGNORECASE,
    )

    for match in initial_term_pattern.finditer(text):
        duration_match = duration_pattern.search(match.group(0))

        if duration_match:
            add_result(
                "INITIAL_TERM",
                duration_match,
                "AGREEMENT_COMMENCEMENT",
            )

    # 5. Renewal periods.
    renewal_pattern = re.compile(
        rf"\b(?:renew|renews|renewed|renewal)\b"
        rf".{{0,70}}?{duration_pattern.pattern}",
        re.IGNORECASE,
    )

    for match in renewal_pattern.finditer(text):
        duration_match = duration_pattern.search(match.group(0))

        if duration_match:
            add_result(
                "RENEWAL_PERIOD",
                duration_match,
                "RENEWAL",
            )

    # 6. Confidentiality or other survival periods.
    survival_pattern = re.compile(
        rf"\b(?:survive|survives|survival|continue\s+after|"
        rf"remain\s+in\s+effect\s+after)\b"
        rf".{{0,80}}?{duration_pattern.pattern}"
        rf".{{0,40}}?\bafter\s+termination\b",
        re.IGNORECASE,
    )

    for match in survival_pattern.finditer(text):
        duration_match = duration_pattern.search(match.group(0))

        if duration_match:
            add_result(
                "SURVIVAL_PERIOD",
                duration_match,
                "CONTRACT_TERMINATION",
            )

    # 7. Legacy "within X days" detection.
    legacy_pattern = re.compile(
        rf"\bwithin\s+{duration_pattern.pattern}",
        re.IGNORECASE,
    )

    for match in legacy_pattern.finditer(text):
        duration_match = duration_pattern.search(match.group(0))

        if not duration_match:
            continue

        period = normalize_duration(duration_match)["period"]

        # Avoid duplicate extraction.
        if any(
            item.get("period") == period
            and item.get("source_text")
            and item["source_text"].lower() in text.lower()
            and item["deadline_type"] in {
                "PAYMENT_DEADLINE",
                "CURE_PERIOD",
            }
            for item in results
        ):
            continue

        following_text = text[match.end():match.end() + 100]

        if re.match(
            r"\s+after\s+(?:written\s+)?notice\b",
            following_text,
            re.IGNORECASE,
        ):
            continue

        if re.search(
            r"\b(pay|payment|invoice|fee|fees|amount|remit)\b",
            text,
            re.IGNORECASE,
        ):
            deadline_type = "PAYMENT_DEADLINE"
        else:
            deadline_type = "GENERAL_PERIOD"

        add_result(
            deadline_type,
            duration_match,
            "UNSPECIFIED",
        )

    # 8. Renewal dates.
    date_pattern = (
        r"\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+"
        r"\d{4}"
    )

    renewal_date_pattern = re.compile(
        rf"\b(?:renew|renewal|renewed)\b"
        rf".{{0,50}}?\bon\s+(?P<date>{date_pattern})",
        re.IGNORECASE,
    )

    for match in renewal_date_pattern.finditer(text):
        results.append({
            "deadline_type": "RENEWAL_DATE",
            "date": match.group("date"),
            "source": "CONTRACT_TEXT",
            "source_text": match.group(0),
            "uncertainty": True,
            "requires_human_review": True,
        })

    # 9. Fixed calendar deadlines.
    fixed_pattern = re.compile(
        rf"\b(?:by|before|no later than)\s+"
        rf"(?P<date>{date_pattern})",
        re.IGNORECASE,
    )

    for match in fixed_pattern.finditer(text):
        results.append({
            "deadline_type": "FIXED_DEADLINE",
            "date": match.group("date"),
            "source": "CONTRACT_TEXT",
            "source_text": match.group(0),
            "uncertainty": True,
            "requires_human_review": True,
        })

    # Remove exact duplicates while preserving extraction order.
    unique_results = []
    seen = set()

    for item in results:
        key = (
            item["deadline_type"],
            item.get("period"),
            item.get("date"),
            item.get("triggering_event"),
        )

        if key not in seen:
            seen.add(key)
            unique_results.append(item)

    return unique_results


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
    Analyze renewal, initial term, and non-renewal notice information.

    Calculates a notice deadline only when both an expiration
    date and a supported notice period are identified.

    This is date arithmetic, not a legal conclusion.
    Human verification is always required.
    """

    result = {
        "renewal_type": "UNKNOWN",
        "initial_term": None,
        "renewal_period": None,
        "renewal_condition": None,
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

    number_words = {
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
        "eleven": "11",
        "twelve": "12",
        "thirteen": "13",
        "fourteen": "14",
        "fifteen": "15",
        "sixteen": "16",
        "seventeen": "17",
        "eighteen": "18",
        "nineteen": "19",
        "twenty": "20",
        "thirty": "30",
        "forty": "40",
        "fifty": "50",
        "sixty": "60",
        "ninety": "90",
    }

    number_pattern = (
        r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|"
        r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
        r"seventeen|eighteen|nineteen|twenty|thirty|forty|"
        r"fifty|sixty|ninety)"
    )

    def normalize_duration(number: str, numeric: str | None, unit: str) -> str:
        value = numeric if numeric else number_words.get(
            number.lower(), number
        )

        unit = unit.lower().rstrip("s")

        if value == "1":
            return f"{value} {unit}"

        return f"{value} {unit}s"
    # 1. Detect automatic or manual renewal.

    automatic_pattern = re.compile(
        r"\b(?:automatically\s+renews?|"
        r"auto[\s-]?renews?|"
        r"shall\s+renew\s+automatically)\b",
        re.IGNORECASE,
    )

    manual_pattern = re.compile(
        r"\b(?:may\s+be\s+renewed|"
        r"renewed\s+by\s+mutual\s+(?:written\s+)?agreement|"
        r"renewal\s+requires\s+(?:(?:a|an)\s+)?"
        r"(?:mutual\s+)?written\s+"
        r"(?:agreement|amendment))\b",
        re.IGNORECASE,
    )

    amendment_pattern = re.compile(
        r"\brenewal\s+requires\s+(?:(?:a|an)\s+)?"
        r"(?:mutual\s+)?written\s+amendment"
        r".{0,100}?"
        r"(?:signed\s+by\s+both\s+parties|"
        r"executed\s+by\s+both\s+parties)\b",
        re.IGNORECASE,
    )

    if automatic_pattern.search(text):
        result["renewal_type"] = "AUTOMATIC"
    elif manual_pattern.search(text):
        result["renewal_type"] = "MANUAL"

    if amendment_pattern.search(text):
        result["renewal_condition"] = (
            "WRITTEN_AMENDMENT_SIGNED_BY_BOTH_PARTIES"
        )
    elif re.search(
        r"\brenewal\s+requires\s+"
        r"(?:mutual\s+)?written\s+agreement\b",
        text,
        re.IGNORECASE,
    ):
        result["renewal_condition"] = "WRITTEN_AGREEMENT_REQUIRED"
    elif re.search(
        r"\bmay\s+be\s+renewed\b",
        text,
        re.IGNORECASE,
    ):
        result["renewal_condition"] = "RENEWAL_OPTION_SUBJECT_TO_AGREEMENT"

    
    # 2. Detect initial agreement term separately.

    initial_term_pattern = re.compile(
        rf"\b(?:initial|original)\s+"
        rf"(?:agreement\s+)?(?:term|period)\b"
        rf"\s*(?:of|is|shall\s+be)?\s*"
        rf"(?P<number>{number_pattern})"
        rf"(?:\s*\(\s*(?P<numeric>\d+)\s*\))?"
        rf"\s+(?P<unit>years?|months?|days?)\b",
        re.IGNORECASE,
    )

    # Also support wording such as:
    # "runs for an initial twelve-month period"
    # "initial twelve (12)-month period"

    initial_duration_pattern = re.compile(
        rf"\b(?:initial|original)\s+"
        rf"(?P<number>{number_pattern})"
        rf"(?:\s*\(\s*(?P<numeric>\d+)\s*\))?"
        rf"[-\s]+"
        rf"(?P<unit>years?|months?|days?)"
        rf"\s+period\b",
        re.IGNORECASE,
    )

    initial_match = initial_term_pattern.search(text)

    if not initial_match:
        initial_match = initial_duration_pattern.search(text)

    if initial_match:
        result["initial_term"] = normalize_duration(
            initial_match.group("number"),
            initial_match.group("numeric"),
            initial_match.group("unit"),
        )

    # 3. Detect renewal duration.
    # Search sentence by sentence to avoid confusing survival
    # periods or unrelated contract durations with renewal periods.

    renewal_duration_pattern = re.compile(
        rf"\b(?:renew(?:s|ed|al)?|renewal\s+term)"
        rf".{{0,80}}?\bfor\s+"
        rf"(?P<number>{number_pattern})"
        rf"(?:\s*\(\s*(?P<numeric>\d+)\s*\))?"
        rf"\s+(?P<unit>years?|months?|days?)\b",
        re.IGNORECASE,
    )

    sentences = re.split(r"(?<=[.;])\s+", text)

    for sentence in sentences:
        duration_match = renewal_duration_pattern.search(sentence)

        if duration_match:
            result["renewal_period"] = normalize_duration(
                duration_match.group("number"),
                duration_match.group("numeric"),
                duration_match.group("unit"),
            )
            break

    # 4. Detect expiration date.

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

    # 5. Detect notice period.

    notice_pattern = re.compile(
        rf"\b(?P<number>\d+|one|two|three|four|five|six|seven|"
        rf"eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|"
        rf"forty|fifty|sixty|ninety)\s+"
        rf"(?:(?:calendar|business)\s+)?days?"
        rf"\s*['’]?s?\s+prior\s+written\s+notice\b",
        re.IGNORECASE,
    )

    notice_match = notice_pattern.search(text)

    if notice_match:
        notice_number = notice_match.group("number").lower()

        result["notice_period_days"] = int(
            number_words.get(notice_number, notice_number)
        )

    # 6. Calculate notice deadline only when both inputs exist.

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
