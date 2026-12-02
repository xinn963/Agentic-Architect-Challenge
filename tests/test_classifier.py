import json

from part1_customer_support.classifier import (
    classify_and_route
)


def mock_response(**changes):
    result = {
        "categories": ["Technical"],
        "data_loss": False,
        "service_outage": False,
        "security_breach": False,
        "risk_uncertain": False
    }

    result.update(changes)

    return json.dumps(result)


def test_normal_email():
    result = classify_and_route(
        "How do I reset my password?",
        1,
        ai=lambda prompt: mock_response()
    )

    assert result["route"] == "ai_processing"


def test_data_loss():
    result = classify_and_route(
        "All my saved projects disappeared.",
        1,
        ai=lambda prompt: mock_response(data_loss=True)
    )

    assert result["route"] == "human"
    assert "Data loss" in result["reasons"]


def test_multiple_categories():
    result = classify_and_route(
        "My files disappeared and I want a refund.",
        1,
        ai=lambda prompt: mock_response(
            categories=["Technical", "Billing"],
            data_loss=True
        )
    )

    assert result["categories"] == ["Technical", "Billing"]
    assert result["route"] == "human"


def test_invalid_json():
    result = classify_and_route(
        "Test email",
        1,
        ai=lambda prompt: "Invalid response"
    )

    assert result["classification_status"] == "failed"
    assert result["route"] == "human"


def test_invalid_boolean():
    result = classify_and_route(
        "Test email",
        1,
        ai=lambda prompt: mock_response(
            data_loss="false"
        )
    )

    assert result["route"] == "human"


def test_api_failure():

    def failing_ai(prompt):
        raise TimeoutError("Simulated API timeout")

    result = classify_and_route(
        "Test email",
        1,
        ai=failing_ai
    )

    assert result["route"] == "human"


def test_repeat_customer():
    result = classify_and_route(
        "Please help me reset my password.",
        4,
        ai=lambda prompt: mock_response()
    )

    assert result["route"] == "human"