# Billing and Entitlements Artifact

## plan_catalog
Plans: Core, Professional, Enterprise, Acquisition. Plan controls modules, seats, evidence retention, and support level.

## entitlement_checks
Every paid feature checks tenant plan before execution. Missing entitlement returns 403 without running the protected path.

## usage_metering
Usage dimensions: claim evaluations, receipts stored, replay requests, module activations, API calls, artifact exports.

## billing_failure_policy
Billing failure degrades to read-only evidence export and admin billing remediation. It never deletes evidence or bypasses receipts.
