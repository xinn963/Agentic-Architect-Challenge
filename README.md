# Agentic Architect Challenge

## Project Overview

A modular AI-powered system developed using Python and Google Gemini API to demonstrate agentic reasoning, reliable automation, tool selection and operational resilience.

## Part 1 — Customer Support System

- Multi-label email classification.
- Mandatory human escalation for critical incidents.
- Automatic seven-day customer contact tracking.
- Knowledge-based response drafting.
- Refund policy safeguards.
- Persistent message queue and duplicate-processing protection.
- SQLite storage and operational logging.

## Part 2 — Website Summarizer

- HTTP timeout and error handling.
- Main content extraction using BeautifulSoup.
- Playwright fallback for JavaScript-rendered websites.
- Chunk-based hierarchical summarization.
- Maximum 100-word summary validation.
- Bounded retries and processing limits.

## Part 3 — Document Agent

- Document-grounded question answering.
- Short-term conversation memory.
- Selective calculator tool execution.
- Supporting evidence validation.
- Handling unsupported questions and AI failures.

## Technology Stack

Python, Google Gemini API, SQLite, Requests, BeautifulSoup, Playwright, Pytest and Git.

## Local Installation

1. Clone the repository.
2. Create a Python virtual environment.
3. Activate the virtual environment.
4. Install dependencies using requirements.txt.
5. Install Playwright Chromium.
6. Copy .env.example to .env.
7. Configure a Gemini API key and an available model.

Never commit the private .env file.

## Testing

Run the automated test suite using `python -m pytest -v`.

The latest verified test results:

| Component | Passed |
|---|---:|
| Customer Support System | 45 |
| Website Summarizer | 18 |
| Document Agent | 8 |
| Total | 71 |

Automated tests use simulated AI responses to minimize API usage.

## Running the Applications

**Customer Support System**

`python -m part1_customer_support.main --help`

**Website Summarizer**

`python -c "from part2_website_summarizer.summarizer import summarize_website; print(summarize_website('https://example.com/'))"`

**Document Agent**

`python -m part3_document_agent.main`

## Known Limitations

- The customer support system uses fictional policies and simulated email input.
- Knowledge retrieval uses keyword matching rather than semantic embeddings.
- Human escalation and approval are represented as workflow states rather than integrated ticketing services.
- Interrupted queue jobs may require manual recovery.
- The document agent supports small text documents and session-based memory.
- Live customer support demonstrations succeeded. Live summarization and document agent verification remain outstanding due to Gemini HTTP 503 availability errors.
- Automated test success does not guarantee real-world AI accuracy.

## Design Principles

- Separate AI reasoning from deterministic business rules.
- Validate AI-generated outputs before accepting them.
- Escalate uncertain or unsupported cases.
- Minimize unnecessary API calls.
- Maintain modular, testable and auditable components.