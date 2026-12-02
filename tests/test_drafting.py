import json

from unittest.mock import Mock

from part1_customer_support.drafting import prepare_response


def mock_ai(categories, *draft_responses, data_loss=False):

    classification = json.dumps({
        "categories": categories,
        "data_loss": data_loss,
        "service_outage": False,
        "security_breach": False,
        "risk_uncertain": False
    })

    return Mock(
        side_effect=[classification, *draft_responses]
    )


def test_normal_draft(tmp_path):

    ai = mock_ai(
        ["Technical"],
        json.dumps({
            "draft": "Use Forgot Password on the login page.",
            "source_ids": ["KB002"]
        })
    )

    result = prepare_response(
        "E001", "C001", "Reset my password",
        db_path=tmp_path / "test.db",
        ai=ai
    )

    assert result["draft_status"] == "ready_for_review"
    assert result["requires_human_review"] is True
    assert ai.call_count == 2


def test_critical_email_no_draft(tmp_path):

    ai = mock_ai(["Technical"], data_loss=True)

    result = prepare_response(
        "E001", "C001", "All my files disappeared",
        db_path=tmp_path / "test.db",
        ai=ai
    )

    assert result["route"] == "human"
    assert result["draft"] is None
    assert ai.call_count == 1


def test_refund_template(tmp_path):

    ai = mock_ai(["Billing"])

    result = prepare_response(
        "E001", "C001", "I want a refund",
        db_path=tmp_path / "test.db",
        ai=ai
    )

    assert result["draft_method"] == "approved_template"
    assert "14 days" in result["draft"]
    assert "not guaranteed" in result["draft"]
    assert ai.call_count == 1


def test_multiple_category_template(tmp_path):

    ai = mock_ai(["Technical", "Billing"])

    result = prepare_response(
        "E001", "C001", "Reset my password and give me a refund",
        db_path=tmp_path / "test.db",
        ai=ai
    )

    assert "14 days" in result["draft"]
    assert "Forgot Password" in result["draft"]
    assert ai.call_count == 1


def test_fake_citation(tmp_path):

    ai = mock_ai(
        ["Technical"],
        json.dumps({
            "draft": "Example response",
            "source_ids": ["FAKE001"]
        })
    )

    result = prepare_response(
        "E001", "C001", "Reset my password",
        db_path=tmp_path / "test.db",
        ai=ai
    )

    assert result["route"] == "human"
    assert result["draft"] is None


def test_drafting_failure(tmp_path):

    ai = mock_ai(
        ["Technical"],
        TimeoutError("Simulated timeout")
    )

    result = prepare_response(
        "E001", "C001", "Reset my password",
        db_path=tmp_path / "test.db",
        ai=ai
    )

    assert result["route"] == "human"
    assert result["draft"] is None


def test_missed_billing_category(tmp_path):

    ai = mock_ai(["Technical"])

    result = prepare_response(
        "E001", "C001", "Reset my password and issue a refund",
        db_path=tmp_path / "test.db",
        ai=ai
    )

    assert result["route"] == "human"
    assert result["draft"] is None
    assert ai.call_count == 1