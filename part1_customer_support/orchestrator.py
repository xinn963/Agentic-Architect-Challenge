import logging
import sqlite3

from shared.ai_client import ask_ai

from part1_customer_support.database import (
    register_email,
    DEFAULT_DB
)
from part1_customer_support.classifier import (
    classify_and_route
)
from part1_customer_support.retrieval import (
    retrieve_knowledge,
    DEFAULT_KB
)

logger = logging.getLogger(__name__)


def process_email(
    email_id,
    customer_id,
    email_text,
    db_path=DEFAULT_DB,
    kb_path=DEFAULT_KB,
    ai=ask_ai
):

    # 1. Register email and calculate contact history
    try:
        count = register_email(
            email_id,
            customer_id,
            email_text,
            db_path
        )

    except (sqlite3.Error, OSError, ValueError):
        logger.warning("Customer history unavailable")

        return {
            "route": "human",
            "reasons": ["Customer history unavailable"],
            "contact_count": None,
            "categories": [],
            "sources": []
        }

    # 2. Classify email and enforce escalation rules
    result = classify_and_route(
        email_text,
        count,
        ai
    )

    result["contact_count"] = count
    result["sources"] = []

    # 3. Stop if human support is required
    if result["route"] == "human":
        return result

    # 4. Retrieve relevant company knowledge
    try:
        sources = retrieve_knowledge(
            email_text,
            result["categories"],
            kb_path
        )

    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        logger.warning("Knowledge retrieval failed")

        result["route"] = "human"
        result["reasons"].append(
            "Knowledge base unavailable or invalid"
        )

        return result

    # 5. Check knowledge coverage
    covered = {
        source["category"]
        for source in sources
    }

    missing = set(result["categories"]) - covered

    result["sources"] = sources

    if missing:
        result["route"] = "human"
        result["reasons"].append(
            "Insufficient knowledge for: "
            + ", ".join(sorted(missing))
        )

    return result