"""Eight understandable processing nodes. Phase 6 adds durable human interrupts."""
import re
from datetime import date
from datetime import datetime, timezone
from typing import Any
from app.agents.obligation_summary import summarize_obligations
from pydantic import BaseModel, Field, ValidationError
from app.rag.retrieval import retrieve_top_chunks
from app.agents.evidence_comparison import compare_clause_with_rule
from app.agents.risk_engine import assess_finding_risk
from app.agents.severity_engine import classify_deviation_severity
from app.agents.recommendation_engine import generate_risk_recommendations
from app.agents.obligation_intelligence import (
    classify_obligation,
    classify_deadline_signals,
    assess_deadline_risk,
    analyze_renewal_intelligence,
)
from app.agents.obligation_lifecycle import (
    assess_obligation_lifecycle,
)
CATEGORIES = {
    "payment": ["payment", "invoice", "fee", "fees"],
    "confidentiality": ["confidential", "confidentiality"],
    "termination": ["termination", "terminate", "breach", "cure"],
    "renewal": ["renewal", "renew", "non-renewal"],
    "liability": ["liability", "damages", "indemnity", "indemnification"],
    "governing_law": ["governing law", "jurisdiction", "laws of"],
    "dispute_resolution": ["dispute", "arbitration", "courts"],
    "notice_period": ["notice", "prior written notice"],
    "service_level_agreement": ["service level", "availability", "priority"],
}

PLAYBOOK_DOCUMENTS_BY_CATEGORY = {
    "payment": ["PB-01"],
    "termination": ["PB-02"],
    "renewal": ["PB-02"],
    "confidentiality": ["PB-03"],
    "liability": ["PB-03"],
    "governing_law": ["PB-03"],
    "dispute_resolution": ["PB-03"],
}

# Only these approved playbook rules can support each category.
PLAYBOOK_RULES_BY_CATEGORY = {
    "payment": {"PAY-01", "PAY-02", "PAY-03"},
    "termination": {"TERM-01", "TERM-02"},
    "renewal": {"REN-01", "REN-02"},
    "confidentiality": {"CONF-01"},
    "liability": {"LIAB-01"},
    "governing_law": {"DISP-01"},
    "dispute_resolution": {"DISP-01"},
    "service_level_agreement": {"SLA-01"},
}



class ObligationRecord(BaseModel):
    responsible_party: str | None = None
    beneficiary: str | None = None
    description: str = Field(min_length=1)
    amount: str | None = None
    currency: str | None = None
    due_date: str | None = None
    triggering_event: str | None = None
    renewal_date: str | None = None
    notice_period: str | None = None
    cure_period: str | None = None
    source_clause: str
    page_number: int = Field(ge=1)
    uncertainty: bool = True

def _get_gemini_analysis_by_clause(
    state: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """
    Return Gemini analysis indexed by clause ID.

    Only structured analysis already stored in workflow state is used.
    """
    analysis_by_clause = {}

    for item in state.get("llm_analysis", []):
        clause_id = item.get("clause_id")
        analysis = item.get("analysis")

        if (
            clause_id
            and isinstance(analysis, dict)
            and item.get("review_required") is True
        ):
            analysis_by_clause[clause_id] = analysis

    return analysis_by_clause

def _category(heading: str, text: str) -> str:
    combined = f"{heading} {text}".lower()
    for name, words in CATEGORIES.items():
        if any(word in combined for word in words):
            return name
    return "other"

def secure_intake_node(state: dict[str, Any]) -> dict[str, Any]:
    """Node 1: validate required IDs, extracted text, and page references."""
    matter_id = str(state.get("matter_id", "")).strip()
    contract_id = str(state.get("contract_id", "")).strip()
    contract_text = str(state.get("contract_text", "")).strip()
    if not matter_id:
        return {"workflow_status": "FAILED", "error_message": "Matter ID is required."}
    if not contract_id:
        return {"workflow_status": "FAILED", "error_message": "Contract ID is required."}
    if not contract_text:
        return {"workflow_status": "FAILED", "error_message": "Extracted contract text is required."}
    for page in state.get("pages", []):
        if not isinstance(page.get("page_number"), int) or page["page_number"] < 1:
            return {"workflow_status": "FAILED", "error_message": "Page references must be positive integers."}
    return {
        "workflow_status": "INTAKE_VALIDATED",
        "error_message": "",
        "contract_metadata": {
            **(state.get("contract_metadata") or {}),
            "received_at": datetime.now(timezone.utc).isoformat(),
            "matter_id": matter_id,
            "contract_id": contract_id,
        },
    }


def clause_segmentation_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Node 2: segment contract text into clauses.

    Supports both heading-based contracts and contracts
    without formal headings.
    """

    heading_re = re.compile(
        r"(?m)^\s*((?:\d+(?:\.\d+)*[.)]?\s+)?[A-Z][A-Za-z /&,-]{2,70})\s*$"
    )

    pages = state.get("pages") or [{
        "page_number": 1,
        "text": state.get("contract_text", "")
    }]

    clauses = []

    for page in pages:

        text = page.get("text", "")
        page_number = page["page_number"]

        matches = list(heading_re.finditer(text))

        # CASE 1: Contract has no formal headings.
        # Split it into sentence-level clauses.
        if not matches:

            sentences = re.split(
                r"(?<=[.!?])\s+(?=[A-Z0-9])",
                text.strip()
            )

            clause_number = 0

            for sentence in sentences:

                sentence = sentence.strip()

                if not sentence:
                    continue

                clause_number += 1

                category = _category("", sentence)

                heading = (
                    category.replace("_", " ").title()
                    if category != "other"
                    else "Unclassified text"
                )

                clauses.append({
                    "clause_id": (
                        f"page-{page_number}-clause-{clause_number}"
                    ),
                    "heading": heading,
                    "category": category,
                    "text": sentence,
                    "page_number": page_number,
                    "uncertainty": True,
                })

            continue

        # CASE 2: Contract contains formal headings.
        for i, match in enumerate(matches):

            end = (
                matches[i + 1].start()
                if i + 1 < len(matches)
                else len(text)
            )

            heading = match.group(1).strip()
            body = text[match.end():end].strip()

            if not body:
                continue

            full_text = f"{heading}\n{body}"

            clauses.append({
                "clause_id": (
                    f"page-{page_number}-clause-{i + 1}"
                ),
                "heading": heading,
                "category": _category(heading, full_text),
                "text": full_text,
                "page_number": page_number,
                "uncertainty": False,
            })

    return {
        "clauses": clauses,
        "workflow_status": "CLAUSES_SEGMENTED",
    }

def legal_retrieval_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Node 3: retrieve approved evidence from category-matched playbooks.
    """
    evidence = []

    for clause in state.get("clauses", []):
        category = clause["category"]

        # Only search documents approved for this clause category.
        allowed_documents = PLAYBOOK_DOCUMENTS_BY_CATEGORY.get(
            category, []
        )

        try:
            result = retrieve_top_chunks(
                query=f"{category}: {clause['text']}",
                top_k=3,
                matter_scope=state.get(
                    "playbook_scope", "synthetic-demo"
                ),
                document_ids=allowed_documents,
            )

        except Exception as exc:
            result = {
                "status": "INSUFFICIENT EVIDENCE",
                "results": [],
                "error": str(exc),
            }

        evidence.append({
            "clause_id": clause["clause_id"],
            "retrieval_status": result["status"],
            "results": result["results"],
            "error": result.get("error"),
        })

    return {
        "retrieved_evidence": evidence,
        "workflow_status": "EVIDENCE_RETRIEVED",
    }

def _extract_relevant_rules(
    category: str,
    source_text: str,
) -> list[dict[str, str]]:
    """
    Extract individual approved playbook rules relevant to a category.

    Unknown rule IDs and unrelated rule IDs are not treated as evidence.
    """

    allowed_rule_ids = PLAYBOOK_RULES_BY_CATEGORY.get(category, set())

    if not allowed_rule_ids or not source_text:
        return []

    rule_pattern = re.compile(
        r"(?im)^\s*Rule\s+"
        r"([A-Z]{2,5}-\d{2})"
        r"\s*[–—-]\s*([^\r\n]+)"
    )

    matches = list(rule_pattern.finditer(source_text))
    relevant_rules = []

    for index, match in enumerate(matches):

        rule_id = match.group(1).upper()

        if rule_id not in allowed_rule_ids:
            continue

        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(source_text)

        rule_text = source_text[start:end].strip()

        if rule_text:
            relevant_rules.append({
                "rule_id": rule_id,
                "text": rule_text,
            })

    return relevant_rules

def build_risk_summary(findings: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Build an aggregate risk and severity summary.

    This function summarizes existing assessments.
    It does not calculate or modify risk scores.
    """

    risk_levels = {
        "LOW": 0,
        "MEDIUM": 0,
        "HIGH": 0,
        "CRITICAL": 0,
    }

    assessed_findings = 0
    unassessed_findings = 0

    classified_severities = 0
    unclassified_severities = 0

    findings_requiring_review = 0
    uncertainty_detected = False

    for finding in findings:

        risk = finding.get("risk_assessment", {})

        risk_level = risk.get("risk_level")

        if risk_level in risk_levels:
            risk_levels[risk_level] += 1
            assessed_findings += 1
        else:
            unassessed_findings += 1

        requires_review = (
            risk.get("requires_human_review", True)
        )

        uncertainty_detected = (
            uncertainty_detected
            or risk.get("uncertainty", True)
        )

        for severity in finding.get("severity_assessments", []):

            if severity.get("severity_status") == "CLASSIFIED":
                classified_severities += 1
            else:
                unclassified_severities += 1

            requires_review = (
                requires_review
                or severity.get("requires_human_review", True)
            )

            uncertainty_detected = (
                uncertainty_detected
                or severity.get("uncertainty", True)
            )

        if requires_review:
            findings_requiring_review += 1

    if not findings:
        overall_status = "NO_FINDINGS"
    elif findings_requiring_review > 0:
        overall_status = "REQUIRES_HUMAN_REVIEW"
    else:
        overall_status = "REVIEW_NOT_REQUIRED"

    return {
        "total_findings": len(findings),

        "risk_level_counts": risk_levels,

        "assessed_findings": assessed_findings,
        "unassessed_findings": unassessed_findings,

        "classified_severities": classified_severities,
        "unclassified_severities": unclassified_severities,

        "findings_requiring_human_review": (
            findings_requiring_review
        ),

        "overall_status": overall_status,
        "uncertainty": uncertainty_detected,
    }

def deviation_analysis_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Node 4: create findings using category-matched approved rules.

    Comparisons create review candidates, not legal decisions.
    All findings remain subject to human review.
    """

    by_clause = {
        item["clause_id"]: item
        for item in state.get("retrieved_evidence", [])
    }

    findings = []
    evidence_quality = []
    evidence_warnings = []

    for clause in state.get("clauses", []):

        clause_id = clause["clause_id"]
        category = clause["category"]
        contract_text = clause["text"]

        retrieval = by_clause.get(clause_id, {})
        sources = retrieval.get("results", [])

        relevant_evidence = []
        source_references = []
        rule_comparisons = []

        for source in sources:

            rules = _extract_relevant_rules(
                category,
                source.get("text", ""),
            )

            for rule in rules:

                rule_text = rule["text"]
                rule_id = rule["rule_id"]

                relevant_evidence.append(rule_text)

                source_references.append({
                    "document_id": source.get("document_id"),
                    "document_name": source.get("document_name"),
                    "playbook_version": source.get("playbook_version"),
                    "page_number": source.get("page_number"),
                    "chunk_id": source.get("chunk_id"),
                    "rule_id": rule_id,
                })

                comparison = compare_clause_with_rule(
                    category=category,
                    contract_text=contract_text,
                    rule_id=rule_id,
                    playbook_text=rule_text,
                )

                rule_comparisons.append(comparison)

        
        if relevant_evidence:

            status = "REQUIRES HUMAN REVIEW"

            explanation = (
                "Category-matched approved playbook rules were retrieved "
                "and comparison candidates were prepared. A reviewer must "
                "verify the exact contract wording, rule and comparison. "
                "No automatic legal conclusion was made."
            )

        else:

            status = "INSUFFICIENT EVIDENCE"

            explanation = (
                "No identifiable approved rule matching this clause "
                "category was retrieved. No legal conclusion has been inferred."
            )

            evidence_warnings.append(
                f"{clause_id}: No category-matched approved rule was found."
            )

        # Create the finding regardless of evidence availability.
        finding = {
            "clause_id": clause_id,
            "category": category,
            "status": status,
            "contract_evidence": contract_text,
            "playbook_evidence": relevant_evidence,
            "source_references": source_references,
            "rule_comparisons": rule_comparisons,
            "explanation": explanation,
            "uncertainty": True,
        }

        # Phase 8: Evidence-backed risk assessment
        finding["risk_assessment"] = assess_finding_risk(finding)
        # Phase 9.1: Explainable risk recommendations
        finding["risk_recommendations"] = generate_risk_recommendations(finding)
        finding["severity_assessments"] = [
            {
                "rule_id": (
                    comparison.get("rule_id")
                    if isinstance(comparison, dict)
                    else None
                ),
                "comparison_status": (
                    comparison.get("comparison_status")
                    if isinstance(comparison, dict)
                    else None
                ),
                **classify_deviation_severity(comparison),
            }
            for comparison in rule_comparisons
        ]

        findings.append(finding)


        evidence_quality.append({
            "clause_id": clause_id,
            "category": category,
            "retrieved_chunk_count": len(sources),
            "relevant_rule_count": len(relevant_evidence),
            "comparison_count": len(rule_comparisons),
            "manual_review_count": sum(
                1
                for item in rule_comparisons
                if item.get("requires_human_review", True)
            ),
            "status": (
                "RELEVANT_RULES_FOUND"
                if relevant_evidence
                else "NO_RELEVANT_RULES_FOUND"
            ),
        })

    # Phase 8.5: Aggregate risk and severity summary
    risk_summary = build_risk_summary(findings)

    return {
        "deviation_results": findings,
        "risk_summary": risk_summary,
        "evidence_quality": evidence_quality,
        "evidence_warnings": evidence_warnings,
        "workflow_status": "DEVIATIONS_PREPARED",
    }




def obligation_extraction_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Node 5: Extract explicit dates and time periods.

    Combines regex signals with Gemini structured extraction.
    Original contract text remains the source of evidence.
    """

    obligations = []

    # Use one reference date for all obligations in this extraction run.
    reference_date = date.today()

    gemini_by_clause = _get_gemini_analysis_by_clause(state)

    period_re = re.compile(
        r"\bwithin\s+("
        r"[A-Za-z]+\s*\(?\s*\d+\s*\)?\s+"
        r"(?:(?:business|calendar)\s+)?days?"
        r"|\d+\s+(?:(?:business|calendar)\s+)?days?"
        r"|[A-Za-z]+\s+(?:(?:business|calendar)\s+)?days?"
        r")",
        re.IGNORECASE,
    )

    date_re = re.compile(
    r"\b(?:on|by|before|no later than)\s+"
    r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",
    re.IGNORECASE,
    )

    cure_re = re.compile(
        r"\bwithin\s+("
        r"[A-Za-z]+\s*\(?\s*\d+\s*\)?\s+"
        r"(?:(?:business|calendar)\s+)?days?"
        r"|\d+\s+(?:(?:business|calendar)\s+)?days?"
        r"|[A-Za-z]+\s+(?:(?:business|calendar)\s+)?days?"
        r")\s+after\s+(?:written\s+)?notice\b",
        re.IGNORECASE,
    )

    notice_re = re.compile(
        r"\b(?:on|upon)\s+("
        r"[A-Za-z]+\s*\(?\s*\d+\s*\)?\s+"
        r"(?:(?:business|calendar)\s+)?days?"
        r"|\d+\s+(?:(?:business|calendar)\s+)?days?"
        r"|[A-Za-z]+\s+(?:(?:business|calendar)\s+)?days?"
        r")['’]?\s+(?:prior\s+)?(?:written\s+)?notice\b",
        re.IGNORECASE,
    )

    for clause in state.get("clauses", []):

        clause_text = clause["text"]
        clause_id = clause["clause_id"]
        signals = []

        # 1. Existing regex extraction
        for match in period_re.finditer(clause_text):
            signals.append({
                "kind": "period",
                "value": match.group(1).strip(),
            })

        for match in cure_re.finditer(clause_text):
            signals.append({
                "kind": "cure_period",
                "value": match.group(1).strip(),
            })

        for match in notice_re.finditer(clause_text):
            signals.append({
                "kind": "notice",
                "value": match.group(1).strip(),
            })

        for match in date_re.finditer(clause_text):
            signals.append({
                "kind": "date",
                "value": match.group(1).strip(),
            })

        # 2. Remove duplicate signals
        unique_signals = []
        seen = set()

        for signal in signals:
            key = (signal["kind"], signal["value"].lower())

            if key not in seen:
                seen.add(key)
                unique_signals.append(signal)

        # 3. Get Gemini analysis for this exact clause
        gemini = gemini_by_clause.get(clause_id, {})

        # 4. Keep Gemini values only when they are valid
        def valid_text(value):
            if isinstance(value, str) and value.strip():
                return value.strip()
            return None

        responsible_party = valid_text(
            gemini.get("responsible_party")
        )

        beneficiary = valid_text(
            gemini.get("beneficiary")
        )

        currency = valid_text(gemini.get("currency"))

        triggering_event = valid_text(
            gemini.get("triggering_event")
        )

        raw_amount = gemini.get("amount")

        amount = None
        if (
            isinstance(raw_amount, (int, float))
            and not isinstance(raw_amount, bool)
            and raw_amount >= 0
        ):
            amount = str(raw_amount)

        # 5. Determine whether this clause has useful information
        has_gemini_data = any([
            responsible_party,
            beneficiary,
            amount,
            currency,
            triggering_event,
        ])

        # Phase 9.2.4: Analyze renewal intelligence before deciding
        # whether this clause should be skipped.
        renewal_intelligence = analyze_renewal_intelligence(
            contract_text=clause_text,
            reference_date=reference_date,
        )

        # Retain clauses containing meaningful renewal information.
        has_renewal_data = (
            renewal_intelligence.get("renewal_type")
            in {"AUTOMATIC", "MANUAL"}
            or any(
                renewal_intelligence.get(field) is not None
                for field in (
                    "initial_term",
                    "renewal_period",
                    "renewal_condition",
                    "expiration_date",
                )
            )
        )

        # Skip only when no useful obligation or renewal information exists.
        if (
            not unique_signals
            and not has_gemini_data
            and not has_renewal_data
        ):
            continue

        # Phase 9.2.1: Classify obligation using original contract text.
        # Phase 9.2.5: Assess the lifecycle of this obligation.
        # Extract deadline signals before mapping lifecycle due dates.
        deadline_signals = classify_deadline_signals(clause_text)
        # Phase 9.2.5: Map an unambiguous fixed deadline to the obligation.
        due_date = None

        fixed_deadlines = [
            deadline
            for deadline in deadline_signals
            if deadline.get("deadline_type") == "FIXED_DEADLINE"
            and isinstance(deadline.get("date"), str)
        ]

        # Only map a date when exactly one fixed deadline exists.
        # Multiple dates require human interpretation.
        if len(fixed_deadlines) == 1:
            raw_due_date = fixed_deadlines[0]["date"]

            supported_formats = [
                "%d %B %Y",
                "%d %b %Y",
                "%Y-%m-%d",
            ]

            for date_format in supported_formats:
                try:
                    parsed_due_date = datetime.strptime(
                        raw_due_date.strip(),
                        date_format,
                    ).date()

                    due_date = parsed_due_date.isoformat()
                    break

                except ValueError:
                    continue

        # Assess the lifecycle using the mapped due date.
        lifecycle_intelligence = assess_obligation_lifecycle(
            obligation={
                "due_date": due_date,
            },
            reference_date=reference_date,
        )

        classification = classify_obligation(clause_text)
        # Phase 9.2.3: Assess the urgency of every extracted deadline.
        deadline_signals = classify_deadline_signals(clause_text)

        deadline_intelligence = [
            {
                **deadline,
                **assess_deadline_risk(
                    deadline=deadline,
                    reference_date=reference_date,
                ),
            }
            for deadline in deadline_signals
        ]
        # 6. Create combined obligation
        obligations.append({
            "obligation_classification": classification["classification"],
            "classification_reason": classification["reason"],
            "classification_source": classification["source"],
            "classification_uncertainty": classification["uncertainty"],
            "deadline_intelligence": deadline_intelligence,
            "renewal_intelligence": renewal_intelligence,
            "lifecycle_intelligence": lifecycle_intelligence,
            "responsible_party": responsible_party,
            "beneficiary": beneficiary,
            "description": clause_text,
            "amount": amount,
            "currency": currency,
            "due_date": due_date,
            "triggering_event": triggering_event,
            "renewal_date": None,

            "notice_period": "; ".join(
                signal["value"]
                for signal in unique_signals
                if signal["kind"] == "notice"
            ) or None,

            "cure_period": "; ".join(
                signal["value"]
                for signal in unique_signals
                if signal["kind"] == "cure_period"
            ) or None,

            "extracted_signals": unique_signals,
            "source_clause": clause_id,
            "page_number": clause["page_number"],
            "uncertainty": True,
        })

    # Phase 9.2.6: Generate aggregate obligation summary.
    obligation_summary = summarize_obligations(obligations)

    return {
        "obligations": obligations,
        "obligation_summary": obligation_summary,
        "workflow_status": "OBLIGATIONS_EXTRACTED",
    }

def validation_node(state: dict[str, Any]) -> dict[str, Any]:
    """Node 6: validate obligation fields and all evidence source references."""
    errors = []
    known_ids = {item["clause_id"] for item in state.get("clauses", [])}
    for index, item in enumerate(state.get("obligations", []), start=1):
        try:
            ObligationRecord.model_validate(item)
        except ValidationError as exc:
            errors.append(f"Obligation {index}: {exc}")
        if item.get("source_clause") not in known_ids:
            errors.append(f"Obligation {index}: source clause does not exist.")
    required = ("document_id", "document_name", "playbook_version", "page_number", "chunk_id")
    for finding in state.get("deviation_results", []):
        for source in finding.get("source_references", []):
            if not all(source.get(key) for key in required):
                errors.append(f"Finding {finding.get('clause_id')}: incomplete evidence reference.")
    passed = not errors
    return {
        "validation_status": "PASSED" if passed else "FAILED",
        "validation_errors": errors,
        "workflow_status": "VALIDATION_PASSED" if passed else "VALIDATION_FAILED",
    }

def counsel_review_node(state: dict[str, Any]) -> dict[str, Any]:
    """Node 7: hand off validated work as pending; never self-approve."""
    if state.get("validation_status") != "PASSED":
        return {"workflow_status": "BLOCKED_VALIDATION", "human_decision": "NOT_READY"}
    return {"workflow_status": "PENDING_COUNSEL_REVIEW", "human_decision": "PENDING"}


def reporting_node(state: dict[str, Any]) -> dict[str, Any]:
    """Node 8: generate a report only after approval, reviewer identity, and validation."""

    # Existing approval safeguards — do not remove.
    if (
        state.get("human_decision") != "APPROVED"
        or not state.get("reviewer_id")
        or state.get("validation_status") != "PASSED"
    ):
        return {
            "workflow_status": "REPORT_BLOCKED",
            "final_report": {},
        }

    deviations = state.get("deviation_results", [])

    # Phase 9.1: Collect explainable risk recommendations.
    risk_recommendations = []

    for finding in deviations:
        if not isinstance(finding, dict):
            continue

        recommendation_data = finding.get(
            "risk_recommendations", {}
        )

        if not isinstance(recommendation_data, dict):
            continue

        risk_recommendations.append({
            "clause_id": finding.get("clause_id"),
            "category": finding.get("category"),
            "recommendation_status": recommendation_data.get(
                "recommendation_status"
            ),
            "recommendations": recommendation_data.get(
                "recommendations", []
            ),
            "reason": recommendation_data.get("reason"),
            "requires_human_review": recommendation_data.get(
                "requires_human_review", True
            ),
        })

    report = {
        "matter_id": state.get("matter_id"),
        "contract_id": state.get("contract_id"),
        "clauses": state.get("clauses", []),
        "deviations": deviations,

        # Phase 8: Aggregate risk intelligence
        "risk_summary": state.get("risk_summary", {}),

        # Phase 9.1: Explainable risk recommendations
        "risk_recommendations": risk_recommendations,

        "obligations": state.get("obligations", []),
        "validation_status": state.get("validation_status"),
        "human_decision": state.get("human_decision"),
        "reviewer_id": state.get("reviewer_id"),
        "reviewer_comments": state.get("reviewer_comments", ""),
        "review_timestamp": state.get("review_timestamp"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }

    return {
        "final_report": report,
        "workflow_status": "REPORT_GENERATED",
    }
