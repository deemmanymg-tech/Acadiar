# ACADIAR Transformer

ACADIAR now includes a tiny decoder-only transformer scaffold:

- character tokenizer;
- token embeddings;
- positional embeddings;
- causal self-attention;
- residual connections;
- layer normalization;
- MLP feed-forward block;
- LM head;
- save/load;
- generation CLI.

Commands:

```bash
python -m acadiar transformer --build --json
python -m acadiar transformer --status --json
python -m acadiar transformer "ACADIAR"
python -m acadiar chat "transformer"
python -m acadiar chat "transformer generate: ACADIAR"
```

Truth boundary:

```plain text
Transformer architecture: yes
Frontier trained model: no
External validation claim: no
Production claim: no
```
