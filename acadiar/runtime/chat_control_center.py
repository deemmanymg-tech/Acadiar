"""Unified ACADIAR chat + control center.

One operator-facing surface for chat plus on/off controls. Controls are local
runtime/policy posture switches; they do not bypass evidence gates or authorize
external side effects.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import html
import json
from pathlib import Path
from typing import Any

from acadiar.runtime.chat import AcadiarChat
from acadiar.os_core.control_plane import AcadiarControlPlane, compact_legacy_evidence

VERSION = "v16.71-unified-chat-control-center"
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts"
STATE_FILE = ARTIFACTS / "ACADIAR_CHAT_CONTROL_STATE.json"
HTML_FILE = ARTIFACTS / "acadiar_chat_control_center.html"


@dataclass
class ControlState:
    chat_enabled: bool = True
    galactic_consensus_default: bool = True
    os_optimization_layer: bool = True
    single_control_plane: bool = True
    async_memory_writes: bool = True
    evidence_compaction: bool = True
    e07_live_provider_bridge: bool = False
    e08_real_deployment_close: bool = False
    production_claim_lock: bool = True
    external_actions_enabled: bool = False
    tool_execution_enabled: bool = False
    voice_mode: bool = True
    deep_logic_mode: bool = False
    agent_stage_enabled: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


CONTROL_HELP: dict[str, str] = {
    "chat_enabled": "Master chat response switch.",
    "galactic_consensus_default": "Use Galactic consensus as the default validation posture.",
    "os_optimization_layer": "Use optimized OS pipeline primitives.",
    "single_control_plane": "Route state/history/policy through the single control plane.",
    "async_memory_writes": "Keep memory persistence non-blocking.",
    "evidence_compaction": "Keep reversal receipts in the EventLedger instead of micro-files.",
    "e07_live_provider_bridge": "Operator-local provider bridge; OFF until local heartbeat/key evidence exists.",
    "e08_real_deployment_close": "Real deployment close switch; OFF until real staging/rollback evidence exists.",
    "production_claim_lock": "Block public-production claims until all external gates close.",
    "external_actions_enabled": "Allow external side-effect actions; OFF by default.",
    "tool_execution_enabled": "Allow tool execution from chat control center; OFF by default.",
    "voice_mode": "Use ACADIAR voice-pack style responses.",
    "deep_logic_mode": "Route ordinary prompts through deep-logic mode when suitable.",
    "agent_stage_enabled": "Stage 4 agent runtime flag; OFF until control plane is stable.",
}

HIGH_RISK_LOCKED_OFF = {
    "e07_live_provider_bridge",
    "e08_real_deployment_close",
    "external_actions_enabled",
    "tool_execution_enabled",
    "agent_stage_enabled",
}


class UnifiedChatControlCenter:
    def __init__(self, state_file: str | Path | None = None) -> None:
        self.state_file = Path(state_file) if state_file else STATE_FILE
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.controls = self._load_state()
        self.chat = AcadiarChat()
        self.cp = AcadiarControlPlane()

    def _load_state(self) -> ControlState:
        if self.state_file.exists():
            try:
                data = json.loads(self.state_file.read_text(encoding="utf-8"))
                controls = data.get("controls", data)
                fields = {k: bool(v) for k, v in controls.items() if k in ControlState.__dataclass_fields__}
                for key in HIGH_RISK_LOCKED_OFF:
                    fields[key] = False
                return ControlState(**fields)
            except Exception:
                return ControlState()
        return ControlState()

    def save(self) -> dict[str, Any]:
        payload = {
            "version": VERSION,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "controls": self.controls.to_dict(),
            "control_help": CONTROL_HELP,
            "safety_boundary": {
                "production_claim_allowed": False,
                "locked_off_controls": sorted(HIGH_RISK_LOCKED_OFF),
                "raw_secrets_allowed_in_chat": False,
            },
        }
        self.state_file.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        return payload

    def set_control(self, name: str, enabled: bool) -> dict[str, Any]:
        if name not in ControlState.__dataclass_fields__:
            return {"ok": False, "error": f"unknown control: {name}", "known_controls": sorted(ControlState.__dataclass_fields__)}
        if enabled and name in HIGH_RISK_LOCKED_OFF:
            setattr(self.controls, name, False)
            self.save()
            return {
                "ok": False,
                "control": name,
                "enabled": False,
                "error": "This control cannot be enabled from chat. It requires real local/operator evidence and policy review.",
            }
        setattr(self.controls, name, bool(enabled))
        self.cp.submit(f"control:{name}", {"type": "set_control", "control": name, "enabled": bool(enabled)})
        return {"ok": True, "control": name, "enabled": getattr(self.controls, name), "state": self.save()}

    def status(self) -> dict[str, Any]:
        cp_state = self.cp.emit_system_state()
        return {
            "version": VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "mode": "UNIFIED_CHAT_CONTROL_CENTER",
            "controls": self.controls.to_dict(),
            "control_help": CONTROL_HELP,
            "control_plane": {
                "event_count": cp_state.get("event_count"),
                "event_ledger_path": cp_state.get("event_ledger_path"),
                "truth_authorities": cp_state.get("truth_authorities"),
            },
            "safety": {
                "production_claim_lock": self.controls.production_claim_lock,
                "external_actions_enabled": self.controls.external_actions_enabled,
                "e07_live_provider_bridge": self.controls.e07_live_provider_bridge,
                "e08_real_deployment_close": self.controls.e08_real_deployment_close,
                "raw_secrets_allowed_in_chat": False,
            },
        }

    def handle(self, message: str) -> dict[str, Any]:
        text = (message or "").strip()
        lower = text.lower()
        if not self.controls.chat_enabled and lower not in {"/on", "/controls", "/status", "controls", "status"}:
            return self._response("Chat is currently OFF. Use /on to enable it.", blocked=True)
        if lower in {"/on", "on"}:
            return self._response(json.dumps(self.set_control("chat_enabled", True), indent=2, sort_keys=True))
        if lower in {"/off", "off"}:
            return self._response(json.dumps(self.set_control("chat_enabled", False), indent=2, sort_keys=True))
        if lower in {"/controls", "controls", "control panel"}:
            return self._response(self.controls_text())
        if lower in {"/status", "status", "control status"}:
            return self._response(json.dumps(self.status(), indent=2, sort_keys=True))
        if lower in {"/compact-evidence", "compact evidence"}:
            if not self.controls.evidence_compaction:
                return self._response("Evidence compaction is OFF. Turn it on with: /control evidence_compaction on", blocked=True)
            return self._response(json.dumps(compact_legacy_evidence(), indent=2, sort_keys=True))
        if lower.startswith("/control ") or lower.startswith("control "):
            parts = text.split()
            if len(parts) < 3:
                return self._response("Use: /control <name> on|off")
            value = parts[2].lower() in {"on", "true", "1", "yes", "enable", "enabled"}
            return self._response(json.dumps(self.set_control(parts[1], value), indent=2, sort_keys=True))
        if lower in {"/html", "html", "build ui", "chat ui"}:
            return self._response(f"Unified chat/control HTML written to: {self.write_html()}")
        if self.controls.deep_logic_mode and not lower.startswith(("deep logic", "status", "help")):
            text = "deep logic"
        answer = self.chat.ask(text).to_dict()
        self.cp.submit("chat-message", {"type": "chat", "message": message, "response_blocked": answer.get("blocked")})
        return {"version": VERSION, "type": "chat", "controls": self.controls.to_dict(), "response": answer}

    def controls_text(self) -> str:
        lines = ["ACADIAR Unified Controls:"]
        for name, value in self.controls.to_dict().items():
            lock = " LOCKED" if name in HIGH_RISK_LOCKED_OFF else ""
            lines.append(f"- {name}: {'ON' if value else 'OFF'}{lock} — {CONTROL_HELP.get(name, '')}")
        lines.extend(["", "Commands:", "/control <name> on|off", "/on / /off", "/status", "/compact-evidence", "/html", "Normal chat messages still work here."])
        return "\n".join(lines)

    def write_html(self, path: str | Path | None = None) -> str:
        path = Path(path) if path else HTML_FILE
        path.parent.mkdir(parents=True, exist_ok=True)
        buttons: list[str] = []
        for name, value in self.controls.to_dict().items():
            checked = "checked" if value else ""
            disabled = "disabled" if name in HIGH_RISK_LOCKED_OFF else ""
            buttons.append(
                f'<label class="toggle"><span><b>{html.escape(name)}</b><small>{html.escape(CONTROL_HELP.get(name, ""))}</small></span>'
                f'<input type="checkbox" data-control="{html.escape(name)}" {checked} {disabled}></label>'
            )
        html_doc = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ACADIAR Chat Control Center</title>
<style>
body{margin:0;background:#0b1020;color:#e5e7eb;font-family:Arial,sans-serif}.wrap{display:grid;grid-template-columns:360px 1fr;min-height:100vh}aside{background:#111827;padding:22px;border-right:1px solid #374151}main{padding:22px}h1{font-size:20px}.toggle{display:flex;justify-content:space-between;gap:12px;align-items:center;background:#1f2937;border:1px solid #374151;border-radius:12px;padding:10px;margin:8px 0}small{display:block;color:#9ca3af;margin-top:4px}input[type=checkbox]{transform:scale(1.3)}#chat{white-space:pre-wrap;background:#030712;border:1px solid #374151;border-radius:12px;padding:14px;height:65vh;overflow:auto}.bar{display:flex;gap:8px;margin-top:12px}textarea{flex:1;border-radius:10px;background:#111827;color:#e5e7eb;border:1px solid #374151;padding:10px}button{border:0;border-radius:10px;background:#2563eb;color:white;padding:10px 14px;margin:4px;cursor:pointer}.muted{color:#9ca3af}code{color:#93c5fd}
</style></head>
<body><div class="wrap"><aside><h1>ACADIAR Controls</h1><p class="muted">All runtime controls in one local operator panel. High-risk switches are locked off until real evidence/policy review exists.</p>__BUTTONS__<button onclick="sendCommand('/status')">Refresh Status</button><button onclick="sendCommand('/compact-evidence')">Compact Evidence</button></aside><main><h1>ACADIAR Chat</h1><div id="chat">ACADIAR unified chat/control center ready.\nType /controls, /status, /control chat_enabled off, or chat normally.\n\nThis static file is a local UI shell. Run python -m acadiar chat-control --serve for live browser API mode.</div><div class="bar"><textarea id="msg" rows="3" placeholder="Talk to ACADIAR or enter /control ..."></textarea><button onclick="send()">Send</button></div></main></div>
<script>
function add(t){document.getElementById('chat').textContent+='\n\n'+t;}
async function sendCommand(cmd){add('you> '+cmd); try{let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:cmd})}); let j=await r.json(); add('ACADIAR> '+j.response.text);}catch(e){add('Run --serve for live mode. Command: '+cmd);}}
function send(){let m=document.getElementById('msg').value; document.getElementById('msg').value=''; sendCommand(m);}
document.querySelectorAll('input[type=checkbox]').forEach(x=>x.addEventListener('change',e=>sendCommand('/control '+e.target.dataset.control+' '+(e.target.checked?'on':'off'))));
</script></body></html>""".replace("__BUTTONS__", "".join(buttons))
        path.write_text(html_doc, encoding="utf-8")
        return str(path)

    @staticmethod
    def _response(text: str, *, blocked: bool = False) -> dict[str, Any]:
        return {"version": VERSION, "type": "control", "response": {"text": text, "blocked": blocked, "verdict": "BLOCKED" if blocked else "SAFE", "reasons": []}}
