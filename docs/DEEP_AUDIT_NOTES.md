# Acadiar Deep Audit Notes

## Scope

The deep audit pass reviews every source, test, documentation, metadata, and deployment file that is not generated cache, Git metadata, or transient runtime evidence.

## Research inputs

The bottleneck analysis was guided by public security and agent-governance themes:

- OWASP Agentic Skills Top 10: agent risk lives in the behavior/skill layer, not just model/tool transport.
- OWASP AI Agent Security Cheat Sheet: agent systems need minimized attack surface, tool controls, and security boundaries.
- NIST AI Risk Management Framework: govern, map, measure, and manage risk.
- Microsoft/NIST-style agent governance guidance: map agent surface, measure agentic risk, manage with monitoring and guardrails.
- Agent observability guidance: conventional success codes can hide policy failures, so runtime decision observability is essential.

## Fundamental bottleneck

The biggest value bottleneck is no longer local prototype maturity. It is real-world proof:

```text
hosted CI + independent audit + signed releases + production adapters + customer validation + live observability
```

## Breakthrough implemented in this pass

1. Added full-repo audit inventory.
2. Added explicit list of files improved vs. reviewed with no direct change.
3. Upgraded prompt-injection handling from keyword list to severity classifier.
4. Upgraded Oracle planner/critic/verifier from thin stubs to structured primitives.
5. Upgraded telemetry from raw append-only list to timestamped runtime decision events.
6. Upgraded adversarial gauntlet from one fixture to severity-aware fixture suite.
7. Added bottleneck breakthrough plan as executable runtime output.

## Files improved directly

- `acadiar/aegis/prompt_injection.py`
- `acadiar/oracle/planner.py`
- `acadiar/oracle/critic.py`
- `acadiar/oracle/verifier.py`
- `acadiar/runtime/telemetry.py`
- `acadiar/gauntlet/adversarial.py`
- `acadiar/runtime/deep_audit.py`
- `acadiar/runtime/deep_audit_cli.py`
- `tests/test_deep_audit.py`

## Files not directly changed

All other files were inventoried and kept when one of these was true:

- Already serving its current role.
- Covered by higher-level maturity hardening.
- Generated or metadata-like file.
- Test file already covered the relevant behavior.
- Better improved by adding cross-cutting audit/maturity infrastructure than by local edits.

The runtime deep audit report provides the comprehensive per-file list.

## Remaining real-world bottlenecks

- Independent security review.
- Hosted CI run outside sandbox.
- Signed release artifacts.
- Production external adapters.
- Customer discovery and pricing validation.
- Durable evidence store.
- Real operator identity integration.
