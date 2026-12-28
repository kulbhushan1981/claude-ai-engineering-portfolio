"""Tests for ask(). No real API calls: the module-level client is replaced by a fake."""

from types import SimpleNamespace

import anthropic  # noqa: F401  (used by the rate-limit test you will write)
import pytest

import ask_from_context as mod
from ask_from_context import AskError, ask  # noqa: F401  (AskError used by your tests)

# Intent: the SDK's HTTP library changed names across versions (httpx, then httpx2),
# so import whichever is installed instead of pinning a transitive dependency.
try:
    import httpx2 as httpx
except ImportError:  # older SDKs
    import httpx


# ---- helpers (provided) -------------------------------------------------

def make_response(text="42", stop_reason="end_turn", block_type="text"):
    # Intent: mimic only the fields ask() reads, so tests stay independent of SDK internals.
    block = SimpleNamespace(type=block_type, text=text)
    return SimpleNamespace(stop_reason=stop_reason, content=[block])


class FakeMessages:
    def __init__(self, response=None, error=None):
        self.response, self.error = response, error
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)  # lets tests assert what we sent to the API
        if self.error:
            raise self.error
        return self.response


@pytest.fixture
def fake_client(monkeypatch):
    def install(response=None, error=None):
        fake = SimpleNamespace(messages=FakeMessages(response, error))
        monkeypatch.setattr(mod, "client", fake)
        return fake

    return install


def status_error(cls, code):
    # Intent: SDK status errors need a real httpx response object to be constructed.
    request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    return cls("boom", response=httpx.Response(code, request=request), body=None)


# ---- worked example (provided) ------------------------------------------

def test_normal_answer_is_returned_stripped(fake_client):
    fake = fake_client(response=make_response(text="  The refund window is 30 days.  "))

    result = ask("How long is the refund window?", "Refunds are accepted within 30 days.")

    assert result == "The refund window is 30 days."
    # The context must actually reach the model, or "use only the context" is meaningless.
    sent = fake.messages.calls[0]["messages"][0]["content"]
    assert "Refunds are accepted within 30 days." in sent


# ---- YOUR TURN: replace each skip with a real test ------------------------

@pytest.mark.skip(reason="TODO: empty or whitespace-only question raises AskError")
def test_empty_question_raises():
    ...


@pytest.mark.skip(reason="TODO: empty or whitespace-only context raises AskError")
def test_empty_context_raises():
    ...


@pytest.mark.skip(reason="TODO: stop_reason 'max_tokens' raises AskError")
def test_truncated_response_raises():
    ...


@pytest.mark.skip(reason="TODO: response with no text block raises AskError")
def test_no_text_block_raises():
    ...


@pytest.mark.skip(reason="TODO: RateLimitError becomes AskError (use status_error(anthropic.RateLimitError, 429))")
def test_rate_limit_becomes_ask_error():
    ...
