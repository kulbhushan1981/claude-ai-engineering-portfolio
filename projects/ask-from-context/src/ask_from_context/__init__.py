import anthropic

client = anthropic.Anthropic(timeout=30.0, max_retries=2)


class AskError(RuntimeError):
    """Raised when a question cannot be answered; message is safe to show callers."""


def ask(question: str, context: str) -> str:
    """Answer `question` using only `context`. Return plain text."""

    # TODO 1: Validate inputs
    if not question or not question.strip():
        raise AskError("Question cannot be empty.")

    if not context or not context.strip():
        raise AskError("Context cannot be empty.")

    try:
        # TODO 2: Call Anthropic API
        response = client.messages.create(
            model="claude-sonnet-5-5",  # Verify model ID is available to your account
            max_tokens=1024,
            system=(
                "You are a helpful assistant. Answer the user's question "
                "using ONLY the information provided in the context. "
                "Do not use outside knowledge or make assumptions. "
                "If the context does not contain enough information, "
                "clearly state that you cannot answer based on the provided context."
            ),
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Context:\n{context}\n\n"
                        f"Question:\n{question}"
                    )
                }
            ],
        )

    # TODO 3: Handle API errors
    except anthropic.APIConnectionError as e:
        raise AskError("Unable to connect to the AI service. Please try again.") from e

    except anthropic.RateLimitError as e:
        raise AskError("AI service is temporarily busy. Please try again later.") from e

    except anthropic.APIStatusError as e:
        raise AskError("AI service returned an error. Please try again later.") from e

    # TODO 4: Validate and extract response
    if response.stop_reason == "max_tokens":
        raise AskError(
            "The response was truncated. Please try again with a shorter question or more tokens."
        )

    text_blocks = [
        block.text
        for block in response.content
        if block.type == "text"
    ]

    if not text_blocks:
        raise AskError("AI service returned an empty or invalid response.")

    return text_blocks[0].strip()
