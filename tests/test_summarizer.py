import pytest
import requests

from unittest.mock import Mock, MagicMock

from part2_website_summarizer.summarizer import (
    extract_main_text,
    split_content,
    validate_summary,
    summarize_text,
    summarize_website,
    SummarizationError
)

def test_extract_main_content():

    html = """
    <html>
        <nav>Home Contact About</nav>
        <main>
            <p>Artificial intelligence improves productivity.</p>
        </main>
        <footer>Copyright information</footer>
        <script>console.log('Advertisement');</script>
    </html>
    """

    result = extract_main_text(html)

    assert "Artificial intelligence" in result
    assert "Copyright information" not in result
    assert "Advertisement" not in result
    assert "Home Contact About" not in result


def test_chunking():

    content = " ".join(["word"] * 2500)

    chunks = split_content(content)

    assert len(chunks) == 3

    assert len(chunks[0].split()) == 1000
    assert len(chunks[1].split()) == 1000
    assert len(chunks[2].split()) == 500


def test_valid_summary():
    assert validate_summary("This is a summary.") is True


def test_empty_summary():
    assert validate_summary("") is False


def test_maximum_word_count():
    assert validate_summary("word " * 100) is True


def test_excessive_word_count():
    assert validate_summary("word " * 101) is False
    
    
def test_short_content():

    ai = Mock(return_value="A short summary.")

    result = summarize_text("Example content", ai)

    assert result == "A short summary."
    assert ai.call_count == 1


def test_long_content():

    ai = Mock(return_value="A short summary.")

    content = "word " * 2500

    result = summarize_text(content, ai)

    assert validate_summary(result)
    assert ai.call_count == 4


def test_summary_retry():

    ai = Mock(side_effect=[
        "word " * 101,
        "A valid summary."
    ])

    result = summarize_text("Example content", ai)

    assert result == "A valid summary."
    assert ai.call_count == 2


def test_retry_limit():

    ai = Mock(return_value="word " * 101)

    with pytest.raises(SummarizationError):
        summarize_text("Example content", ai)

    assert ai.call_count == 2


def test_ai_failure():

    ai = Mock(side_effect=TimeoutError())

    with pytest.raises(SummarizationError):
        summarize_text("Example content", ai)

    assert ai.call_count == 1


def test_empty_content():

    ai = Mock()

    with pytest.raises(SummarizationError):
        summarize_text("", ai)

    ai.assert_not_called()


def test_processing_budget():

    ai = Mock()

    with pytest.raises(SummarizationError):
        summarize_text("word " * 20001, ai)

    ai.assert_not_called()


def test_website_workflow(monkeypatch):

    response = MagicMock()

    response.__enter__.return_value = response

    response.headers = {
        "Content-Type": "text/html"
    }

    response.iter_content.return_value = [
        b"<nav>Menu</nav>"
        b"<main>Useful article content</main>"
    ]

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.requests.get",
        Mock(return_value=response)
    )

    ai = Mock(return_value="Useful summary.")

    result = summarize_website(
        "https://example.com", ai
    )

    assert result == "Useful summary."
    assert ai.call_count == 1

    prompt = ai.call_args.args[0]

    assert "Useful article content" in prompt
    assert "Menu" not in prompt


def test_website_timeout(monkeypatch):

    import requests

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.requests.get",
        Mock(side_effect=requests.Timeout())
    )

    ai = Mock()

    with pytest.raises(SummarizationError):
        summarize_website("https://example.com", ai)

    ai.assert_not_called()
    
def test_dynamic_website_fallback(monkeypatch):

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.fetch_html",
        Mock(return_value="<main>Loading...</main>")
    )

    browser = Mock(
        return_value="<main>Dynamic article content</main>"
    )

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.fetch_rendered_html",
        browser
    )

    ai = Mock(return_value="Dynamic article summary.")

    result = summarize_website(
        "https://example.com", ai
    )

    assert result == "Dynamic article summary."
    browser.assert_called_once()


def test_static_website_no_browser(monkeypatch):

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.fetch_html",
        Mock(return_value="<main>Normal article</main>")
    )

    browser = Mock()

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.fetch_rendered_html",
        browser
    )

    ai = Mock(return_value="Normal article summary.")

    summarize_website("https://example.com", ai)

    browser.assert_not_called()


def test_browser_failure(monkeypatch):

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.fetch_html",
        Mock(return_value="")
    )

    monkeypatch.setattr(
        "part2_website_summarizer.summarizer.fetch_rendered_html",
        Mock(side_effect=SummarizationError(
            "Browser rendering failed"
        ))
    )

    ai = Mock()

    with pytest.raises(SummarizationError):
        summarize_website("https://example.com", ai)

    ai.assert_not_called()