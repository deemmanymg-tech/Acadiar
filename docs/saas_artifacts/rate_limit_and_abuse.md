# Rate Limit and Abuse Artifact

## rate_limit_policy
Per-tenant, per-operator, and per-route limits. Mutating and expensive replay routes have stricter budgets.

## abuse_detection
Detect repeated prompt-injection attempts, forged receipts, cross-tenant probing, and external-reach attempts.

## quota_enforcement
Quota exhaustion returns 429/403 with receipt and no protected action execution.

## safe_degradation
Under abuse or overload, ACADIAR degrades to read-only health/readiness and evidence export for authorized operators.
