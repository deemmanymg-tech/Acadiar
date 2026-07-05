# E08 Compliance Manifest

Commands:

```bash
python -m acadiar galactic --provision-e08
python -m acadiar galactic --generate-e08-manifest --target=staging
python scripts/audit_deployment.py --allow-mock
python -m acadiar mini-lab evolve --galactic-mode --verify-e08 --allow-mock-e08
```

Rollback drill report schema is available with:

```bash
python scripts/audit_deployment.py --schema
```

E08 requires health check, readiness check, deployment signature, and 100% passed rollback drill. Mock rehearsal cannot close public-production E08.
