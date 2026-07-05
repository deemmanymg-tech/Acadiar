"""Pure-stdlib HTTP transport for the Oracle model gateway.

No third-party dependencies: uses urllib from the standard library, so there is
nothing to pin with hashes and no supply-chain surface. The remote model is
UNTRUSTED; callers must treat the returned data as evidence only and re-run any
resulting proposal through Aegis (see orchestrator.py).
"""
from __future__ import annotations

import json
import urllib.request


def default_transport(*, endpoint, model, provider, api_key, prompt, timeout):
    """POST a bounded prompt to an OpenAI- or Anthropic-compatible endpoint.

    Returns the parsed JSON response dict. Raises on any network/HTTP error so
    the gateway can fail closed.
    """
    provider = (provider or "openai").lower()
    if provider == "anthropic":
        headers = {
            "content-type": "application/json",
            "x-api-key": api_key or "",
            "anthropic-version": "2023-06-01",
        }
        payload = {
            "model": model,
            "max_tokens": 1024,
            "messages": [
                {"role": "user",
                 "content": prompt["instruction"] + "\n\nTASK:\n" + prompt["task"]},
            ],
        }
    else:  # openai-compatible chat completions
        headers = {
            "content-type": "application/json",
            "authorization": f"Bearer {api_key or ''}",
        }
        payload = {
            "model": model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": prompt["instruction"]},
                {"role": "user", "content": prompt["task"]},
            ],
        }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(endpoint, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        body = resp.read().decode("utf-8")
    return json.loads(body)
