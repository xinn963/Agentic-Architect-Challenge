import json
import logging
import sqlite3

from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from shared.ai_client import ask_ai

from part1_customer_support.database import (
    register_email,
    DEFAULT_DB
)
from part1_customer_support.retrieval import DEFAULT_KB
from part1_customer_support.drafting import prepare_response

logger = logging.getLogger(__name__)


def enqueue_email(
    email_id,
    customer_id,
    email_text,
    db_path=DEFAULT_DB,
    received_at=None
):
    return register_email(
        email_id,
        customer_id,
        email_text,
        db_path,
        received_at
    )


def run_next(
    db_path=DEFAULT_DB,
    kb_path=DEFAULT_KB,
    ai=ask_ai
):

    if not Path(db_path).exists():
        return None

    # Claim one pending email
    with closing(sqlite3.connect(db_path)) as conn, conn:

        conn.execute("BEGIN IMMEDIATE")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS processing_results (
                email_id TEXT PRIMARY KEY,
                result_json TEXT NOT NULL,
                completed_at TEXT NOT NULL
            )
        """)

        job = conn.execute("""
            SELECT email_id, customer_id, email_text
            FROM emails
            WHERE status = 'pending'
            ORDER BY received_at, email_id
            LIMIT 1
        """).fetchone()

        if job is None:
            return None

        email_id, customer_id, email_text = job

        conn.execute("""
            UPDATE emails
            SET status = 'processing'
            WHERE email_id = ?
        """, (email_id,))

    logger.info("Processing email %s", email_id)

    # Perform processing outside the database transaction
    try:

        result = prepare_response(
            email_id,
            customer_id,
            email_text,
            db_path=db_path,
            kb_path=kb_path,
            ai=ai
        )

    except Exception as error:

        logger.error(
            "Processing failed: %s",
            type(error).__name__
        )

        result = {
            "route": "human",
            "reasons": ["Unexpected processing failure"],
            "draft": None,
            "draft_status": "blocked",
            "requires_human_review": True
        }

    # Save the outcome and update status together
    with closing(sqlite3.connect(db_path)) as conn, conn:

        conn.execute("""
            INSERT INTO processing_results (
                email_id,
                result_json,
                completed_at
            )
            VALUES (?, ?, ?)
        """, (
            email_id,
            json.dumps(result),
            datetime.now(timezone.utc).isoformat()
        ))

        conn.execute("""
            UPDATE emails
            SET status = 'completed'
            WHERE email_id = ?
        """, (email_id,))

    logger.info(
        "Email %s completed: %s",
        email_id,
        result["route"]
    )

    return {
        "email_id": email_id,
        "result": result
    }


def get_result(email_id, db_path=DEFAULT_DB):

    if not Path(db_path).exists():
        return None

    with closing(sqlite3.connect(db_path)) as conn:

        exists = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'processing_results'
        """).fetchone()

        if not exists:
            return None

        row = conn.execute("""
            SELECT result_json
            FROM processing_results
            WHERE email_id = ?
        """, (email_id,)).fetchone()

    return json.loads(row[0]) if row else None