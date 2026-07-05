# E07 Vault Live-Loop

Commands:

```bash
python -m acadiar galactic --provision-e07
python -m acadiar.galactic.vault_inject
python -m acadiar mini-lab evolve --galactic-mode --verify-e07
```

Mock rehearsal:

```bash
python -m acadiar.galactic.vault_inject --mock
python -m acadiar mini-lab evolve --galactic-mode --verify-e07 --allow-mock-e07
```

Do not paste API keys into chat. Set `E07_PROVIDER_KEY` or `PROVIDER_API_KEY` in the local secure environment. Raw keys are never written to disk; only salted SHA-256 fingerprints are stored. Mock rehearsal cannot close E07.
