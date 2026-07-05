# Audit and Evidence Logs Artifact

## receipt_schema
Receipt fields: receipt_id, tenant_id, run_id, operator_id, route, decision, reasons, evidence_refs, timestamp, checksum.

## tamper_evidence
Receipts are hash-chained per tenant. Checksum mismatch triggers Evidence Reversal and blocks promotion/release claims.

## replay_path
Replay uses run_id and tenant namespace to rehydrate decisions and verify checksums.

## customer_audit_export
Authorized tenants can export their own receipts, telemetry, residual risks, and replay summaries. Cross-tenant export is denied.
