# ACADIAR Unified Chat Control Center

Version: v16.71-unified-chat-control-center

One interface for ACADIAR chat plus on/off controls.

## Commands

```bash
python -m acadiar chat-control
python -m acadiar chat-control /controls
python -m acadiar chat-control /control deep_logic_mode on
python -m acadiar chat-control --html
python -m acadiar chat-control --serve --port 8765
```

Open local browser UI:

```plain text
http://127.0.0.1:8765/ui
```

High-risk controls remain locked off from chat alone: E07 live provider bridge, E08 real deployment close, external actions, tool execution, and Stage 4 agents.
