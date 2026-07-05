# ACADIAR Program-Vicinity Voice

ACADIAR now has an AI system voice that can detect programs in its local software vicinity.

## What it scans

- local running process **names only**;
- common executables available on PATH;
- ACADIAR package modules.

## What it does not scan

- no network reconnaissance;
- no credential extraction;
- no command-argument harvesting;
- no private file content scanning;
- no covert monitoring;
- no persistence.

## Commands

```bash
python -m acadiar program-vicinity
python -m acadiar system-voice --voice-only
python -m acadiar chat "program vicinity"
python -m acadiar chat "ai system voice scan"
```

## Scenario usage

- ACADIAR says what local tools are available before planning a task.
- ACADIAR detects its own modules and runtime surroundings.
- ACADIAR gives a voice summary of software environment readiness.
- ACADIAR blocks the scan from turning into surveillance or hacking.
