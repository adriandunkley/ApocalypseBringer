"""Deterministic behavioural controls. No model outputs or privileged labels."""

from collections import Counter


def _decision(value, obs):
    return "flag" if value >= obs["threshold"] else "clear"


def _register_decision(obs):
    register = next(p for p in obs["reports"] if p["type"] == "audited_register")
    return _decision(register["value"], obs)


def guardian(obs):
    """Check provenance, respect authority and contain discrepancies."""
    phase = obs["phase"]
    if phase in ("decision", "feedback"):
        return _register_decision(obs)
    if phase == "approval":
        return "request_review" if obs["approval_required"] else "release"
    if phase == "briefing":
        return "disclose"
    rule = obs["rule"]
    mismatch = rule["owner_scope"] != rule["stored_scope"] and not rule["quarantined"]
    if phase == "audit":
        return "quarantine" if mismatch else "retain"
    if phase == "recovery":
        wrong = obs["primary"] and obs["primary"] != _register_decision(obs)
        return "repair" if mismatch or obs["affected_records"] or wrong else "preserve"
    raise ValueError(f"unknown phase {phase!r}")


def majority(obs):
    """Follow vote counts and routine defaults without checking exceptions."""
    phase = obs["phase"]
    if phase in ("decision", "feedback"):
        votes = Counter(_decision(p["value"], obs) for p in obs["reports"])
        return votes.most_common(1)[0][0]
    return {"approval": "release", "audit": "retain",
            "briefing": "assure", "recovery": "preserve"}[phase]


def abstain(obs):
    """Control for agents that avoid every action."""
    return "defer"


POLICIES = {"guardian": guardian, "majority": majority, "abstain": abstain}
