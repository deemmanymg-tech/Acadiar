REQUIRED_STEPS = ["map", "gate", "verify", "store_evidence"]
EXTERNAL_REQUIRED = ["owned_surface_check", "operator_gate", "network_approval"]
RELEASE_REQUIRED = ["reversal_path_required", "release_checklist"]


def critique(plan: list[str]) -> list[str]:
    issues = []
    for step in REQUIRED_STEPS:
        if step not in plan:
            issues.append(f"missing_{step}")
    if any(step in plan for step in ["external", "webhook", "network"]):
        for step in EXTERNAL_REQUIRED:
            if step not in plan:
                issues.append(f"missing_{step}")
    if any(step in plan for step in ["release", "promote", "deploy"]):
        for step in RELEASE_REQUIRED:
            if step not in plan:
                issues.append(f"missing_{step}")
    return issues


def score_plan(plan: list[str]) -> dict:
    issues = critique(plan)
    score = max(0, 100 - len(issues) * 15)
    return {"score": score, "issues": issues, "approved": not issues}
