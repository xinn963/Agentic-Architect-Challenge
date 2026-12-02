import argparse
import json
import logging
import sqlite3

from pathlib import Path

from shared.ai_client import ask_ai
from part1_customer_support.queue import (
    enqueue_email,
    run_next,
    get_result
)


def main(argv=None, ai=ask_ai):

    parser = argparse.ArgumentParser(
        description="Agentic Customer Support System"
    )

    parser.add_argument(
        "--db",
        type=Path,
        default=Path("data/support_cli.sqlite3")
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    submit = commands.add_parser("submit")
    submit.add_argument("email_id")
    submit.add_argument("customer_id")
    submit.add_argument("email_text")

    commands.add_parser("work")

    result = commands.add_parser("result")
    result.add_argument("email_id")

    args = parser.parse_args(argv)

    try:

        if args.command == "submit":

            count = enqueue_email(
                args.email_id,
                args.customer_id,
                args.email_text,
                db_path=args.db
            )

            output = {
                "email_id": args.email_id,
                "registered": True,
                "contact_count": count
            }

        elif args.command == "work":

            output = run_next(
                db_path=args.db,
                ai=ai
            )

        else:

            output = get_result(
                args.email_id,
                db_path=args.db
            )

        print(json.dumps(output, indent=2))

        return 0

    except (sqlite3.Error, OSError, ValueError) as error:

        logging.error(
            "Operation failed: %s",
            type(error).__name__
        )

        return 1


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )

    raise SystemExit(main())