# ACADIAR Single Control Plane Refactor

Version: v16.70-single-control-plane

This refactor makes runtime state, history, checkpoints, retrieval, and policy enforcement flow through one control plane.

## Truth authorities

```plain text
ACADIAR CONTROL PLANE
├── Execution Graph = only runtime state authority
├── Event Ledger = only historical truth authority
├── Snapshot System = only checkpoint/recovery authority
├── Memory Graph = only retrieval authority
└── Policy Engine = only enforcement authority
```

JSON reports, pipeline receipts, system-state files, and human-readable indexes are now treated as derived views.

## Evidence compaction

Legacy `.evidence/reversals/reversal_*.json` micro-files are compacted into:

```plain text
.evidence/event_ledger/events.jsonl
.evidence/archives/legacy_reversals_*.zip
.evidence/reversals/COMPACTED_REVERSAL_LEDGER_INDEX.json
```

New reversal receipts append to the ledger and return the ledger path for backwards compatibility.

## Commands

```bash
python -m acadiar os-core --control-plane-state
python -m acadiar os-core --compact-evidence
```
