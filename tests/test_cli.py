import json

from unittest.mock import Mock

from part1_customer_support.main import main


def test_cli_workflow(tmp_path, capsys):

    db = ["--db", str(tmp_path / "test.db")]

    ai = Mock(return_value=json.dumps({
        "categories": ["Billing"],
        "data_loss": False,
        "service_outage": False,
        "security_breach": False,
        "risk_uncertain": False
    }))

    assert main(db + [
        "submit",
        "E001",
        "C001",
        "I want a refund"
    ], ai=ai) == 0

    submitted = json.loads(capsys.readouterr().out)

    assert submitted["contact_count"] == 1

    assert main(db + ["work"], ai=ai) == 0

    processed = json.loads(capsys.readouterr().out)

    assert processed["email_id"] == "E001"
    assert processed["result"]["draft_method"] == "approved_template"

    assert main(db + [
        "result", "E001"
    ], ai=ai) == 0

    saved = json.loads(capsys.readouterr().out)

    assert saved == processed["result"]
    assert ai.call_count == 1


def test_empty_queue(tmp_path, capsys):

    ai = Mock()

    assert main([
        "--db", str(tmp_path / "missing.db"),
        "work"
    ], ai=ai) == 0

    assert json.loads(capsys.readouterr().out) is None
    ai.assert_not_called()