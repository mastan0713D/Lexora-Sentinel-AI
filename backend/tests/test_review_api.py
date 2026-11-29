from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.review_api import create_review_router


class FakeGraph:
    def __init__(self, final_report=None):
        self.snapshot = SimpleNamespace(
            values={
                "matter_id": "MAT-API-001",
                "contract_id": "CON-API-001",
                "workflow_status": "PENDING_COUNSEL_REVIEW",
                "validation_status": "PASSED",
                "human_decision": "PENDING",
                "final_report": final_report if final_report is not None else {},
            },
            next=("counsel_review",),
        )

    def get_state(self, config):
        return self.snapshot

    def invoke(self, command, config):
        return {
            "workflow_status": "REPORT_GENERATED",
            "human_decision": "APPROVED",
            "final_report": {
                "reviewer_id": "Test Reviewer",
                "risk_summary": {"total_findings": 2},
            },
        }


def create_test_client(graph=None):
    app = FastAPI()
    app.include_router(create_review_router(graph or FakeGraph()))
    return TestClient(app)


def test_review_api_requires_authentication_configuration(monkeypatch):
    monkeypatch.delenv("REVIEWER_API_TOKEN", raising=False)

    client = create_test_client()
    response = client.get("/review/test-thread")

    assert response.status_code == 503


def test_review_api_rejects_missing_token(monkeypatch):
    monkeypatch.setenv("REVIEWER_API_TOKEN", "correct-token")

    client = create_test_client()
    response = client.get("/review/test-thread")

    assert response.status_code == 401


def test_review_api_rejects_invalid_token(monkeypatch):
    monkeypatch.setenv("REVIEWER_API_TOKEN", "correct-token")

    client = create_test_client()
    response = client.get(
        "/review/test-thread",
        headers={"Authorization": "Bearer wrong-token"},
    )

    assert response.status_code == 403


def test_review_status_returns_null_for_empty_final_report(monkeypatch):
    monkeypatch.setenv("REVIEWER_API_TOKEN", "correct-token")
    monkeypatch.setenv("REVIEWER_ID", "Test Reviewer")

    client = create_test_client(FakeGraph(final_report={}))

    response = client.get(
        "/review/test-thread",
        headers={"Authorization": "Bearer correct-token"},
    )

    assert response.status_code == 200
    assert response.json()["final_report"] is None
    assert response.json()["matter_id"] == "MAT-API-001"
    assert response.json()["contract_id"] == "CON-API-001"


def test_review_status_preserves_populated_final_report(monkeypatch):
    monkeypatch.setenv("REVIEWER_API_TOKEN", "correct-token")

    report = {
        "reviewer_id": "Test Reviewer",
        "risk_summary": {"total_findings": 2},
    }

    client = create_test_client(FakeGraph(final_report=report))

    response = client.get(
        "/review/test-thread",
        headers={"Authorization": "Bearer correct-token"},
    )

    assert response.status_code == 200
    assert response.json()["final_report"] == report


def test_rejection_requires_comments(monkeypatch):
    monkeypatch.setenv("REVIEWER_API_TOKEN", "correct-token")

    client = create_test_client()

    response = client.post(
        "/review/test-thread/decision",
        json={"decision": "REJECTED", "comments": ""},
        headers={"Authorization": "Bearer correct-token"},
    )

    assert response.status_code == 422
