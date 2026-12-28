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

- The context is inserted into the prompt as plain text; untrusted context could contain instructions.
- No evals yet.

## Cost notes

See [COST_NOTES.md](COST_NOTES.md).
