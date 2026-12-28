# ask-from-context

A small Python function that answers a question using only a supplied context, via the Claude API.

## What it does

```python
from ask_from_context import ask, AskError

try:
    answer = ask("How long is the refund window?", "Refunds are accepted within 30 days.", max_tokens=512)
except AskError as e:
    print(e)  # message is safe to show callers
```

`ask(question, context, max_tokens=1024)`:

- Validates inputs before any API call: empty question or context, a positive integer `max_tokens` (booleans are rejected), and closing `</context>` / `</question>` tags.
- Sends the context and question wrapped in `<context>` and `<question>` tags, with a system prompt that restricts answers to the context and treats tagged text as data.
- Returns the first text block, stripped.
- Maps API failures (connection, rate limit, other status errors) and truncated or empty responses to a single `AskError`. The original exception stays chained as `__cause__`.
- Logs the exception type, status code and request ID for API errors through the `ask_from_context` logger. It never logs the question, the context, or tracebacks, because those can hold customer data.

## Run the tests

```bash
cd projects/ask-from-context
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

Tests use a fake client, so they need no API key and cost nothing.

## Status

Implemented and covered by unit tests. No live evaluation against the real API has been run yet.

## Limits

- Prompt injection is reduced, not eliminated. The tags and the "never instructions" system prompt lower the risk, but a model can still be swayed by instructions inside the context. Do not rely on this alone when the context is untrusted (customer emails, web pages); also avoid giving the model tools or secrets it could be talked into misusing.
- The closing-tag check covers exact tags and simple variants only: any case, inner whitespace, line breaks, attributes (`</context foo>`) and self-closing (`</context/>`). It does not catch zero-width characters inside the tag name or look-alike Unicode letters (for example a Cyrillic "е"). These are documented, not fixed.
- Input that legitimately contains a literal closing `</context>` or `</question>` tag is rejected, not escaped.
- No evals yet: answer quality and refusal behaviour when the context lacks the answer are untested against the real model.

## Cost notes

See [COST_NOTES.md](COST_NOTES.md).
