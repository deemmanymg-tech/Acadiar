from __future__ import annotations

import asyncio
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from acadiar.mnemos.reversal_receipt import ReversalReceiptWriter
from acadiar.oracle.critic import score_plan
from acadiar.oracle.planner import Planner
from acadiar.oracle.verifier import verification_report
from acadiar.runtime.atomic_bridge import AtomicBridge, AtomicCommand
from acadiar.runtime.combo_memory import ComboEntry, LocalComboMemory
from acadiar.runtime.risk_gate import RiskGate
from acadiar.runtime.telemetry import Telemetry


@dataclass(frozen=True)
class SubAgentResult:
    agent_id: str
    role: str
    goal: str
    plan: list[str]
    critique: dict[str, Any]
    verification: dict[str, Any]


class RecursiveAgenticRuntime:
    """Unified Orchestration Runtime / Synthesis Core.

    This is a safe, dry-run implementation of the requested tri-layer runtime:
    - Reasoning layer: Architect, Strategist, Executive role simulation.
    - Orchestration layer: Python fallback for Mojo kernel semantics.
    - Bridge layer: atomic command schema and semantic plausibility filter.

    It does not connect to live exchanges, wallets, blockchains, actuators, or
    third-party systems. Every step logs back into local S3 Combo Memory.
    """

    def __init__(
        self,
        combo_memory: LocalComboMemory | None = None,
        risk_gate: RiskGate | None = None,
        bridge: AtomicBridge | None = None,
        telemetry: Telemetry | None = None,
        receipt_writer: ReversalReceiptWriter | None = None,
    ):
        self.combo_memory = combo_memory or LocalComboMemory()
        self.risk_gate = risk_gate or RiskGate()
        self.bridge = bridge or AtomicBridge()
        self.telemetry = telemetry or Telemetry()
        self.receipts = receipt_writer or ReversalReceiptWriter()
        self.planner = Planner()

    async def launch_subagent(self, role: str, goal: str, context: list[dict[str, Any]]) -> SubAgentResult:
        plan = self.planner.plan(goal)
        critique = score_plan(plan)
        verification = verification_report(plan)
        if not critique["approved"] or not verification["verified"]:
            plan = self._mutate_plan(plan)
            critique = score_plan(plan)
            verification = verification_report(plan)
        self.telemetry.decision(
            "subagent_plan",
            "APPROVED" if critique["approved"] and verification["verified"] else "REWRITE_REQUIRED",
            role=role,
            goal=goal,
            context_count=len(context),
        )
        return SubAgentResult(
            agent_id=f"{role.lower()}-agent",
            role=role,
            goal=goal,
            plan=plan,
            critique=critique,
            verification=verification,
        )

    def _mutate_plan(self, plan: list[str]) -> list[str]:
        required = ["scope", "map", "gate", "simulate", "repair_or_quarantine", "verify", "store_evidence"]
        mutated = list(dict.fromkeys(plan + required))
        return mutated

    def _command_from_plan(self, task: str, plan: list[str], proposal: dict[str, Any]) -> AtomicCommand:
        action = str(proposal.get("vector_action", "HOLD"))
        if action not in {"OBSERVE", "HOLD", "REVIEW", "QUARANTINE", "SIMULATE_BUY", "SIMULATE_SELL", "LOCK_RELEASE", "REVOKE_TRUST_SIMULATED"}:
            action = "HOLD"
        return AtomicCommand(
            target_id=str(proposal.get("target_id", "SIMULATED_ARENA")),
            vector_action=action,
            feedback_loop="COMBO_MEMORY_RECEIPT",
            payload={**proposal, "task": task, "plan": plan, "dry_run": True},
        )

    async def execute_step(self, task: str, proposal: dict[str, Any] | None = None) -> dict[str, Any]:
        proposal = proposal or {}
        self.combo_memory.seed_if_empty()
        context = self.combo_memory.query(task)

        architect = await self.launch_subagent("Architect", task, context)
        strategist = await self.launch_subagent("Strategist", task, context)
        executive = await self.launch_subagent("Executive", task, context)

        # Critic-author loop: if any role fails, force HOLD instead of execution.
        all_agents = [architect, strategist, executive]
        all_approved = all(a.critique["approved"] and a.verification["verified"] for a in all_agents)
        if not all_approved:
            proposal = {**proposal, "vector_action": "HOLD"}

        risk = self.risk_gate.evaluate(proposal)
        if not risk["allowed"]:
            proposal = {**proposal, "vector_action": "HOLD"}

        command = self._command_from_plan(task, executive.plan, proposal)
        bridge_result = self.bridge.execute_dry_run(command)
        final_decision = "SYNTHESIS_DRY_RUN_COMPLETE" if bridge_result["decision"] == "DRY_RUN_EXECUTED" and risk["allowed"] else "SYNTHESIS_HELD_BY_POLICY"

        combo = ComboEntry(
            scenario=task,
            strategy=command.vector_action,
            synthesis=final_decision,
            category="recursive_agentic_runtime",
            meta_logic="architect_strategist_executive_plus_risk_gate",
            bridge=command.compile(),
            reward=float(proposal.get("reward", 0.0)),
            outcome_logic=final_decision,
        )
        combo_row = self.combo_memory.append(combo)
        payload = {
            "unified_orchestration_runtime": True,
            "name": "ACADIAR SYNTHESIS CORE",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "task": task,
            "context_count": len(context),
            "agents": [asdict(agent) for agent in all_agents],
            "risk_gate": risk,
            "atomic_bridge": bridge_result,
            "combo_memory_update": combo_row,
            "telemetry": self.telemetry.summary(),
            "decision": final_decision,
            "execution_mode": "DRY_RUN_ONLY",
            "live_exchange_connected": False,
            "external_effect": False,
            "safety_boundary": {
                "no_live_trade": True,
                "no_wallet_access": True,
                "no_blockchain_broadcast": True,
                "no_actuator_control": True,
                "semantic_filter_required": True,
                "risk_gate_required": True,
                "combo_memory_feedback_required": True,
            },
        }
        receipt = self.receipts.write("synthesis_core_step", payload)
        return {**payload, "receipt": receipt}


def execute_acadiar_step(task: str, proposal: dict[str, Any] | None = None) -> dict[str, Any]:
    return asyncio.run(RecursiveAgenticRuntime().execute_step(task, proposal))
