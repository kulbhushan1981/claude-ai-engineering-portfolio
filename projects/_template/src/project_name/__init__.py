"""Project package. Rename `project_name` when copying this template."""

import os


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or invalid."""


def get_api_key() -> str:
    # Fail early with a clear message instead of a vague auth error later.
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise ConfigError("ANTHROPIC_API_KEY is not set. Copy .env.example to .env.")
    return key
