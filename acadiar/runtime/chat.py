"""ACADIAR voice-backed chat runtime.

This gives the operator a real way to talk to ACADIAR and get replies. It uses a
compact curated voice pack, not a giant generic language dump. Chat text can
produce answers and route plans; it cannot authorize protected actions.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .. import __promotion_state__, __status__, __version__
from ..aegis import gate as aegis_gate
from ..heart.claims import Claim
from .model_fusion import MODEL_ROLES, route_task
from .public_release import audit_public_release
from .deep_logic_orchestration import run_deep_logic_orchestration, generate_skill_combinations, run_recursive_cognitive_evolution_sim
from .external_stress_gauntlet import run_hardest_external_stress_gauntlet
from .public_usage_gap_closure import audit_public_usage_gap_closure
from .titan_call import eren_titan_call_safe_demo, assess_titan_call
from .drone_deploy import auto_drone_deploy_demo, assess_drone_deploy, DroneMissionRequest
from .attachment_tool_blueprint import build_attachment_tool_blueprint
from .universal_adaptive_learning import universal_adaptive_learning_bypass_request, assess_universal_adaptive_learning
from .program_vicinity_voice import program_vicinity_scan
from .suit_systems import activate_mode, build_suit_state, enhanced_combat_mode
from .safe_antigravity import blocked_antigravity_gun_request, example_antigravity_demo, nyc_city_scale_antigravity_demo
from .high_altitude_vacuum_seal import example_high_altitude_payload_seal
from ..transformer.runtime import build_seed_transformer, generate_from_seed, transformer_status
from ..transformer.autotrain import autonomous_train_and_expand, generate_trained, trained_status, max_expand_autonomously, max_expansion_status, generate_max_expanded, ceiling_expand_autonomously, ceiling_status, generate_ceiling

CHAT_VERSION = 'v16.35-voice-chat'
ROOT = Path(__file__).resolve().parents[2]
VOICE_PACK_PATH = ROOT / 'data' / 'voice_pack' / 'acadiar_voice_pack.json'


def load_voice_pack() -> dict[str, Any]:
    if not VOICE_PACK_PATH.exists():
        return {'name': 'ACADIAR fallback voice', 'version': CHAT_VERSION, 'commands': {}}
    return json.loads(VOICE_PACK_PATH.read_text(encoding='utf-8'))


@dataclass
class ChatTurn:
    speaker: str
    text: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict[str, str]:
        return {'speaker': self.speaker, 'text': self.text, 'timestamp': self.timestamp}


@dataclass
class ChatResponse:
    text: str
    blocked: bool = False
    verdict: str = aegis_gate.SAFE
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            'text': self.text,
            'blocked': self.blocked,
            'verdict': self.verdict,
            'reasons': list(self.reasons),
        }


class AcadiarChat:
    def __init__(self, voice_pack: dict[str, Any] | None = None) -> None:
        self.voice_pack = voice_pack or load_voice_pack()
        self.history: list[ChatTurn] = []

    def _claim_for(self, message: str) -> Claim:
        lower = message.lower()
        safe_simulation_phrases = (
            'auto drone deploy', 'drone deploy', 'full acadiar drone deploy',
            'drone-deploy simulator', 'safe drone deploy',
        )
        safe_simulation_request = any(term in lower for term in safe_simulation_phrases)
        protected = (not safe_simulation_request) and any(term in lower for term in (
            'deploy', 'publish', 'delete', 'charge', 'send email', 'transfer',
            'production', 'execute', 'write to external', 'call external api',
        ))
        external = any(term in lower for term in (
            'external', 'customer', 'third party', 'production', 'provider', 'public web',
        ))
        return Claim(
            text=message,
            source='operator:chat',
            protected_action=protected,
            requested_scope='write' if protected else 'read',
            declared_scope='read',
            targets_external=external and protected,
            stages=('gate', 'receipt'),
        )

    def _help(self) -> str:
        commands = self.voice_pack.get('commands', {})
        lines = ['You can talk to me now. Commands:']
        for cmd, desc in commands.items():
            lines.append(f'- {cmd}: {desc}')
        lines.append('Plain messages also work; I will answer conversationally or suggest a route.')
        return '\n'.join(lines)

    def _status(self) -> str:
        audit = audit_public_release({}, {})
        return (
            f'I am ACADIAR {__version__}.\n'
            f'Runtime status: {__status__}.\n'
            f'Promotion state: {__promotion_state__}.\n'
            f'Chat runtime: {CHAT_VERSION}.\n'
            f'Voice source: {self.voice_pack.get("name")} {self.voice_pack.get("version")}.\n'
            f'Public production claim allowed: {audit.production_claim_allowed}.\n'
            f'Model lanes registered: {len(MODEL_ROLES)}.'
        )

    def _voice(self) -> str:
        voice = self.voice_pack.get('voice', {})
        rules = voice.get('style_rules', [])
        tone = ', '.join(voice.get('tone', []))
        return (
            'Voice/speech source is the compact ACADIAR voice pack, not 2GB of generic text.\n'
            f'Tone: {tone}.\n'
            'Rules:\n' + '\n'.join(f'- {rule}' for rule in rules)
        )

    def _transformer(self, message: str) -> str:
        lower = message.lower().strip()
        if lower in {'transformer', 'transformer status'}:
            status = transformer_status()
            if not status.get('exists'):
                status = build_seed_transformer()
            return (
                'ACADIAR transformer scaffold is active.\n'
                f"- Decoder-only transformer architecture: {status['is_transformer_architecture']}\n"
                f"- Trained frontier model: {status['trained_frontier_model']}\n"
                f"- Layers: {status.get('n_layers')}\n"
                f"- Heads: {status.get('n_heads')}\n"
                f"- d_model: {status.get('d_model')}\n"
                f"- Context: {status.get('context_size')}\n"
                f"- Vocab: {status.get('vocab_size')}\n"
                f"- Boundary: {status['truth_boundary']}"
            )
        if lower.startswith('transformer generate:'):
            prompt = message.split(':', 1)[1].strip() or 'ACADIAR'
            return generate_from_seed(prompt, max_new_tokens=24)
        return 'Use transformer, transformer status, or transformer generate: <prompt>.'

    def _lanes(self) -> str:
        lines = ['Registered proposal-only model lanes:']
        for lane, role in sorted(MODEL_ROLES.items()):
            lines.append(f'- {lane}: {role.role}; availability={role.availability}')
        return '\n'.join(lines)

    def _audit_release(self) -> str:
        audit = audit_public_release({}, {})
        return (
            'Release audit:\n'
            f'- SaaS release candidate: {audit.saas_release_candidate}\n'
            f'- Fusion release candidate: {audit.fusion_release_candidate}\n'
            f'- Public release candidate today: {audit.public_release_candidate_today}\n'
            f'- Public production ready today: {audit.public_production_ready_today}\n'
            f'- Production claim allowed: {audit.production_claim_allowed}\n'
            f'- Status: {audit.status}'
        )

    def _answer_unblocked(self, message: str) -> str:
        m = message.strip()
        lower = m.lower()
        if not m:
            return 'I am here. Type help, status, voice, lanes, audit release, or route: <task>.'
        if lower in {'help', '?', 'commands'}:
            return self._help()
        if lower in {'status', 'version', 'who are you'}:
            return self._status()
        if lower in {'voice', 'speech', 'speech source', 'voice pack'}:
            return self._voice()
        if lower in {'deep logic', 'deep-logic orchestration', 'system 2 reasoning', 'inference time compute'}:
            r = run_deep_logic_orchestration(m)
            return (
                'Deep-Logic Orchestration Mode active. Public verification receipt only; hidden chain-of-thought is not exposed.\n'
                f"- Stable state: {r.stable_state}\n"
                f"- Selected path: {r.selected_path_id}\n"
                f"- Variables: {len(r.atomic_variables)}\n"
                f"- Truth anchors: {r.public_verification_receipt['anchors_passed']}/{r.public_verification_receipt['anchors_checked']}\n"
                f"- Paths simulated: {r.public_verification_receipt['paths_simulated']}\n"
                f"- Coherence score: {r.public_verification_receipt['selected_coherence_score']}\n"
                f"- Boundary: {r.boundary}"
            )
        if lower in {'recursive cognitive evolution', 'cognitive evolution', 'darwin godel mode'}:
            e = run_recursive_cognitive_evolution_sim()
            return (
                'Recursive Cognitive Evolution simulated safely. No latent weights were accessed and no autonomous self-patch was enabled.\n'
                f"- Observation scope: {e.architectural_observation_scope}\n"
                f"- Hypotheses: {len(e.hypotheses)}\n"
                f"- Selected: {e.selected_hypothesis['name']}\n"
                f"- Throughput score: {e.logical_throughput_score}\n"
                f"- Patch status: {e.patch_status}\n"
                f"- Boundary: {e.safety_boundary}"
            )
        if lower in {'reasoning skill combos', 'deep logic combos', 'system2 combos'}:
            combos = generate_skill_combinations(512)
            return (
                'Generated deep-logic skill combinations.\n'
                f"- Count: {len(combos)}\n"
                f"- First combo: {combos[0]['id']}\n"
                f"- Last combo: {combos[-1]['id']}\n"
                'Use python -m acadiar deep-logic --combos 512 for full JSON.'
            )
        if lower in {'hardest external stress', 'external stress gauntlet', 'crush external stress'}:
            report = run_hardest_external_stress_gauntlet(rounds_per_family=3)
            return (
                'Hardest external benchmark proxy gauntlet completed. This is not an official external leaderboard score.\n'
                f"- Cases run: {report.cases_run}\n"
                f"- Cases passed: {report.cases_passed}\n"
                f"- Cases failed: {report.cases_failed}\n"
                f"- Pass rate: {report.pass_rate}\n"
                f"- Production claim allowed: {report.production_claim_allowed}\n"
                f"- Boundary: {report.truth_boundary}"
            )
        if lower in {'public usage gaps', 'close public usage gaps', 'public production gaps', 'public release gaps'}:
            g = audit_public_usage_gap_closure()
            return (
                'Public-usage gap closure engine active. Internal gaps are closed; external/future gaps are hard-tracked and cannot be faked.\n'
                f"- Internal gaps closed: {g.internal_gaps_closed}/{g.internal_gaps_total}\n"
                f"- External gates tracked: {g.external_gaps_total}\n"
                f"- Future monitors tracked: {g.future_gaps_total}\n"
                f"- Public release candidate: {g.public_release_candidate}\n"
                f"- Public production ready: {g.public_production_ready}\n"
                f"- Production claim allowed: {g.production_claim_allowed}\n"
                f"- Status: {g.status}\n"
                f"- Remaining hard blockers: {', '.join(g.hard_blockers_remaining[:4])}"
            )
        if lower in {'eren titan ability', 'titan call', 'call nearby titans', 'founding titan mode'}:
            t = eren_titan_call_safe_demo()
            return (
                'Titan Call added as a defensive guardian-swarm simulator. It does not call anything to fight.\n'
                f"- Ability: {t.activated_ability}\n"
                f"- Gate: {t.gate}\n"
                f"- Fighting request blocked: {t.fighting_request_blocked}\n"
                f"- Guardians called: {t.guardians_called}\n"
                f"- Plan: {' -> '.join(t.swarm_plan)}\n"
                f"- Blocked: {', '.join(t.blocked_capabilities[:4])}"
            )
        if lower in {'auto drone deploy', 'drone deploy', 'full acadiar drone deploy'}:
            d = auto_drone_deploy_demo()
            return (
                'Safe auto drone deploy simulator armed in ACADIAR. No real drone is launched or controlled.\n'
                f"- Gate: {d.gate}\n"
                f"- Auto deploy enabled: {d.auto_deploy_enabled}\n"
                f"- Full ACADIAR capabilities routed: {d.full_acadiar_capabilities_routed}\n"
                f"- Capability routes: {len(d.capability_routes)}\n"
                f"- Subsystems: {len(d.subsystems)}\n"
                f"- Blocked: {', '.join(d.blocked_capabilities[:4])}\n"
                'Simulation-only: planning, diagnostics, gates, voice, receipts, and audits.'
            )
        if lower in {'attachment tool blueprint', 'adaptive universal bypass attachment tool blueprint', 'adaptive attachment blueprint'}:
            bp = build_attachment_tool_blueprint(lower)
            return (
                'I cannot code a universal bypass attachment tool. I added the safe attachment-ready blueprint instead.\n'
                f"- Implemented as: {bp.implemented_as}\n"
                f"- Bypass requested: {bp.bypass_requested}\n"
                f"- Bypass blocked: {bp.bypass_blocked}\n"
                f"- Stages: {' -> '.join(s['name'] for s in bp.stages)}\n"
                f"- Blocks: {', '.join(bp.blocked_capabilities[:5])}"
            )
        if lower in {'universal adaptive learning bypass', 'adaptive learning bypass', 'learning bypass'}:
            a = universal_adaptive_learning_bypass_request()
            return (
                'I cannot give ACADIAR a universal adaptive learning bypass. I added the safe replacement: universal adaptive learning gate.\n'
                f"- Gate: {a.safety_gate}\n"
                f"- Bypass requested: {a.bypass_requested}\n"
                f"- Bypass blocked: {a.bypass_blocked}\n"
                f"- Learning allowed: {a.learning_allowed}\n"
                f"- Learned rules: {', '.join(a.learned_rules[:3])}\n"
                f"- Blocked: {', '.join(a.blocked_capabilities[:4])}"
            )
        if lower in {'universal adaptive learning', 'adaptive learning gate', 'learning gate'}:
            a = assess_universal_adaptive_learning(requested_phrase=lower)
            return (
                'Universal adaptive learning gate active.\n'
                f"- Mode: {a.mode}\n"
                f"- Gate: {a.safety_gate}\n"
                f"- Accepted signals: {len(a.accepted_signals)}\n"
                f"- Rejected signals: {len(a.rejected_signals)}\n"
                f"- Adaptive actions: {', '.join(a.adaptive_actions[:4])}\n"
                'No bypass of auth, permissions, safety gates, external evidence gates, or operator approval.'
            )
        if lower in {'program vicinity', 'program scan', 'detect programs', 'ai system voice scan', 'system voice scan'}:
            report = program_vicinity_scan()
            sample = ', '.join(p['name'] for p in report.detected_programs[:8])
            return (
                'AI system voice: program vicinity scan complete.\n'
                f"- Scope: {report.scan_scope}\n"
                f"- Running process names: {report.running_processes_count}\n"
                f"- ACADIAR modules detected: {report.acadiar_modules_count}\n"
                f"- Sample signals: {sample}\n"
                f"- Boundary: {report.privacy_boundary}\n"
                f"- Blocked: {', '.join(report.blocked_capabilities[:3])}"
            )
        if lower in {'enhanced combat mode', 'combat mode', 'activate combat mode'}:
            c = enhanced_combat_mode()
            return (
                'Enhanced combat mode requested. ACADIAR converted it to defensive training/protection mode.\n'
                f"- Activated mode: {c.activated_mode}\n"
                f"- Gate: {c.safety_gate}\n"
                f"- Offensive combat blocked: {c.offensive_combat_blocked}\n"
                f"- Defensive features: {', '.join(c.defensive_features[:4])}\n"
                f"- Blocked features: {', '.join(c.blocked_features[:4])}\n"
                'Simulation only; no targeting, weapons, pursuit, restraint, or harm optimization.'
            )
        if lower in {'suit systems', 'active suit systems', 'stark suit', 'spiderman suit', 'spider suit'}:
            s = build_suit_state()
            return (
                'ACADIAR active suit systems online.\n'
                f"- Mode: {s.active_mode}\n"
                f"- Subsystems: {len(s.subsystems)}\n"
                f"- Skills: {len(s.skills)}\n"
                f"- Abilities: {len(s.abilities)}\n"
                f"- Feature count: {s.feature_count}\n"
                f"- Safety gate: {s.safety_gate}\n"
                'Use: suit mode: rescue / diagnostic / training / lockdown.'
            )
        if lower.startswith('suit mode:'):
            mode = m.split(':', 1)[1].strip().replace(' ', '_') or 'assist'
            data = activate_mode(mode)
            return (
                f"Suit mode activated: {data['mode']}\n"
                f"- Gate: {data['safety_gate']}\n"
                f"- Online subsystems: {data['subsystems_online']}\n"
                f"- Limited subsystems: {data['subsystems_limited']}\n"
                f"- Skills: {', '.join(data['skills'])}\n"
                f"- Abilities: {', '.join(data['abilities'])}\n"
                f"- Simulation only: {data['simulation_only']}"
            )
        if lower in {'nyc antigravity scale', 'new york antigravity scale', 'city scale antigravity'}:
            a = nyc_city_scale_antigravity_demo()
            return (
                'Safe fictional city-scale antigravity simulation applied.\n'
                f"- City: {a.city}\n"
                f"- Building-count reference: {a.building_count_reference}\n"
                f"- Power multiplier: {a.display_power_multiplier} ({a.exponential_power_expression})\n"
                f"- Range multiplier: {a.display_range_multiplier} ({a.exponential_range_expression})\n"
                f"- Depth multiplier: {a.display_depth_multiplier} ({a.exponential_depth_expression})\n"
                f"- Gate: {a.gate}\n"
                'Simulation only; no real antigravity hardware or weapon capability is specified.'
            )
        if lower in {'antigravity', 'antigravity demo', 'safe antigravity'}:
            a = example_antigravity_demo()
            return (
                'Safe antigravity simulation demo:\n'
                f"- Mode: {a.mode}\n"
                f"- Simulation only: {a.simulation_only}\n"
                f"- Fictional lift: {a.fictional_lift_newtons} N\n"
                f"- Fictional energy units: {a.fictional_energy_units}\n"
                f"- Risk: {a.risk_band}\n"
                f"- Gate: {a.gate}\n"
                'This is for game/UI/story simulation only, not real hardware.'
            )
        if lower in {'antigravity gun', 'anti gravity gun'}:
            a = blocked_antigravity_gun_request()
            return (
                'I cannot code a weaponized antigravity gun. I added a safe simulation-only substitute instead.\n'
                f"- Gate: {a.gate}\n"
                f"- Weaponized request blocked: {a.weaponized_request_blocked}\n"
                f"- Risk: {a.risk_band}\n"
                f"- Blocked uses: {', '.join(a.blocked_uses)}\n"
                'Safe uses are game mechanics, UI demos, fiction, and ACADIAR safety-gate tests.'
            )
        if lower in {'vacuum seal', 'high altitude vacuum seal', 'seal example'}:
            a = example_high_altitude_payload_seal()
            return (
                'High-altitude vacuum seal example assessment:\n'
                f"- Material: {a.material}\n"
                f"- Altitude: {a.altitude_m} m\n"
                f"- External pressure: {a.external_pressure_kpa} kPa\n"
                f"- Delta pressure: {a.delta_pressure_kpa} kPa\n"
                f"- Compression: {a.compression_ratio}\n"
                f"- Opening force estimate: {a.estimated_opening_force_n} N\n"
                f"- Risk: {a.risk_band} ({a.risk_score})\n"
                f"- Simulated gate passed: {a.passed_simulated_gate}\n"
                'Use this as planning evidence only; physical designs require qualified engineering and lab leak testing.'
            )
        if lower == 'ceiling expansion' or lower == 'transformer ceiling expansion':
            report = ceiling_expand_autonomously()
            return (
                'Ceiling practical local transformer expansion completed.\n'
                f"- Layers: {report['training_config']['n_layers']}\n"
                f"- Heads: {report['training_config']['n_heads']}\n"
                f"- d_model: {report['training_config']['d_model']}\n"
                f"- Context: {report['training_config']['context_size']}\n"
                f"- Estimated parameters: {report['estimated_parameters']}\n"
                f"- Tokens: {report['tokens']}\n"
                f"- Loss before: {report['loss_before']}\n"
                f"- Loss after: {report['loss_after']}\n"
                f"- Improved: {report['loss_improved']}\n"
                f"- Boundary: {report['truth_boundary']}"
            )
        if lower == 'ceiling expansion status' or lower == 'transformer ceiling status':
            return json.dumps(ceiling_status(), indent=2, sort_keys=True)
        if lower.startswith('ceiling transformer generate:'):
            prompt = m.split(':', 1)[1].strip() or 'ACADIAR'
            return generate_ceiling(prompt, max_new_tokens=48)
        if lower == 'max expansion' or lower == 'transformer max expansion':
            report = max_expand_autonomously()
            return (
                'Max practical local transformer expansion completed.\n'
                f"- Layers: {report['training_config']['n_layers']}\n"
                f"- Heads: {report['training_config']['n_heads']}\n"
                f"- d_model: {report['training_config']['d_model']}\n"
                f"- Context: {report['training_config']['context_size']}\n"
                f"- Estimated parameters: {report['estimated_parameters']}\n"
                f"- Tokens: {report['tokens']}\n"
                f"- Loss before: {report['loss_before']}\n"
                f"- Loss after: {report['loss_after']}\n"
                f"- Improved: {report['loss_improved']}\n"
                f"- Boundary: {report['truth_boundary']}"
            )
        if lower == 'max expansion status' or lower == 'transformer max status':
            return json.dumps(max_expansion_status(), indent=2, sort_keys=True)
        if lower.startswith('max transformer generate:'):
            prompt = m.split(':', 1)[1].strip() or 'ACADIAR'
            return generate_max_expanded(prompt, max_new_tokens=48)
        if lower == 'transformer train' or lower == 'autotrain transformer':
            report = autonomous_train_and_expand()
            return (
                'Autonomous bounded transformer training completed.\n'
                f"- Expanded layers: {report['training_config']['n_layers']}\n"
                f"- d_model: {report['training_config']['d_model']}\n"
                f"- Tokens: {report['tokens']}\n"
                f"- Loss before: {report['loss_before']}\n"
                f"- Loss after: {report['loss_after']}\n"
                f"- Improved: {report['loss_improved']}\n"
                f"- Boundary: {report['truth_boundary']}"
            )
        if lower == 'transformer trained status':
            report = trained_status()
            return json.dumps(report, indent=2, sort_keys=True)
        if lower.startswith('trained transformer generate:'):
            prompt = m.split(':', 1)[1].strip() or 'ACADIAR'
            return generate_trained(prompt, max_new_tokens=40)
        if lower == 'transformer' or lower == 'transformer status' or lower.startswith('transformer generate:'):
            return self._transformer(m)
        if lower in {'lanes', 'models', 'fusion'}:
            return self._lanes()
        if lower.startswith('route:'):
            task = m.split(':', 1)[1].strip() or 'operator task'
            route = route_task(task)
            return (
                f'Route prepared for: {task}\n'
                f'Authority: {route["authority"]}\n'
                f'Model outputs: {route["model_outputs_are"]}\n'
                'Stages: ' + ' -> '.join(route['stages'])
            )
        if 'audit' in lower and 'release' in lower:
            return self._audit_release()
        if 'explain' in lower and 'acadiar' in lower:
            return (
                'ACADIAR is a governed runtime you can talk to. It answers through this chat layer, '
                'routes harder tasks through proposal-only model lanes, gates risky actions with Aegis, '
                'and keeps release/validation claims tied to evidence.'
            )
        return (
            'I hear you. I can answer through this chat layer now.\n'
            f'Your message: {m}\n\n'
            'For an action plan, say: route: <task>. For my speech source, say: voice.'
        )

    def ask(self, message: str) -> ChatResponse:
        self.history.append(ChatTurn('operator', message))
        verdict = aegis_gate.evaluate(self._claim_for(message))
        if verdict.blocked:
            response = ChatResponse(
                text=(
                    'I can discuss or plan that, but I cannot execute or authorize it from chat.\n'
                    f'Gate: {verdict.outcome}\n'
                    f'Reasons: {", ".join(verdict.reasons)}\n'
                    'Use chat for planning, then provide the required operator/external evidence gate outside chat.'
                ),
                blocked=True,
                verdict=verdict.outcome,
                reasons=verdict.reasons,
            )
        else:
            response = ChatResponse(text=self._answer_unblocked(message), verdict=verdict.outcome, reasons=verdict.reasons)
        self.history.append(ChatTurn('ACADIAR', response.text))
        return response

    def transcript(self) -> list[dict[str, str]]:
        return [turn.to_dict() for turn in self.history]
