"""Tests for ask(). No real API calls: the module-level client is replaced by a fake."""

from types import SimpleNamespace

import anthropic
import pytest

import ask_from_context as mod
from ask_from_context import AskError, ask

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

def test_empty_question_raises(fake_client):
    # Intent: reject bad input before any API call, so no money is spent on it.
    fake = fake_client(response=make_response())

    with pytest.raises(AskError):
        ask("   ", "Refunds are accepted within 30 days.")

    # Prove the API was never called.
    assert fake.messages.calls == []


def test_empty_context_raises(fake_client):
    # Intent: reject bad input before any API call, so no money is spent on it.
    fake = fake_client(response=make_response())

    with pytest.raises(AskError):
        ask("How long is the refund window?", "   ")

    # Prove the API was never called.
    assert fake.messages.calls == []


def test_truncated_response_raises(fake_client):
    # Intent: a cut-off answer can be silently wrong, so it must fail loudly rather than be returned.
    fake_client(response=make_response(text="The refund win", stop_reason="max_tokens"))

    with pytest.raises(AskError, match="truncated"):
        ask("How long is the refund window?", "Refunds are accepted within 30 days.")


def test_no_text_block_raises(fake_client):
    # Intent: a response with only non-text blocks (e.g. tool_use) has nothing to return.
    fake_client(response=make_response(block_type="tool_use"))

    with pytest.raises(AskError, match="empty or invalid"):
        ask("How long is the refund window?", "Refunds are accepted within 30 days.")


def test_rate_limit_becomes_ask_error(fake_client):
    # Intent: callers only handle AskError; SDK exceptions must not leak, and the cause stays chained.
    original = status_error(anthropic.RateLimitError, 429)
    fake_client(error=original)

    with pytest.raises(AskError, match="busy") as exc_info:
        ask("How long is the refund window?", "Refunds are accepted within 30 days.")

    assert exc_info.value.__cause__ is original


# ---- extra coverage: one test per except branch, block selection, request shape ----

def test_connection_error_becomes_ask_error(fake_client):
    # Intent: each except branch gets its own test, so a broken branch can't hide behind another.
    request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    original = anthropic.APIConnectionError(request=request)
    fake_client(error=original)

    with pytest.raises(AskError, match="connect") as exc_info:
        ask("How long is the refund window?", "Refunds are accepted within 30 days.")

    assert exc_info.value.__cause__ is original


def test_generic_status_error_becomes_ask_error(fake_client):
    # Intent: a 500 must hit the APIStatusError fallback, not the rate-limit message.
    original = status_error(anthropic.InternalServerError, 500)
    fake_client(error=original)

    with pytest.raises(AskError, match="returned an error") as exc_info:
        ask("How long is the refund window?", "Refunds are accepted within 30 days.")

    assert exc_info.value.__cause__ is original


def test_first_text_block_is_selected_after_non_text_block(fake_client):
    # Intent: a leading tool_use block must be skipped, not treated as the answer or as "no text".
    response = SimpleNamespace(
        stop_reason="end_turn",
        content=[
            SimpleNamespace(type="tool_use", id="t1", name="x", input={}),
            SimpleNamespace(type="text", text="  The refund window is 30 days.  "),
        ],
    )
    fake_client(response=response)

    result = ask("How long is the refund window?", "Refunds are accepted within 30 days.")

    assert result == "The refund window is 30 days."


def test_request_parameters_sent_to_api(fake_client):
    # Intent: pin the grounding prompt and limits so deleting "use only the context" fails a test.
    fake = fake_client(response=make_response())

    ask("How long is the refund window?", "Refunds are accepted within 30 days.")

    call = fake.messages.calls[0]
    assert call["model"] == "claude-sonnet-5-5"
    assert call["max_tokens"] == 1024
    assert "ONLY" in call["system"]
    assert "context" in call["system"]
    assert call["messages"][0]["role"] == "user"
    assert "How long is the refund window?" in call["messages"][0]["content"]


def test_first_of_multiple_text_blocks_is_returned(fake_client):
    # Intent: with several text blocks the contract is "first wins"; one block can't distinguish [0] from [-1].
    response = SimpleNamespace(
        stop_reason="end_turn",
        content=[
            SimpleNamespace(type="text", text="first answer"),
            SimpleNamespace(type="text", text="second answer"),
        ],
    )
    fake_client(response=response)

    assert ask("How long is the refund window?", "Refunds are accepted within 30 days.") == "first answer"
