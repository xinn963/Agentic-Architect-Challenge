import json
import pytest

from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

from part1_customer_support.classifier import classify_and_route

from part1_customer_support.queue import (
    enqueue_email,
    run_next,
    get_result
)


def mock_classification(category):

    return json.dumps({
        "categories": [category],
        "data_loss": False,
        "service_outage": False,
        "security_breach": False,
        "risk_uncertain": False
    })


@pytest.mark.parametrize(
    "email, expected",
    [
        ("All my files disappeared", "Data loss"),
        ("The server is down", "Service outage"),
        ("My account was hacked", "Security breach")
    ]
)
def test_independent_risk_detection(email, expected):

    result = classify_and_route(
        email,
        1,
        ai=lambda prompt: mock_classification("Technical")
    )

    assert result["route"] == "human"
    assert expected in result["reasons"]


def test_duplicate_queue(tmp_path):

    db = tmp_path / "test.db"

    ai = Mock(
        return_value=mock_classification("Billing")
    )

    enqueue_email("E001", "C001", "I want a refund", db)

    first = run_next(db_path=db, ai=ai)

    enqueue_email("E001", "C001", "I want a refund", db)

    second = run_next(db_path=db, ai=ai)

    assert first["email_id"] == "E001"
    assert second is None
    assert ai.call_count == 1
    assert get_result("E001", db) == first["result"]


def test_queue_order_and_history(tmp_path):

    db = tmp_path / "test.db"
    now = datetime.now(timezone.utc)

    ai = Mock(
        return_value=mock_classification("Billing")
    )

    for i in range(4):

        enqueue_email(
            f"E{i}",
            "C001",
            "I want a refund",
            db,
            received_at=now + timedelta(minutes=i)
        )

    results = [
        run_next(db_path=db, ai=ai)
        for _ in range(4)
    ]

    assert [r["email_id"] for r in results] == [
        "E0", "E1", "E2", "E3"
    ]

    assert results[-1]["result"]["contact_count"] == 4
    assert results[-1]["result"]["route"] == "human"
    assert results[-1]["result"]["draft"] is None


def test_empty_queue(tmp_path):

    result = run_next(
        db_path=tmp_path / "missing.db"
    )

    assert result is None


def test_unexpected_worker_failure(tmp_path, monkeypatch):

    db = tmp_path / "test.db"

    enqueue_email("E001", "C001", "Help", db)

    def failing_worker(*args, **kwargs):
        raise RuntimeError("Simulated failure")

    monkeypatch.setattr(
        "part1_customer_support.queue.prepare_response",
        failing_worker
    )

    result = run_next(db_path=db)

    assert result["result"]["route"] == "human"
    assert result["result"]["draft"] is None
    assert get_result("E001", db) == result["result"]