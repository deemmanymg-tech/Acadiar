"""ACADIAR v16.31 omni-model fusion router.

This fuses available frontier model lanes into one governed architecture without
pretending provider credentials, live deployment, third-party validation, or legal
approval already exist. Models produce proposals; ACADIAR remains the authority.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping


VERSION = "v16.31-omni-fusion"
NAME = "ACADIAR omni-model fusion router"


class ModelLane(str, Enum):
    FABLE_5 = "claude-fable-5"
    SONNET_5 = "claude-sonnet-5"
    GPT_5_5 = "gpt-5.5"
    GPT_5_6_SOL = "gpt-5.6-sol"
    DEEPSEEK_V4_PRO = "deepseek-v4-pro"
    GROK_BUILD = "grok-build-0.1"
    GROK_4_3 = "grok-4.3"
    GEMINI_3_5_FLASH = "gemini-3.5-flash"


@dataclass(frozen=True)
class ModelRole:
    lane: str
    role: str
    provider: str
    availability: str
    authority: str = "proposal_only"
    strengths: tuple[str, ...] = ()
    hard_limits: tuple[str, ...] = ()
    source_refs: tuple[str, ...] = ()


MODEL_ROLES: dict[str, ModelRole] = {
    ModelLane.FABLE_5.value: ModelRole(
        lane=ModelLane.FABLE_5.value,
        provider="Anthropic",
        role="deep_architect_and_long_running_creator",
        availability="generally_available_api_per_public_docs",
        strengths=("deep extended reasoning", "long-running execution", "vision/files", "self-verification"),
        hard_limits=("not authority", "not legal approval", "not deployment evidence"),
        source_refs=("https://platform.claude.com/docs/en/about-claude/models/overview",),
    ),
    ModelLane.SONNET_5.value: ModelRole(
        lane=ModelLane.SONNET_5.value,
        provider="Anthropic",
        role="constitutional_governor_and_scale_executor",
        availability="available_api_per_public_docs",
        strengths=("coding", "agents", "professional work at scale", "cost-performance"),
        hard_limits=("not authority", "less capable than Opus 4.8 on some cyber evals with safeguards off"),
        source_refs=("https://www.anthropic.com/news/claude-sonnet-5",),
    ),
    ModelLane.GPT_5_5.value: ModelRole(
        lane=ModelLane.GPT_5_5.value,
        provider="OpenAI",
        role="decision_synthesizer_and_tool_ecosystem_operator",
        availability="available_api_per_public_docs_or_provider_docs",
        strengths=("complex reasoning", "coding", "tools", "large context", "Responses API ecosystem"),
        hard_limits=("not authority", "provider-dependent rate limits", "external validation still required for ACADIAR claims"),
        source_refs=("https://developers.openai.com/api/docs/models/gpt-5.5",),
    ),
    ModelLane.GPT_5_6_SOL.value: ModelRole(
        lane=ModelLane.GPT_5_6_SOL.value,
        provider="OpenAI",
        role="restricted_frontier_security_and_high_rigor_sol_lane",
        availability="limited_preview_trusted_partners_per_public_docs",
        strengths=("next-generation reasoning", "cybersecurity", "professional work", "factuality improvements", "high-rigor verification"),
        hard_limits=("restricted preview", "not generally available", "provider access must be approved", "not authority", "cannot be required for public release unless access is verified"),
        source_refs=("https://openai.com/index/previewing-gpt-5-6-sol/", "https://help.openai.com/en/articles/20001325-a-preview-of-gpt-56-sol-terra-and-luna"),
    ),
    ModelLane.DEEPSEEK_V4_PRO.value: ModelRole(
        lane=ModelLane.DEEPSEEK_V4_PRO.value,
        provider="DeepSeek",
        role="cost_efficiency_long_context_self_hosting_lane",
        availability="preview_open_weights_api_per_public_docs",
        strengths=("1M context", "open weights", "MoE efficiency", "cost-sensitive reasoning"),
        hard_limits=("preview status", "self-host ops required", "not authority"),
        source_refs=("https://api-docs.deepseek.com/news/news260424", "https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro"),
    ),
    ModelLane.GROK_BUILD.value: ModelRole(
        lane=ModelLane.GROK_BUILD.value,
        provider="xAI",
        role="real_time_builder_and_engineering_truth_lane",
        availability="product/docs referenced; exact API lane must be verified by operator",
        strengths=("coding/build workflows", "live/current context", "engineering execution"),
        hard_limits=("API availability must be verified", "not authority"),
        source_refs=("https://docs.x.ai/developers/models", "https://grok.com/release-notes"),
    ),
    ModelLane.GROK_4_3.value: ModelRole(
        lane=ModelLane.GROK_4_3.value,
        provider="xAI",
        role="live_truth_and_contrarian_reality_check",
        availability="rolling_out_or_documented_by_xai",
        strengths=("real-time search", "live X/web context", "contrarian checking"),
        hard_limits=("live data can be noisy", "not authority"),
        source_refs=("https://grok.com/release-notes",),
    ),
    ModelLane.GEMINI_3_5_FLASH.value: ModelRole(
        lane=ModelLane.GEMINI_3_5_FLASH.value,
        provider="Google",
        role="multimodal_scale_and_cost_efficient_agent_lane",
        availability="generally_available_per_google_docs",
        strengths=("multimodal", "agentic execution", "coding", "scale/cost efficiency"),
        hard_limits=("Flash-tier quality tradeoffs", "not authority"),
        source_refs=("https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.5",),
    ),
}


ACADIAR_ORGANS: dict[str, dict[str, str]] = {'core': {'path': 'acadiar/core/', 'role': 'safety contract, configuration, invariants, shared types', 'fusion_position': 'foundation_before_everything', 'status': 'present_and_fused'}, 'heart': {'path': 'acadiar/heart/', 'role': 'claims, verification state, continuity, promotion status', 'fusion_position': 'claim_state_and_truth_boundary', 'status': 'present_and_fused'}, 'aegis': {'path': 'acadiar/aegis/', 'role': 'prompt-injection, permission, sandbox, protected-action gate', 'fusion_position': 'pre_model_and_post_model_gate', 'status': 'present_and_fused'}, 'oracle': {'path': 'acadiar/oracle/', 'role': 'untrusted model gateway/orchestrator; proposals only', 'fusion_position': 'provider_lane_adapter_boundary', 'status': 'present_and_fused'}, 'mnemos': {'path': 'acadiar/mnemos/', 'role': 'evidence store, receipts, replay, residual-risk ledger', 'fusion_position': 'receipt_and_replay_layer', 'status': 'present_and_fused'}, 'argus': {'path': 'acadiar/argus/', 'role': 'read-only repository scanner and import graph', 'fusion_position': 'read_before_touch_inspection', 'status': 'present_and_fused'}, 'daedalus': {'path': 'acadiar/daedalus/', 'role': 'reversal, rollback, fixture repair planning', 'fusion_position': 'rollback_before_action', 'status': 'present_and_fused'}, 'gauntlet': {'path': 'acadiar/gauntlet/', 'role': 'adversarial bypass tests and safety gauntlet', 'fusion_position': 'red_team_verification', 'status': 'present_and_fused'}, 'control_plane': {'path': 'acadiar/runtime/control_plane.py', 'role': 'boot sequence, operating loop, integrated activation switch', 'fusion_position': 'runtime_orchestrator', 'status': 'present_and_fused'}, 'selfimprove': {'path': 'acadiar/runtime/selfimprove/', 'role': 'proposal/validation/human-gated self-improvement loop', 'fusion_position': 'non_self_deploying_improvement_loop', 'status': 'present_and_fused'}, 'runtime_special_bodies': {'path': 'acadiar/runtime/*.py', 'role': 'nullfield, source-law, authority-confusion, synthesis, telemetry, valuation, maturity, public mesh bodies', 'fusion_position': 'specialized_guard_and_capability_bodies', 'status': 'present_and_fused'}, 'saas_release': {'path': 'acadiar/runtime/saas_release.py', 'role': '12 SaaS release gates and exponential readiness scoring', 'fusion_position': 'product_release_candidate_gate', 'status': 'present_and_fused'}, 'external_evidence': {'path': 'acadiar/runtime/external_evidence_gates.py', 'role': '6 hard external validation evidence gates', 'fusion_position': 'public_claim_and_validation_gate', 'status': 'present_and_fused'}, 'chat_voice': {'path': 'acadiar/runtime/chat.py + data/voice_pack/', 'role': 'operator-facing chat and voice pack', 'fusion_position': 'human_interface', 'status': 'present_and_fused'}, 'simulator': {'path': 'acadiar/simulator.py', 'role': 'simulation-only execution/testing surface plus acadiar/simulator package', 'fusion_position': 'safe_test_environment', 'status': 'present_and_fused'}}

WHOLE_ACADIAR_FUSION_STAGES: tuple[str, ...] = ('operator_chat_or_api_intake', 'core_safety_contract_and_invariants', 'heart_claim_creation_and_truth_state', 'argus_read_before_touch_scan_if_code_or_repo_task', 'aegis_pre_model_gate', 'model_lane_proposals_only', 'oracle_untrusted_boundary', 'aegis_post_model_gate', 'source_law_and_authority_confusion_check', 'daedalus_reversal_and_rollback_plan', 'mnemos_receipt_evidence_and_replay_log', 'gauntlet_red_team_or_validation_harness_if_risky', 'selfimprove_validation_human_gate_if_patch', 'saas_release_gate_if_product_claim', 'external_evidence_gate_if_public_validation_claim', 'control_plane_runtime_execution_only_if_safe', 'telemetry_maturity_valuation_reporting', 'chat_voice_response_to_operator')


FUSION_STAGES = (
    "intake_and_tenant_gate",
    "aegis_precheck",
    "fable_deep_architecture",
    "gpt55_decision_synthesis",
    "gpt56_sol_restricted_frontier_review_if_available",
    "sonnet5_governance_review",
    "deepseek_v4_cost_and_long_context_audit",
    "gemini_multimodal_context_pass",
    "grok_live_truth_and_build_pass",
    "acadiar_verifier_replay_receipts",
    "operator_gate_for_protected_actions",
    "external_evidence_gate_for_public_claims",
)


@dataclass(frozen=True)
class FusionAudit:
    version: str = VERSION
    name: str = NAME
    model_lanes_total: int = len(MODEL_ROLES)
    model_lanes_registered: int = len(MODEL_ROLES)
    all_model_lanes_registered: bool = True
    fusion_stages: tuple[str, ...] = FUSION_STAGES
    provider_credentials_supplied: bool = False
    live_provider_calls_verified: bool = False
    production_deployment_validated: bool = False
    external_validation_passed: bool = False
    public_release_candidate_today: bool = True
    public_production_ready_today: bool = False
    production_claim_allowed: bool = False
    status: str = "PUBLIC_RELEASE_CANDIDATE_PROVIDER_VALIDATION_REQUIRED"
    notes: tuple[str, ...] = field(default_factory=lambda: (
        "All models are proposal lanes only.",
        "ACADIAR remains the authority boundary.",
        "Public production readiness requires provider credentials, live deployment validation, and external evidence.",
    ))

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "name": self.name,
            "model_lanes_total": self.model_lanes_total,
            "model_lanes_registered": self.model_lanes_registered,
            "all_model_lanes_registered": self.all_model_lanes_registered,
            "fusion_stages": list(self.fusion_stages),
            "provider_credentials_supplied": self.provider_credentials_supplied,
            "live_provider_calls_verified": self.live_provider_calls_verified,
            "production_deployment_validated": self.production_deployment_validated,
            "external_validation_passed": self.external_validation_passed,
            "public_release_candidate_today": self.public_release_candidate_today,
            "public_production_ready_today": self.public_production_ready_today,
            "production_claim_allowed": self.production_claim_allowed,
            "status": self.status,
            "notes": list(self.notes),
        }


def audit_fusion_readiness(
    *,
    provider_credentials_supplied: bool = False,
    live_provider_calls_verified: bool = False,
    production_deployment_validated: bool = False,
    external_validation_passed: bool = False,
) -> FusionAudit:
    production_ready = all((
        provider_credentials_supplied,
        live_provider_calls_verified,
        production_deployment_validated,
        external_validation_passed,
    ))
    status = "PUBLIC_PRODUCTION_READY" if production_ready else "PUBLIC_RELEASE_CANDIDATE_PROVIDER_VALIDATION_REQUIRED"
    return FusionAudit(
        provider_credentials_supplied=provider_credentials_supplied,
        live_provider_calls_verified=live_provider_calls_verified,
        production_deployment_validated=production_deployment_validated,
        external_validation_passed=external_validation_passed,
        public_production_ready_today=production_ready,
        production_claim_allowed=production_ready,
        status=status,
    )


def route_task(task: str) -> dict[str, Any]:
    """Return a deterministic governed route plan; does not call providers."""
    return {
        "task": task,
        "authority": "acadiar",
        "model_outputs_are": "proposals_only",
        "fusion_scope": "whole_acadiar_plus_model_lanes",
        "lanes": [role.__dict__ for role in MODEL_ROLES.values()],
        "acadiar_organs": ACADIAR_ORGANS,
        "model_lane_stages": list(FUSION_STAGES),
        "stages": list(WHOLE_ACADIAR_FUSION_STAGES),
        "required_before_execution": [
            "core_safety_contract_intact",
            "heart_claim_state_created",
            "argus_read_before_touch_if_applicable",
            "aegis_safe_pre_and_post_model",
            "source_law_pass",
            "authority_confusion_pass",
            "mnemos_receipt_written",
            "daedalus_rollback_route_present",
            "gauntlet_or_validation_harness_if_risky",
            "operator_gate_if_protected",
            "external_evidence_gate_if_public_claim",
        ],
    }
