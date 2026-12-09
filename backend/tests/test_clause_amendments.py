import pytest
import fitz

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_database
from app.amendment_api import router, _compare_clause
from app.review_auth import require_reviewer


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )
    Base.metadata.create_all(bind=engine)

    def override_database():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_database] = override_database
    app.dependency_overrides[require_reviewer] = lambda: "test-reviewer"

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_manual_amendment_starts_as_draft(client):
    response = client.post(
        "/amendments/manual",
        json={
            "matter_id": "MAT-TEST",
            "contract_id": "CON-TEST",
            "original_clause": "Confidentiality continues for 2 years.",
            "contract_text": "Test contract source text.",
            "proposed_clause": (
                "ADDITIONAL CONFIDENTIALITY. Both parties shall protect "
                "customer information from unauthorized disclosure."
            ),
            "purpose": "Protect customer information",
            "duration": "3 years after termination",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["creation_method"] == "MANUAL"
    assert data["review_status"] == "DRAFT"
    assert data["contract_id"] == "CON-TEST"


def test_decision_requires_submission_for_review(client):
    created = client.post(
        "/amendments/manual",
        json={
            "matter_id": "MAT-TEST",
            "contract_id": "CON-TEST",
            "proposed_clause": (
                "Both parties shall keep business information confidential "
                "and shall not disclose it without written authorization."
            ),
        },
    ).json()

    response = client.post(
        f"/amendments/{created['id']}/decision",
        json={"decision": "APPROVED", "comments": "Looks good"},
    )
    assert response.status_code == 409


def test_approved_amendment_can_generate_pdf(client):
    created_response = client.post(
        "/amendments/manual",
        json={
            "matter_id": "MAT-TEST",
            "contract_id": "CON-TEST",
            "contract_text": "ORIGINAL CONTRACT: payment is due within 30 days.",
            "proposed_clause": (
                "ADDITIONAL CONFIDENTIALITY. Both parties shall protect "
                "customer information from unauthorized disclosure."
            ),
        },
    )
    assert created_response.status_code == 200
    amendment_id = created_response.json()["id"]

    pending = client.post(
        f"/amendments/{amendment_id}/submit-review"
    )
    assert pending.status_code == 200
    assert pending.json()["review_status"] == "PENDING_REVIEW"

    approved = client.post(
        f"/amendments/{amendment_id}/decision",
        json={"decision": "APPROVED", "comments": "Reviewed for demo."},
    )
    assert approved.status_code == 200
    assert approved.json()["review_status"] == "APPROVED"

    pdf_response = client.get(f"/amendments/{amendment_id}/pdf")
    assert pdf_response.status_code == 200
    assert pdf_response.headers["content-type"].startswith("application/pdf")

    pdf = fitz.open(stream=pdf_response.content, filetype="pdf")
    full_text = "\n".join(page.get_text() for page in pdf)
    pdf.close()

    assert "ORIGINAL CONTRACT" in full_text
    assert "ADDITIONAL CONFIDENTIALITY" in full_text
    assert "test-reviewer" in full_text


def test_pdf_is_blocked_until_approved(client):
    created = client.post(
        "/amendments/manual",
        json={
            "matter_id": "MAT-TEST",
            "contract_id": "CON-TEST",
            "proposed_clause": (
                "Both parties shall keep business information confidential "
                "and shall not disclose it without written authorization."
            ),
        },
    ).json()

    response = client.get(f"/amendments/{created['id']}/pdf")
    assert response.status_code == 403


def test_clause_comparison_flags_conflicting_durations():
    notes = _compare_clause(
        "Confidentiality continues for 2 years after termination.",
        "Confidentiality continues for 5 years after termination.",
        "5 years after termination",
    )

    assert any("Different time periods" in note for note in notes)


def test_clause_comparison_flags_duplicate_language():
    clause = (
        "Both parties shall keep confidential information secure "
        "and shall not disclose it to unauthorized persons."
    )
    notes = _compare_clause(clause, clause, "")

    assert any("repeats" in note for note in notes)
