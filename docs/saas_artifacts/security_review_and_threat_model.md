# Security Review and Threat Model Artifact

## threat_model
Threats: tenant isolation bypass, prompt injection, model authority confusion, forged receipts, external reach, billing abuse.

## security_review
Internal review covers Aegis gates, Source-Law Compiler, Nullfield, receipt chain, operator gates, and SaaS routes.

## known_risks
Known risks: no independent third-party SaaS penetration test yet, no live deployment telemetry yet, no external lab reproduction yet.

## mitigations
Mitigations: deny-by-default gates, no production-ready claim, external evidence gates, manual operator approval, reversible release path.
