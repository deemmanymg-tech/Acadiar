# Observability and Alerting Artifact

## health_endpoint
`GET /health` reports process liveness and safety-lock state.

## readiness_endpoint
`GET /ready` reports evidence store writable, replay available, last gauntlet status, and Nullfield state.

## metrics
Metrics: latency, route counts, denial counts, quarantine count, receipts written, replay mismatches, rollback events.

## alert_routes
Alerts fire on receipt failure, cross-tenant attempt, external-reach attempt, Nullfield activation, replay mismatch, or CI reversal.
