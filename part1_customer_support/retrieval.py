import json

from pathlib import Path


DEFAULT_KB = Path(__file__).with_name(
    "knowledge_base.json"
)


def retrieve_knowledge(
    email_text,
    categories,
    kb_path=DEFAULT_KB
):
    with open(kb_path, encoding="utf-8") as file:
        documents = json.load(file)

    matches = []
    text = email_text.casefold()

    for document in documents:

        if document["category"] not in categories:
            continue

        if any(
            keyword.casefold() in text
            for keyword in document["keywords"]
        ):
            matches.append(document)

    return matches