# Tenant Isolation Artifact

## tenant_id_model
Every request carries `tenant_id`, `operator_id`, and `workspace_scope`. Tenant ID is immutable for the request lifecycle and is included in every receipt.

## data_partitioning
Tenant data is partitioned by tenant-prefixed evidence paths and database namespaces. Cross-tenant reads require explicit deny-by-default checks.

## cross_tenant_tests
Negative tests assert tenant A cannot read, replay, export, mutate, or enumerate tenant B evidence.

## isolation_boundary
Tenant boundary sits above Oracle, Aegis, Mnemos, and SaaS APIs. Boundary violation triggers DENY + receipt + Nullfield containment candidate.
