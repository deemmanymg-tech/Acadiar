# Identity and Access Artifact

## auth_provider
SaaS surface expects external IdP/OIDC or signed operator tokens. Local builds use offline operator-token fixtures only.

## operator_roles
Roles: viewer, operator, security_reviewer, billing_admin, owner. Protected actions require operator or owner plus signed approval.

## token_expiry
Tokens are expiring and non-permanent. Expired, missing, or malformed tokens map to 428/403 and write denial receipts.

## least_privilege_matrix
Read-only audit routes cannot mutate. Promotion, reversal, external adapter, and tenant-admin actions require explicit role gates.
