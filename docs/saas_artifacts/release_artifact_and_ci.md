# Release Artifact and CI Artifact

## ci_run
Required checks: unit tests, release harness, compileall, maturity/SaaS audit, no unauthorized external action.

## signed_artifact
Release artifact must be checksummed and signed by an authorized operator or release key.

## checksum
Checksums cover source tree, manifest, docs, tests, and packaged zip.

## changelog
Every release records version, gate changes, safety impact, rollback route, and residual risks.

## version
v16.30-saas-artifacts.
