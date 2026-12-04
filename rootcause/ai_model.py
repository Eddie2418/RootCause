"""A small client for the optional AI step.

It talks to any chat completions endpoint that follows the common
`/chat/completions` format, so the tool is not tied to one provider. It uses
only the standard library.

Set three environment variables before using `--ai`:

    AI_API_URL   the full chat completions URL of your provider
    AI_API_KEY   your key
    AI_MODEL     the model name
"""

from __future__ import annotations

import json
import os
import urllib.request


class AIConfigError(RuntimeError):
    """Raised when the environment variables for the AI step are missing."""


def from_environment():
    """Build an `ask(prompt) -> reply` function from environment variables."""
    missing = [name for name in ("AI_API_URL", "AI_API_KEY", "AI_MODEL") if not os.environ.get(name)]
    if missing:
        raise AIConfigError("Set " + ", ".join(missing) + " to use --ai.")
    url, key, model = (os.environ[name] for name in ("AI_API_URL", "AI_API_KEY", "AI_MODEL"))

    def ask(prompt: str) -> str:
        body = json.dumps(
            {
                "model": model,
                "max_tokens": 50,
                "messages": [{"role": "user", "content": prompt}],
            }
        ).encode()
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
        return payload["choices"][0]["message"]["content"]

    return ask
