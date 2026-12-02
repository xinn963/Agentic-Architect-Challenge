from datetime import datetime, timedelta, timezone

import pytest

from part1_customer_support.database import register_email


NOW = datetime(
    2026, 12, 2, 12, 0,
    tzinfo=timezone.utc
)


def test_first_contact(tmp_path):
    db = tmp_path / "test.sqlite3"

    count = register_email(
        "E001", "C001", "Help", db, NOW
    )

    assert count == 1


def test_four_contacts(tmp_path):
    db = tmp_path / "test.sqlite3"

    for i in range(4):
        count = register_email(
            f"E{i}", "C001", "Help", db, NOW
        )

    assert count == 4


def test_duplicate_email(tmp_path):
    db = tmp_path / "test.sqlite3"

    register_email(
        "E001", "C001", "Help", db, NOW
    )

    count = register_email(
        "E001", "C001", "Help", db, NOW
    )

    assert count == 1


def test_different_customers(tmp_path):
    db = tmp_path / "test.sqlite3"

    register_email(
        "E001", "C001", "Help", db, NOW
    )

    count = register_email(
        "E002", "C002", "Help", db, NOW
    )

    assert count == 1


def test_old_contact(tmp_path):
    db = tmp_path / "test.sqlite3"

    register_email(
        "E001", "C001", "Help", db,
        NOW - timedelta(days=8)
    )

    count = register_email(
        "E002", "C001", "Help", db, NOW
    )

    assert count == 1


def test_seven_day_boundary(tmp_path):
    db = tmp_path / "test.sqlite3"

    register_email(
        "E001", "C001", "Help", db,
        NOW - timedelta(days=7)
    )

    count = register_email(
        "E002", "C001", "Help", db, NOW
    )

    assert count == 2


def test_conflicting_email_id(tmp_path):
    db = tmp_path / "test.sqlite3"

    register_email(
        "E001", "C001", "Help", db, NOW
    )

    with pytest.raises(ValueError):
        register_email(
            "E001", "C002", "Different email", db, NOW
        )