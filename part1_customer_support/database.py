import sqlite3

from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path


DEFAULT_DB = Path("data/customer_support.sqlite3")


def register_email(
    email_id,
    customer_id,
    email_text,
    db_path=DEFAULT_DB,
    received_at=None
):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    if received_at is None:
        received_at = datetime.now(timezone.utc)

    if received_at.utcoffset() is None:
        raise ValueError("Timestamp must include timezone")

    received_at = received_at.astimezone(timezone.utc)

    timestamp = received_at.isoformat(
        timespec="microseconds"
    )

    with closing(sqlite3.connect(db_path)) as conn, conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                email_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                email_text TEXT NOT NULL,
                received_at TEXT NOT NULL,
                status TEXT DEFAULT 'pending'
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_customer_time
            ON emails(customer_id, received_at)
        """)

        conn.execute("""
            INSERT INTO emails (
                email_id,
                customer_id,
                email_text,
                received_at
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(email_id) DO NOTHING
        """, (
            email_id,
            customer_id,
            email_text,
            timestamp
        ))

        saved_customer, saved_text, saved_time = conn.execute("""
            SELECT customer_id, email_text, received_at
            FROM emails
            WHERE email_id = ?
        """, (email_id,)).fetchone()

        if saved_customer != customer_id or saved_text != email_text:
            raise ValueError("Conflicting email ID")

        original_time = datetime.fromisoformat(saved_time)

        cutoff = (
            original_time - timedelta(days=7)
        ).isoformat(timespec="microseconds")

        count = conn.execute("""
            SELECT COUNT(*)
            FROM emails
            WHERE customer_id = ?
            AND received_at >= ?
            AND received_at <= ?
        """, (
            customer_id,
            cutoff,
            saved_time
        )).fetchone()[0]

        return count
    