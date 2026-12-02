import requests

from bs4 import BeautifulSoup
from shared.ai_client import ask_ai


def summarize_website(url):

    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    content = soup.get_text()

    summary = ask_ai(
        "Summarize this content in 100 words: " + content
    )

    return summary