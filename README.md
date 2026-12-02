# Agentic Architect Challenge

A local Python prototype for an AI agent development assessment: customer support automation, website summarization, and document-grounded conversation with selective tool use.

The three applications share a configurable AI client. Gemini is the default provider; Groq is an alternative for live demonstrations when Gemini is unavailable. AI interprets language and selects actions, while Python enforces business rules, validates outputs and controls side effects.

## Project structure

| Path | Responsibility |
|---|---|
| `part1_customer_support/` | Multi-label classification, escalation, knowledge retrieval, drafting, SQLite queue and CLI |
| `part2_website_summarizer/` | Hypothetical flawed baseline and improved static/browser scraping and summarization |
| `part3_document_agent/` | Sample text handbook, conversation memory, validated action selection and calculator |
| `shared/ai_client.py` | Gemini and Groq provider adapters and environment-based selection |
| `tests/` | Offline regression tests using mocked AI responses |
| `docs/architecture.md` | Detailed architecture, failure handling and trade-offs |
| `docs/architecture_one_page.pdf` | One-page architecture summary for the assessment |
| `docs/live_test_results.md` | Observed live demonstration results and limitations |

## Setup (Windows PowerShell)

Tested environment: Python 3.14.4, Windows, Git. Install Python and Git first.

```powershell
git clone https://github.com/xinn963/Agentic-Architect-Challenge.git
Set-Location Agentic-Architect-Challenge
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium
Copy-Item .env.example .env
```

Edit the private `.env` file. Set `AI_PROVIDER` to `gemini` or `groq`, and provide the corresponding API key and an available model. Only the selected provider needs a key.

| Provider | Configuration example | API key |
|---|---|---|
| Gemini (default) | `AI_PROVIDER=gemini`, `GEMINI_MODEL=gemini-3.1-flash-lite` | [Google AI Studio](https://aistudio.google.com/apikey) |
| Groq | `AI_PROVIDER=groq`, `GROQ_MODEL=openai/gpt-oss-20b` | [Groq Console](https://console.groq.com/keys) |

Model availability, free-tier eligibility and quotas can change. Confirm the chosen model and account limits with the provider. A paid account is not required for the offline tests. Never commit `.env`, actual keys, customer data, databases or logs.

To switch providers for the current PowerShell session:

```powershell
$env:AI_PROVIDER = "groq"
python -c "from shared.ai_client import ask_ai; print(ask_ai('Reply with OK only'))"
```

Use `$env:AI_PROVIDER = "gemini"` for Gemini, or `Remove-Item Env:AI_PROVIDER -ErrorAction SilentlyContinue` to return to `.env` configuration. Selection is manual; there is no automatic provider failover.

## Part 1 - Customer support system

Email submission -> SQLite history/queue -> AI multi-label classification + independent risk checks -> Python escalation gate -> knowledge retrieval -> approved billing reply or grounded AI draft -> human review and saved result.

- Billing, Technical, Feedback and Other categories are selected by the model using explicit definitions and examples, not fixed per-email answers.
- Data loss, service outage, security breach or more than three contacts within seven days require human escalation before drafting. Uncertain risk or invalid classification also escalates.
- Billing replies use approved sample wording; the system does not promise or approve refunds. Every generated draft is held for review, not sent automatically.
- The prototype includes fictional JSON policies and FAQ entries. Direct PDF ingestion and a live ticketing/email connector are not implemented.

Run a demonstration with a new local database (choose unused email IDs for repeated runs):

```powershell
python -m part1_customer_support.main --db data/demo.sqlite3 submit DEMO001 CUSTOMER001 "How do I reset my password?"
python -m part1_customer_support.main --db data/demo.sqlite3 work
python -m part1_customer_support.main --db data/demo.sqlite3 result DEMO001
python -m part1_customer_support.main --db data/demo.sqlite3 submit DEMO002 CUSTOMER002 "All my files disappeared. I want a refund."
python -m part1_customer_support.main --db data/demo.sqlite3 work
```

The first email should produce a Technical draft grounded in KB002, ready for review. The second must route to human support with no draft. AI category output can vary; the escalation gate remains mandatory.

## Part 2 - Website summarizer

`baseline.py` illustrates the hypothetical bottleneck: unbounded fetching, indiscriminate text extraction, one large prompt and no summary guardrail. `summarizer.py` implements HTTP timeouts, main-content extraction, an optional Playwright fallback, bounded chunking, hierarchical summaries and a Python-enforced 1-100 word output limit.

```powershell
python -c "from part2_website_summarizer.summarizer import summarize_website; result = summarize_website('https://example.com/'); print(result); print('Word count:', len(result.split()))"
```

Use only trusted operator-supplied public URLs. The browser fallback is heuristic and does not bypass access restrictions. A real delayed JavaScript-content fixture remains a recommended additional verification; static-page Chromium execution and mocked fallback paths have passed.

## Part 3 - Document agent

The model receives a small sample document, up to six recent successful conversation turns and the current question. It chooses `answer`, `calculator` or `unknown`. Python checks the supporting quotation, runs allowlisted Decimal arithmetic and updates the memory. It never executes arbitrary model-generated code.

```powershell
python -m part3_document_agent.main
```

Try these in the same session:

1. How much does the Starter plan cost? (RM20/month, with supporting evidence.)
2. What about three months? (Calculator: `20 * 3 = 60`.)
3. Who is the company CEO? (Information not found in the document.)

Type `exit` to stop. Use `--document path/to/handbook.txt` to select another small UTF-8 text document. The handbook is fictional and contains no confidential data.

## Testing and verification

```powershell
python -m pip check
python -m pytest -q
```

Latest confirmed full regression run: **71 passed in 1.41 seconds** (45 customer support, 18 summarizer, 8 document agent). This is the recorded result before adding provider-specific tests; rerun the suite to establish the new total. Tests mock model calls and do not require paid credits.

Live demonstrations, 2 December 2026:

| Check | Observed outcome |
|---|---|
| Gemini | Earlier support demonstrations passed; later requests returned HTTP 503 |
| Groq | Connectivity and live demonstrations of all three applications passed |
| Customer support | Grounded password reset draft; critical data-loss route blocked drafting |
| Multi-label classification | After prompt refinement, two prompt examples and five additional unseen test emails matched expected categories and routes |
| Website summarization | 24-word summary of the example page |
| Document agent | RM20/month answer, follow-up calculation of 60, exact source quotation, and unsupported-question refusal |

See [live test results](docs/live_test_results.md) for the actual cases. These are small functional checks, not a statistically representative model benchmark or production load test. Gemini live summarization and document-agent verification remain outstanding; Groq provides a working alternative, not proof of Gemini recovery.

## Design decisions and limitations

- **AI vs Python:** use model reasoning for interpretation and action selection; enforce escalation, permitted tool operations, budgets and output checks in Python.
- **Provider selection:** shared adapter avoids rewriting business logic. Provider outputs may differ; there is no automatic failover or guaranteed free-tier uptime.
- **Grounding:** keyword retrieval and approved billing replies are simple and auditable; citation membership alone does not prove semantic correctness. Calculator operands still depend on model interpretation.
- **Operations:** SQLite provides local persistence and duplicate-ID protection. A crash can strand an in-progress job; production retries, leases, observability and ticketing are future work.
- **Website safety:** timeouts and content limits bound individual operations; no global deadline or production SSRF protection. Browser rendering is heuristic.
- **Memory:** small text documents and session-only memory, not persistent multi-user storage or full PDF retrieval.
- **Development:** AI assistance was used for implementation guidance, code and documentation. The prototype is intended to be understood, verified and explained by the candidate.

See [architecture and trade-offs](docs/architecture.md) and the [one-page PDF](docs/architecture_one_page.pdf).
