# Cost notes

## Pricing used

Checked on 2026-12-28 at https://platform.claude.com/docs/en/about-claude/pricing (the page shows no "last updated" date and points to https://claude.com/pricing as the most current source; recheck before relying on these figures).

| Model (as labelled on the page) | Input, USD per MTok | Output, USD per MTok |
|---|---|---|
| Claude Sonnet 5.5 (used by `ask()`) | 2 | 10 |
| Claude Haiku 5.5 (prompts up to 100k tokens) | 0.10 | 0.50 |

The page lists models by display name, not by API ID, so the mapping from "Claude Sonnet 5.5" to `claude-sonnet-5-5` is not confirmed by that page. Prompt caching and batch (50 percent discount) exist but are not used here.

## Runs

No live API runs have been recorded yet: the test suite uses a fake client, so it costs nothing. The row below is a calculation from the prices above, not a measurement.

| Run | Model | Input tokens | Output tokens | Approx. cost (USD) | Notes |
|---|---|---|---|---|---|
| Unit tests (`pytest`) | fake client | 0 | 0 | 0 | No network calls |
| Estimate: one typical call | claude-sonnet-5-5 | 1,000 (assumed) | 200 (assumed) | 0.004 | (1,000 x 2 + 200 x 10) / 1,000,000; assumptions, not measured |
| Estimate: worst-case output | claude-sonnet-5-5 | 1,000 (assumed) | 1,024 (default cap) | 0.012 | Output is bounded by `max_tokens`; replace with measured figures after the first real run |

Replace the estimate rows with measured token counts from `response.usage` once evals run.

## Cost controls used

- Output cap: `max_tokens` (default 1024) bounds output spend per call, and invalid values are rejected before any API call.
- Input validation runs before the API call, so empty or malformed input costs nothing.
- Client timeout of 30 seconds and 2 automatic retries (set in the module-level client).
- No per-run spend cap (`MAX_SPEND_USD`) is implemented.
- Model: the single model is `claude-sonnet-5-5`; there is no smaller-model development mode.
- No prompt caching or batching.
