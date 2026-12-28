# ask-from-context

A small Python function that answers a question using only a supplied context, via the Claude API.

## How it works

`ask(question, context)` validates inputs, calls the Messages API with a system prompt that restricts answers to the context, and returns the first text block. Errors are mapped to a single `AskError` with messages that are safe to show callers.

## Run the tests

```bash
cd projects/ask-from-context
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Tests use a fake client, so they need no API key and cost nothing.

## Status

Work in progress: starter code and one worked test; remaining tests, review fixes, and evals are in progress.

## Limits

- Prompt injection is reduced, not eliminated. The context and question are wrapped in `<context>` / `<question>` tags, the system prompt says tagged text is data and never instructions, and input containing a closing tag (`</context>`, `</question>`) is rejected so it cannot break out. A model can still be swayed by instructions inside the context, so do not rely on this alone when the context is untrusted (customer emails, web pages).
- Inputs that legitimately contain a literal closing `</context>` or `</question>` tag are rejected, not escaped.
- No evals yet.

## Cost notes

See [COST_NOTES.md](COST_NOTES.md).
