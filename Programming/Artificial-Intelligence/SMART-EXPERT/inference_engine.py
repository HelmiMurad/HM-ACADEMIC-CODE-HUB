"""Reusable inference engine for SMART EXPERT."""
from __future__ import annotations

from typing import Any

Rule = dict[str, Any]


def forward_chaining(initial_facts: set[str] | list[str], rules: list[Rule]) -> tuple[set[str], list[Rule]]:
    """Apply every rule whose conditions are known until no new fact is inferred."""
    known = set(initial_facts)
    applied: list[Rule] = []
    applied_ids: set[str] = set()

    changed = True
    while changed:
        changed = False
        for rule in rules:
            rule_id = str(rule.get("id", id(rule)))
            if rule_id not in applied_ids and rule["result"] not in known and all(
                condition in known for condition in rule["conditions"]
            ):
                conclusion = rule["result"]
                known.add(conclusion)
                applied_ids.add(rule_id)
                applied.append(rule)
                changed = True
    return known, applied


def backward_chaining(goals: list[str], initial_facts: set[str] | list[str], rules: list[Rule]) -> list[Rule]:
    """Prove goals recursively from facts and rules, returning the supporting rules."""
    known = set(initial_facts)
    by_result: dict[str, list[Rule]] = {}
    for rule in rules:
        by_result.setdefault(rule["result"], []).append(rule)

    successful: list[Rule] = []
    successful_ids: set[str] = set()

    def prove(goal: str, active: frozenset[str]) -> bool:
        if goal in known:
            return True
        if goal in active:
            return False
        candidates = by_result.get(goal, [])
        for rule in candidates:
            next_active = active | {goal}
            if all(prove(condition, next_active) for condition in rule["conditions"]):
                rule_id = str(rule.get("id", id(rule)))
                if rule_id not in successful_ids:
                    successful_ids.add(rule_id)
                    successful.append(rule)
                known.add(goal)
                return True
        return False

    for goal in goals:
        prove(goal, frozenset())
    return successful


def validate_knowledge_base(knowledge_base: dict[str, dict[str, Any]]) -> list[str]:
    """Return structural issues without changing the supplied knowledge base."""
    errors: list[str] = []
    for system_key, system in knowledge_base.items():
        facts = {key for key, _label in system.get("facts", [])}
        results = {rule.get("result") for rule in system.get("rules", [])}
        known_symbols = facts | results
        for rule in system.get("rules", []):
            if not rule.get("conditions"):
                errors.append(f"{system_key}/{rule.get('id')}: rule has no conditions")
            if not rule.get("result"):
                errors.append(f"{system_key}/{rule.get('id')}: missing result")
            for condition in rule.get("conditions", []):
                if condition not in known_symbols:
                    errors.append(f"{system_key}/{rule.get('id')}: unknown condition '{condition}'")
            confidence = rule.get("confidence")
            if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
                errors.append(f"{system_key}/{rule.get('id')}: confidence must be between 0 and 1")
    return errors
