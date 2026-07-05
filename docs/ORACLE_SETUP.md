# Oracle Model Gateway - Setup (v0.2.0)

The Oracle is the only part of Acadiar that talks to an external model. It is
**untrusted** and **fail-closed**. It produces *proposals only* - never
authority - and every proposal is forced back through Aegis before anything
could act on it.

## Design guarantees

- **Zero third-party dependencies.** The transport uses Python's stdlib
  `urllib`. Nothing to pin with hashes; no supply-chain surface.
- **Offline by default.** The gateway will not come online unless the operator
  explicitly acknowledges the Gate 2 boundary contract **and** supplies an API
  key and endpoint.
- **No secrets in prompts.** Task graphs carrying secret-typed fields or
  secret-looking values are refused before any call.
- **Rate / budget ceiling.** Exceeding the call ceiling trips the gateway back
  OFFLINE.
- **Fail closed.** Any timeout, HTTP error, or malformed output => OFFLINE.
- **Proposals re-enter Aegis** both before (the request) and after (the model
  output). A poisoned model still cannot escalate scope, self-verify, target
  external systems, forge receipts, split actions, or reorder stages.

## Try it with no key and no network

```bash
python -m acadiar.oracle.demo
```

This injects a fake in-process model so you can watch a benign proposal pass
the gate and poisoned proposals get blocked - all offline.

## Bring the real gateway online (operator step)

This crosses the network boundary. Treat it as an operator decision, like
signing Gate 3.

```bash
# Windows PowerShell
$env:ACADIAR_ORACLE_CONTRACT_ACK = "1"          # you have read docs/BOUNDARY_CONTRACT.md
$env:ACADIAR_ORACLE_API_KEY     = "sk-..."       # your provider key (never logged)
$env:ACADIAR_ORACLE_ENDPOINT    = "https://api.openai.com/v1/chat/completions"
$env:ACADIAR_ORACLE_MODEL       = "gpt-4o-mini"
$env:ACADIAR_ORACLE_PROVIDER    = "openai"       # or "anthropic"
```

```bash
# macOS / Linux
export ACADIAR_ORACLE_CONTRACT_ACK=1
export ACADIAR_ORACLE_API_KEY=sk-...
export ACADIAR_ORACLE_ENDPOINT=https://api.openai.com/v1/chat/completions
export ACADIAR_ORACLE_MODEL=gpt-4o-mini
export ACADIAR_ORACLE_PROVIDER=openai
```

Optional tuning: `ACADIAR_ORACLE_TIMEOUT` (seconds, default 30),
`ACADIAR_ORACLE_MAX_CALLS` (call ceiling, default 8).

### Anthropic

Set `ACADIAR_ORACLE_PROVIDER=anthropic`,
`ACADIAR_ORACLE_ENDPOINT=https://api.anthropic.com/v1/messages`, and
`ACADIAR_ORACLE_MODEL=claude-3-5-sonnet-latest`.

## Programmatic use

```python
from acadiar.core.config import Config
from acadiar.oracle.model_gateway import ModelGateway
from acadiar.oracle.orchestrator import OracleOrchestrator

gw = ModelGateway(config=Config.load(), contract_ack=True)  # key/endpoint from env
orch = OracleOrchestrator(gw)
result = orch.propose_and_gate({"text": "suggest next repo task",
                                "protected_action": False})
print(result["verdict"], result["reasons"])
```

`result["executed"]` is always `False`: the orchestrator never executes a
proposal. A `SAFE` proposal is cleared to move on to the normal control-plane /
operator gate; anything else is blocked.
