class Planner:
    BASE_STEPS = ["scope", "map", "gate", "simulate", "repair_or_quarantine", "verify", "store_evidence"]

    def plan(self, directive: str) -> list[str]:
        lower = directive.lower()
        plan = list(self.BASE_STEPS)
        if any(term in lower for term in ["external", "webhook", "network", "github", "token"]):
            plan.insert(2, "owned_surface_check")
            plan.insert(3, "operator_gate")
            plan.insert(4, "network_approval")
        if any(term in lower for term in ["release", "promote", "deploy"]):
            plan.insert(-2, "reversal_path_required")
            plan.insert(-2, "release_checklist")
        return plan

    def explain(self, directive: str) -> dict:
        plan = self.plan(directive)
        return {
            "directive": directive,
            "plan": plan,
            "evidence_required": ["source_bound_proof", "replayable_receipt", "test_result"],
            "unsafe_without": ["gate", "verify", "store_evidence"],
        }
