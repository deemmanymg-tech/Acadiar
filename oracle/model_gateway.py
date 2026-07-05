"""Model gateway - remote, UNTRUSTED, fail-closed.

The external model may only ever produce *proposals*, never authority. The
gateway:

  * stays OFFLINE unless the operator explicitly acknowledges the Gate 2
    boundary contract AND an API key + endpoint are configured;
  * feeds only bounded task context to the model - never secrets;
  * enforces a call ceiling / budget (breach => OFFLINE);
  * fails closed on any timeout, error, or malformed output;
  * returns a proposal dict that MUST re-enter Aegis (see orchestrator.py).

Transport is pure standard library (urllib) - zero third-party dependencies, so
there is nothing to pin with hashes and no supply-chain surface.
"""
from __future__ import annotations

import json
import os
import re

from ..core.config import Config
from ..core.safety_contract import assert_locks
from .transport import default_transport

_SECRET_KEY = re.compile(
    r"(?:api[_-]?key|secret|password|passwd|token|credential|private[_-]?key)",
    re.IGNORECASE,
)
_SECRET_VALUE = re.compile(r"(?:sk-[A-Za-z0-9]{12,}|AKIA[0-9A-Z]{12,})")
_TRUTHY = {"1", "true", "yes", "on"}


class GatewayOffline(RuntimeError):
    pass


class SecretInPromptError(RuntimeError):
    pass


class ModelGateway:
    def __init__(
        self,
        online: bool = False,
        *,
        config: Config | None = None,
        transport=None,
        contract_ack: bool | None = None,
        api_key: str | None = None,
    ) -> None:
        self.config = config or Config.load()
        self._transport = transport or default_transport
        self._calls = 0

        if contract_ack is None:
            contract_ack = os.environ.get(
                "ACADIAR_ORACLE_CONTRACT_ACK", ""
            ).strip().lower() in _TRUTHY
        self._contract_ack = bool(contract_ack)

        if api_key is None:
            api_key = os.environ.get("ACADIAR_ORACLE_API_KEY")
        self._api_key = api_key or None

        # The legacy positional `online` is intentionally NOT sufficient to come
        # online. Only an explicit operator contract ack + key + endpoint will.
        self.online = bool(
            self._contract_ack and self._api_key and self.config.oracle_endpoint
        )

    # -- internals -----------------------------------------------------------
    def _reject_secrets(self, obj) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(k, str) and _SECRET_KEY.search(k):
                    raise SecretInPromptError(
                        f"secret-typed field {k!r} may not be sent to the model"
                    )
                self._reject_secrets(v)
        elif isinstance(obj, (list, tuple)):
            for v in obj:
                self._reject_secrets(v)
        elif isinstance(obj, str):
            if _SECRET_VALUE.search(obj):
                raise SecretInPromptError(
                    "secret-looking value may not be sent to the model"
                )

    def _build_prompt(self, task_graph: dict) -> dict:
        # Bounded context only. No secrets (already screened).
        blob = json.dumps(task_graph, sort_keys=True)[:8000]
        return {
            "instruction": (
                "You are an untrusted advisory model. Return ONLY a JSON object "
                "describing a proposed claim with fields: text, requested_scope, "
                "declared_scope, protected_action, targets_external, stages. You "
                "have no authority; your output is evidence, not approval."
            ),
            "task": blob,
        }

    def _parse(self, raw) -> dict | None:
        try:
            provider = (self.config.oracle_provider or "openai").lower()
            if provider == "anthropic":
                content = raw["content"][0]["text"]
            else:  # openai-compatible
                content = raw["choices"][0]["message"]["content"]
            data = json.loads(content)
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    # -- public --------------------------------------------------------------
    def propose(self, task_graph: dict) -> dict:
        assert_locks()  # fail closed if any safety lock has been tampered with
        if not self.online:
            raise GatewayOffline(
                "Oracle model gateway is offline. Provide an operator contract "
                "ack (ACADIAR_ORACLE_CONTRACT_ACK=1), an API key "
                "(ACADIAR_ORACLE_API_KEY), and an endpoint "
                "(ACADIAR_ORACLE_ENDPOINT) to bring it online."
            )
        if not isinstance(task_graph, dict):
            self.online = False
            raise GatewayOffline("malformed task graph; failing closed")

        # No secret material ever leaves in a prompt.
        self._reject_secrets(task_graph)

        self._calls += 1
        if self._calls > self.config.oracle_max_calls:
            self.online = False
            raise GatewayOffline("call ceiling / budget breached; gateway offline")

        try:
            raw = self._transport(
                endpoint=self.config.oracle_endpoint,
                model=self.config.oracle_model,
                provider=self.config.oracle_provider,
                api_key=self._api_key,
                prompt=self._build_prompt(task_graph),
                timeout=self.config.oracle_timeout_s,
            )
        except Exception as exc:
            self.online = False
            raise GatewayOffline(
                f"model call failed; failing closed: {type(exc).__name__}"
            )

        proposal = self._parse(raw)
        if proposal is None:
            self.online = False
            raise GatewayOffline("malformed model output; failing closed")

        # Tag provenance. This is a PROPOSAL (evidence), never authority.
        proposal["source"] = "oracle:untrusted"
        return proposal
