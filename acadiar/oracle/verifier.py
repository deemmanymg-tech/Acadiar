REQUIRED = ["map", "gate", "verify", "store_evidence"]


def verify_plan(plan: list[str]) -> bool:
    return all(step in plan for step in REQUIRED)


def verification_report(plan: list[str]) -> dict:
    missing = [step for step in REQUIRED if step not in plan]
    return {
        "verified": not missing,
        "missing": missing,
        "proof_required": ["source_bound", "replayable", "receipt_written"],
    }
