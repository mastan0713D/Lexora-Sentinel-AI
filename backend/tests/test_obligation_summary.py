
from app.agents.obligation_summary import summarize_obligations


def make_obligation(status):
    return {
        "lifecycle_intelligence": {
            "status": status,
        }
    }


def test_empty_obligations():
    result = summarize_obligations([])

    assert result["total_obligations"] == 0
    assert result["completion_percentage"] == 0.0


def test_counts_all_lifecycle_statuses():
    obligations = [
        make_obligation("PENDING"),
        make_obligation("PENDING"),
        make_obligation("IN_PROGRESS"),
        make_obligation("COMPLETED"),
        make_obligation("OVERDUE"),
        make_obligation("NEEDS_REVIEW"),
    ]

    result = summarize_obligations(obligations)

    assert result["total_obligations"] == 6
    assert result["pending"] == 2
    assert result["in_progress"] == 1
    assert result["completed"] == 1
    assert result["overdue"] == 1
    assert result["needs_review"] == 1


def test_completion_percentage():
    obligations = [
        make_obligation("COMPLETED"),
        make_obligation("COMPLETED"),
        make_obligation("PENDING"),
        make_obligation("OVERDUE"),
    ]

    result = summarize_obligations(obligations)

    assert result["completion_percentage"] == 50.0


def test_missing_lifecycle_requires_review():
    obligations = [
        {},
        make_obligation("PENDING"),
    ]

    result = summarize_obligations(obligations)

    assert result["total_obligations"] == 2
    assert result["needs_review"] == 1
    assert result["pending"] == 1


def test_invalid_status_requires_review():
    obligations = [
        make_obligation("UNKNOWN_STATUS"),
    ]

    result = summarize_obligations(obligations)

    assert result["needs_review"] == 1


def test_invalid_obligation_entries_are_ignored():
    obligations = [
        make_obligation("COMPLETED"),
        None,
        "invalid",
        123,
    ]

    result = summarize_obligations(obligations)

    assert result["total_obligations"] == 1
    assert result["completed"] == 1


def test_summary_always_requires_human_review():
    result = summarize_obligations([
        make_obligation("COMPLETED")
    ])

    assert result["requires_human_review"] is True
    assert result["uncertainty"] is True
