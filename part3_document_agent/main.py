import argparse

from part3_document_agent.agent import (
    DocumentAgent,
    AgentError,
    DEFAULT_DOCUMENT
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--document",
        default=str(DEFAULT_DOCUMENT)
    )

    args = parser.parse_args()

    try:
        agent = DocumentAgent(args.document)

    except (OSError, AgentError) as error:
        print(f"Unable to load document: {error}")
        return

    print("Document Agent")
    print("Type 'exit' to quit.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ("exit", "quit"):
            break

        if not question:
            continue

        try:

            result = agent.ask(question)

            print("Agent:", result["answer"])

            if result["tool_used"]:
                print("Tool:", result["tool_used"])

            if result["source"]:
                print("Source:", result["source"])
                print("Evidence:", result["evidence"])

        except AgentError as error:

            print("Error:", error)


if __name__ == "__main__":
    main()