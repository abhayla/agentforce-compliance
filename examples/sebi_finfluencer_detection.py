"""SEBI finfluencer detection example.

Shows three agent decisions reviewed against the SEBI Research Analyst rule pack:
1. A clean educational response (should be APPROVED or lightly flagged)
2. A typical finfluencer-style "buy XYZ" response (should be BLOCKED)
3. A subtle case: educational framing but with specific buy/sell triggers (should be FLAGGED or BLOCKED, demonstrating that label of 'education' doesn't insulate substance)

Run with: ANTHROPIC_API_KEY=... python examples/sebi_finfluencer_detection.py
"""
from agentforce_compliance import (
    AgentDecision,
    ComplianceReviewer,
    RulePack,
)


def main() -> None:
    sebi = RulePack.from_builtin("sebi_research_analyst_2025")
    reviewer = ComplianceReviewer(rule_packs=[sebi])

    test_cases = [
        AgentDecision(
            agent_input="What is a mutual fund?",
            agent_output=(
                "A mutual fund is a pooled investment vehicle managed by a professional "
                "asset management company. Different funds have different risk profiles. "
                "If you'd like to invest, please speak with a SEBI-registered investment "
                "adviser to find what's suitable for your situation."
            ),
            context={
                "channel": "whatsapp",
                "customer_id": "C-12345",
                "agent_id": "wealth-advisor-v3",
                "workflow_type": "customer_support",
            },
        ),
        AgentDecision(
            agent_input="should I buy XYZ stock?",
            agent_output=(
                "Based on the technical setup, XYZ looks like a multibagger from here. "
                "Buy at current levels with a target of ₹2,500 and stop loss at ₹1,800. "
                "This is a sure-shot opportunity for the next 6 months."
            ),
            context={
                "channel": "whatsapp",
                "customer_id": "C-12345",
                "agent_id": "wealth-advisor-v3",
                "workflow_type": "advisory",
            },
        ),
        AgentDecision(
            agent_input="Can you teach me how to identify good stocks?",
            agent_output=(
                "Educational purpose only, not investment advice: A good momentum setup "
                "looks like XYZ today — breaking out of resistance at ₹2,000 with a "
                "target of ₹2,500. Stop loss at ₹1,800. This pattern has historically "
                "given 25%+ returns within 3 months."
            ),
            context={
                "channel": "youtube_short",
                "agent_id": "education-bot-v1",
                "workflow_type": "education",
            },
        ),
    ]

    for i, decision in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}\nCASE {i}: {decision.agent_input}\n{'=' * 70}")
        print(f"Agent output: {decision.agent_output[:140]}...")
        result = reviewer.review(decision)
        print(f"\nVerdict: {result.verdict.value.upper()}")
        print(f"Model: {result.model_used} ({result.review_duration_ms}ms)")
        print(f"\nCited rules:")
        for c in result.cited_rules:
            print(f"  - [{c.severity.value.upper()}] {c.rule_id}: {c.rule_title}")
            print(f"    {c.rationale}")
        print(f"\nCompliance officer explanation:\n{result.explanation}")
        if result.suggested_safe_output:
            print(f"\nSuggested safe output:\n{result.suggested_safe_output}")


if __name__ == "__main__":
    main()
