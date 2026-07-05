# Data Retention and Export Artifact

## retention_policy
Default evidence retention is plan-bound. Security receipts are retained longer than ordinary telemetry.

## deletion_policy
Tenant deletion requests create deletion receipts and preserve legally/security-required audit records where applicable.

## export_format
Exports use JSONL for receipts, JSON for summaries, and CSV for billing/usage.

## backup_restore_test
Backup restore must prove evidence replay determinism and checksum preservation before deployment validation.
