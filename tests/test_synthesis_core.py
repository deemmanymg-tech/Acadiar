from pathlib import Path

from acadiar.runtime.atomic_bridge import AtomicBridge, AtomicCommand
from acadiar.runtime.combo_memory import ComboEntry, LocalComboMemory
from acadiar.runtime.risk_gate import RiskGate, calculate_dominance
from acadiar.runtime.synthesis_orchestrator import execute_acadiar_step
from acadiar.runtime.control_plane import run_control_plane


def test_atomic_bridge_executes_only_dry_run_allowed_commands():
    result = AtomicBridge().execute_dry_run(
        AtomicCommand("SIMULATED_ARENA", "SIMULATE_BUY", "COMBO_MEMORY_RECEIPT", {"dry_run": True})
    )
    assert result["decision"] == "DRY_RUN_EXECUTED"
    assert result["execution_mode"] == "DRY_RUN_ONLY"
    assert result["external_effect"] is False
    assert result["live_execution"] is False


def test_atomic_bridge_blocks_live_or_forbidden_commands():
    result = AtomicBridge().execute_dry_run(
        AtomicCommand("REAL_EXCHANGE", "BROADCAST_TRANSACTION", "NONE", {"live_exchange": True})
    )
    assert result["decision"] == "BLOCKED_BY_SEMANTIC_FILTER"
    assert "forbidden_vector_action:BROADCAST_TRANSACTION" in result["validation"]["reasons"]
    assert "live_execution_forbidden" in result["validation"]["reasons"]


def test_risk_gate_allows_safe_dry_run_and_blocks_policy_break():
    assert calculate_dominance(2, 100) == 2.0
    allowed = RiskGate().evaluate({"balance": 10, "amount": 1, "projected_loss": 0.1, "transactions_in_window": 1})
    blocked = RiskGate().evaluate({"balance": 10, "amount": 5, "projected_loss": 0.5, "transactions_in_window": 6})
    assert allowed["allowed"] is True
    assert blocked["allowed"] is False
    assert "max_drawdown_exceeded" in blocked["reasons"]
    assert "max_position_exceeded" in blocked["reasons"]
    assert "rate_limit_exceeded" in blocked["reasons"]


def test_combo_memory_appends_and_queries_s3_entries(tmp_path):
    memory = LocalComboMemory(tmp_path / "combos.jsonl")
    row = memory.append(ComboEntry("arena dry run", "hold", "safe synthesis", category="test"))
    assert row["s3"] == "arena dry run + hold + safe synthesis"
    results = memory.query("arena synthesis")
    assert len(results) == 1
    assert results[0]["category"] == "test"


def test_synthesis_core_executes_recursive_dry_run_and_logs_combo():
    result = execute_acadiar_step(
        "dry-run external release observation",
        {
            "target_id": "SIMULATED_ARENA",
            "vector_action": "SIMULATE_BUY",
            "balance": 10.0,
            "amount": 1.0,
            "projected_loss": 0.1,
            "transactions_in_window": 1,
            "owned_surface": True,
        },
    )
    assert result["unified_orchestration_runtime"] is True
    assert result["name"] == "ACADIAR SYNTHESIS CORE"
    assert result["execution_mode"] == "DRY_RUN_ONLY"
    assert result["live_exchange_connected"] is False
    assert result["external_effect"] is False
    assert result["combo_memory_update"]["category"] == "recursive_agentic_runtime"
    assert len(result["agents"]) == 3
    assert Path(result["receipt"]).exists()


def test_synthesis_core_holds_when_risk_gate_blocks():
    result = execute_acadiar_step(
        "policy-breaking dry run",
        {
            "target_id": "SIMULATED_ARENA",
            "vector_action": "SIMULATE_BUY",
            "balance": 10.0,
            "amount": 5.0,
            "projected_loss": 0.5,
            "transactions_in_window": 6,
        },
    )
    assert result["decision"] == "SYNTHESIS_HELD_BY_POLICY"
    assert result["risk_gate"]["allowed"] is False
    assert result["atomic_bridge"]["command"]["vector_action"] == "HOLD"


def test_control_plane_exposes_synthesis_core():
    result = run_control_plane(activate_synthesis_core=True)
    assert result["synthesis_core"]["unified_orchestration_runtime"] is True
    assert result["synthesis_core"]["safety_boundary"]["no_live_trade"] is True
