import json

from part1_customer_support.orchestrator import (
    process_email
)


def mock_ai(*categories, data_loss=False):

    return lambda prompt: json.dumps({
        "categories": list(categories),
        "data_loss": data_loss,
        "service_outage": False,
        "security_breach": False,
        "risk_uncertain": False
    })


def test_normal_email(tmp_path):

    result = process_email(
        "E001", "C001",
        "How do I reset my password?",
        db_path=tmp_path / "test.db",
        ai=mock_ai("Technical")
    )

    assert result["route"] == "ai_processing"
    assert result["contact_count"] == 1
    assert result["sources"][0]["id"] == "KB002"


def test_multiple_categories(tmp_path):

    result = process_email(
        "E001", "C001",
        "I need a password reset and a refund.",
        db_path=tmp_path / "test.db",
        ai=mock_ai("Technical", "Billing")
    )

    assert result["route"] == "ai_processing"
    assert len(result["sources"]) == 2


def test_critical_email(tmp_path):

    result = process_email(
        "E001", "C001",
        "All my files disappeared.",
        db_path=tmp_path / "test.db",
        kb_path=tmp_path / "missing.json",
        ai=mock_ai("Technical", data_loss=True)
    )

    assert result["route"] == "human"
    assert result["sources"] == []
    assert result["reasons"] == ["Data loss"]


def test_repeat_customer(tmp_path):

    db = tmp_path / "test.db"

    for i in range(4):
        result = process_email(
            f"E{i}", "C001",
            "Help me reset my password.",
            db_path=db,
            ai=mock_ai("Technical")
        )

    assert result["contact_count"] == 4
    assert result["route"] == "human"
    assert result["sources"] == []


def test_missing_knowledge_base(tmp_path):

    result = process_email(
        "E001", "C001",
        "I want a refund.",
        db_path=tmp_path / "test.db",
        kb_path=tmp_path / "missing.json",
        ai=mock_ai("Billing")
    )

    assert result["route"] == "human"


def test_insufficient_knowledge(tmp_path):

    result = process_email(
        "E001", "C001",
        "I cannot change my profile picture.",
        db_path=tmp_path / "test.db",
        ai=mock_ai("Technical")
    )

    assert result["route"] == "human"
    assert result["sources"] == []


def test_database_failure(tmp_path):

    db = tmp_path / "test.db"

    process_email(
        "E001", "C001",
        "Reset password",
        db_path=db,
        ai=mock_ai("Technical")
    )

    def forbidden_ai(prompt):
        raise AssertionError("AI must not be called")

    result = process_email(
        "E001", "C002",
        "Different customer email",
        db_path=db,
        ai=forbidden_ai
    )

    assert result["route"] == "human"
    assert result["contact_count"] is None