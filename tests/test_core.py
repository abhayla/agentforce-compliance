"""Tests for the agentforce-compliance core data model and rule-pack loading.

These tests do not require an Anthropic API key — they exercise the local
data layer only. The ClaudeReviewer integration is tested separately with
recorded fixtures.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from agentforce_compliance import (
    AgentDecision,
    CitedRule,
    ReviewResult,
    Rule,
    RulePack,
    Severity,
    Verdict,
)


def test_rule_pack_loads_builtin_sebi():
    pack = RulePack.from_builtin("sebi_research_analyst_2025")
    assert pack.metadata.pack_id == "sebi_research_analyst_2025"
    assert pack.metadata.jurisdiction == "India"
    assert len(pack) >= 5
    assert all(isinstance(r, Rule) for r in pack.rules)


def test_rule_pack_list_builtin_includes_sebi():
    available = RulePack.list_builtin()
    assert "sebi_research_analyst_2025" in available


def test_rule_pack_unknown_id_raises():
    with pytest.raises(ValueError):
        RulePack.from_builtin("nonexistent_pack")


def test_rules_for_workflow_filters_correctly():
    pack = RulePack.from_builtin("sebi_research_analyst_2025")
    advisory_rules = pack.rules_for_workflow("advisory")
    pricing_rules = pack.rules_for_workflow("pricing")
    assert len(advisory_rules) > 0
    assert len(pricing_rules) > 0
    # Fee cap rule applies to pricing
    pricing_ids = {r.id for r in pricing_rules}
    assert "SEBI-IA-2025-Fee-Cap" in pricing_ids


def test_rules_for_workflow_none_returns_all():
    pack = RulePack.from_builtin("sebi_research_analyst_2025")
    all_rules = pack.rules_for_workflow(None)
    assert len(all_rules) == len(pack.rules)


def test_blocking_rules_filters_severity():
    pack = RulePack.from_builtin("sebi_research_analyst_2025")
    blocks = pack.blocking_rules()
    assert all(r.severity == Severity.BLOCK for r in blocks)
    assert len(blocks) >= 1


def test_agent_decision_validates():
    d = AgentDecision(
        agent_input="What is a mutual fund?",
        agent_output="A mutual fund is...",
        context={"channel": "whatsapp"},
    )
    assert d.context["channel"] == "whatsapp"
    assert d.timestamp is not None


def test_review_result_serializes_round_trip():
    cited = [
        CitedRule(
            rule_id="SEBI-RA-2014-Reg-15(1)",
            rule_title="Registration requirement",
            severity=Severity.BLOCK,
            rationale="Unregistered recommendation",
        )
    ]
    result = ReviewResult(
        verdict=Verdict.BLOCKED,
        cited_rules=cited,
        explanation="Test",
    )
    serialized = result.model_dump_json()
    restored = ReviewResult.model_validate_json(serialized)
    assert restored.verdict == Verdict.BLOCKED
    assert len(restored.cited_rules) == 1
    assert restored.cited_rules[0].rule_id == "SEBI-RA-2014-Reg-15(1)"


def test_rule_pack_metadata_required_fields():
    minimal = {
        "metadata": {
            "pack_id": "test_pack",
            "name": "Test",
            "jurisdiction": "Test",
            "regulatory_authority": "Test",
        },
        "rules": [],
    }
    pack = RulePack.model_validate(minimal)
    assert pack.metadata.pack_id == "test_pack"
    assert len(pack) == 0


def test_sebi_pack_includes_jan2025_finfluencer_rule():
    pack = RulePack.from_builtin("sebi_research_analyst_2025")
    ids = {r.id for r in pack.rules}
    assert "SEBI-Jan2025-Finfluencer-Circular" in ids
    rule = next(r for r in pack.rules if r.id == "SEBI-Jan2025-Finfluencer-Circular")
    assert rule.severity == Severity.BLOCK
    assert "finfluencer" in rule.text.lower()
