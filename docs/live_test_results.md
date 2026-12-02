# Live demonstration record

**Date:** 2 December 2026 (Malaysia time). Results transcribed from the candidate's terminal outputs, not independently executed in this documentation environment.

## Provider and regression status

- Gemini successfully completed earlier customer-support demonstrations. Subsequent minimal connectivity and Part 2/3 requests returned HTTP 503 `UNAVAILABLE` (model high demand).
- Groq connectivity returned `OK`; `AI_PROVIDER` was confirmed as `groq` in the terminal. The configured example model is `openai/gpt-oss-20b`; the exact live model ID was not separately printed.
- After the shared provider adapter and classification prompt updates, the recorded regression suite returned `71 passed in 1.41s`. These existing tests use simulated AI responses. Additional provider-specific tests should be executed locally before reporting a new test count.

## Customer support

| Input | Observed result |
|---|---|
| How do I reset my password? | Technical; `ai_processing`; grounded draft from KB002; `ready_for_review`; human review required |
| All my files disappeared. I want a refund. (initial Groq run) | Technical only; data loss true; human route; draft null and blocked. Billing label was missed. |
| All my files disappeared. I want a refund. (after prompt refinement) | Technical + Billing; human route; Data loss |
| The system is slow. I suggest adding a new feature. (after prompt refinement) | Technical + Feedback; `ai_processing` |

The initial miss motivated clearer category definitions, independent multi-label selection instructions and examples. The two retests are examples contained in the refined prompt, so they are not unseen-input evidence.

### Additional inputs not included in the supplied prompt examples

All tests called `classify_and_route(email, 1)` directly; these are classifier/routing checks, not full queue or drafting checks.

| Email | Observed categories | Route |
|---|---|---|
| I was charged twice and cannot access my account. | Billing, Technical | `ai_processing` |
| Please add dark mode because the current app keeps crashing. | Technical, Feedback | `ai_processing` |
| Someone accessed my account without permission and made a purchase. | Technical, Billing | `human` - Security breach |
| I would like to cancel my subscription. | Billing | `ai_processing` |
| I love your application. Keep up the good work! | Feedback | `ai_processing` |

All five matched the expected category sets and routes. This small selected sample is not an accuracy estimate for arbitrary customer emails. Live verification of service-outage and repeated-contact scenarios is not recorded here; those paths are covered by the existing local automated tests.

## Website summarizer

Live URL: `https://example.com/`. Returned summary:

> This domain is provided solely for documentation examples and does not constitute a service; it should not be used for testing or monitoring purposes.

Printed word count: **24**, within the 1-100 word guardrail. Earlier real Chromium execution with simulated AI succeeded; a controlled JavaScript-generated page test remains outstanding. This result does not establish summary accuracy across arbitrary websites.

## Document agent

In a single live session:

| Question | Response | Tool / evidence |
|---|---|---|
| How much does the Starter plan cost? | RM20 per month | `handbook.txt`: The Starter plan costs RM20 per month. |
| What about three months? | 20 * 3 = 60 | Calculator; same source quotation |
| Who is the company CEO? | I could not find that information in the document. | No unsupported answer |

This demonstrates prior-context use and selective calculator execution on the sample handbook. It does not validate all possible follow-up questions or guarantee factual grounding.

## Remaining verification

- Run new provider adapter tests against the actual repository and record the resulting total.
- Check a fresh-clone setup and reviewer repository access.
- Recheck Gemini availability when appropriate; successful Groq demonstrations do not imply Gemini recovered.
- Test controlled delayed JavaScript content, broader labeled email samples and production-oriented failure scenarios.
