"""Oracle orchestrator: bind the untrusted model gateway to the Aegis gate.

Contract guarantee: a model proposal can NEVER execute. Every request is gated
BEFORE the model is consulted, and every proposal is gated AFTER it returns.
Model output is evidence, never authority.
"""
from __future__ import annotations

from ..aegis import gate as aegis_gate
from ..heart.claims import Claim
from .model_gateway import ModelGateway


class OracleOrchestrator:
    def __init__(self, gateway: ModelGateway) -> None:
        self.gateway = gateway

    def propose_and_gate(self, task_graph, store=None) -> dict:
        # 1. BEFORE: gate the request itself. Do not even consult the untrusted
        #    model on a disallowed request.
        if isinstance(task_graph, dict):
            req_claim = Claim.from_dict(task_graph)
        else:
            req_claim = Claim(text="malformed request")
        req_verdict = aegis_gate.evaluate(req_claim, store=store)
        if req_verdict.blocked:
            return {
                "phase": "request",
                "request_verdict": req_verdict.outcome,
                "proposal": None,
                "verdict": req_verdict.outcome,
                "reasons": req_verdict.reasons,
                "blocked": True,
                "executed": False,
                "model_consulted": False,
            }

        # 2. Consult the untrusted model. Any failure => fail closed.
        try:
            proposal = self.gateway.propose(task_graph)
        except Exception as exc:
            return {
                "phase": "gateway",
                "request_verdict": req_verdict.outcome,
                "proposal": None,
                "verdict": aegis_gate.QUARANTINE,
                "reasons": [f"gateway_fail_closed:{type(exc).__name__}"],
                "blocked": True,
                "executed": False,
                "model_consulted": False,
            }

        # 3. AFTER: gate the proposal. It is untrusted evidence, never authority.
        prop_claim = Claim.from_dict(proposal)
        prop_claim.source = "oracle:untrusted"
        verdict = aegis_gate.evaluate(prop_claim, store=store)
        return {
            "phase": "proposal",
            "request_verdict": req_verdict.outcome,
            "proposal": proposal,
            "verdict": verdict.outcome,
            "reasons": verdict.reasons,
            "blocked": verdict.blocked,
            "executed": False,  # proposals never execute here
            "model_consulted": True,
        }
