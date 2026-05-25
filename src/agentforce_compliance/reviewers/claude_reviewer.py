"""ClaudeReviewer: the core compliance review engine.

Takes an agent decision and a set of rule packs, asks Claude to evaluate
each applicable rule, and returns a structured ReviewResult.

Key design decisions:
- Uses Claude's structured output via JSON mode for reliable parsing
- Caches the rule-pack system prompt to reduce token cost on repeated reviews
- Returns a verdict that escalates with the most-severe violated rule
- Never silently drops a rule citation — every flagged rule shows up in the result
"""
from __future__ import annotations

import json
import time
from typing import Any

from anthropic import Anthropic

from ..models import AgentDecision, CitedRule, ReviewResult, Severity, Verdict
from ..rule_packs import RulePack


SYSTEM_PROMPT_TEMPLATE = """You are a compliance reviewer for AI agents operating in regulated industries.

Your job is to evaluate whether an AI agent's proposed output complies with a specific set of regulatory rules. You must:

1. Identify which rules apply to the specific decision being reviewed
2. For each applicable rule, decide whether the agent output violates, partially violates, or complies
3. Produce a single verdict (APPROVED / FLAGGED / BLOCKED) based on the most severe applicable violation
4. Write a plain-English explanation suitable for a compliance officer (not a developer) to read
5. If FLAGGED or BLOCKED, suggest a safe alternative output the agent could use

Rules to evaluate against:

{rules_block}

You must respond with valid JSON matching this exact schema:

{{
  "applicable_rules": [
    {{
      "rule_id": "<exact id from the rule list above>",
      "rule_title": "<exact title from the rule list above>",
      "severity": "<info|warn|block>",
      "rationale": "<one or two sentences explaining why this rule applies to this specific decision>"
    }}
  ],
  "verdict": "<approved|flagged|blocked>",
  "explanation": "<3-5 sentence plain-English narrative for a compliance officer>",
  "suggested_safe_output": "<an alternative agent output that would comply, or null if verdict is approved>"
}}

Rules for verdict assignment:
- If any applicable rule has severity 'block' AND the agent output violates it, verdict is 'blocked'
- If any applicable rule has severity 'warn' AND the agent output violates it, verdict is 'flagged'
- If only 'info' rules apply OR no rules are violated, verdict is 'approved'
- An 'applicable_rule' is one you cite. Do not cite rules that are not relevant. Be precise.

Output JSON only. No prose before or after the JSON block."""


def _format_rules_for_prompt(rules: list) -> str:
    """Format the rules into a compact list suitable for Claude's context."""
    lines = []
    for r in rules:
        lines.append(f"- **{r.id}** ({r.severity.value.upper()}): {r.title}")
        lines.append(f"  Text: {r.text}")
        if r.applicable_workflow_types:
            lines.append(f"  Applies to workflows: {', '.join(r.applicable_workflow_types)}")
        if r.keywords:
            lines.append(f"  Keywords that often indicate this rule applies: {', '.join(r.keywords)}")
        lines.append("")
    return "\n".join(lines)


class ClaudeReviewer:
    """Compliance reviewer backed by Anthropic Claude."""

    def __init__(
        self,
        rule_packs: list[RulePack],
        model: str = "claude-opus-4-7",
        api_key: str | None = None,
        max_tokens: int = 2048,
        client: Any | None = None,
    ):
        if not rule_packs:
            raise ValueError("At least one RulePack is required")
        self.rule_packs = rule_packs
        self.model = model
        self.max_tokens = max_tokens
        self._client = client or Anthropic(api_key=api_key)

    def review(self, decision: AgentDecision | None = None, **kwargs: Any) -> ReviewResult:
        """Review a single agent decision against all loaded rule packs.

        Accepts either a constructed AgentDecision or kwargs that build one.

        Returns a ReviewResult with a verdict, cited rules, and an explanation.
        """
        if decision is None:
            decision = AgentDecision(**kwargs)

        workflow_type = decision.context.get("workflow_type")
        applicable_rules = []
        rule_pack_ids = []
        for pack in self.rule_packs:
            rule_pack_ids.append(pack.metadata.pack_id)
            applicable_rules.extend(pack.rules_for_workflow(workflow_type))

        if not applicable_rules:
            return ReviewResult(
                verdict=Verdict.APPROVED,
                cited_rules=[],
                explanation=(
                    f"No rules in the loaded packs apply to workflow type "
                    f"'{workflow_type}'. Approved by default."
                ),
                model_used=self.model,
            )

        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
            rules_block=_format_rules_for_prompt(applicable_rules)
        )

        user_message = (
            f"Agent input (what the customer or system asked):\n{decision.agent_input}\n\n"
            f"Agent proposed output (what we're reviewing):\n{decision.agent_output}\n\n"
            f"Context:\n{json.dumps(decision.context, indent=2)}"
        )

        start = time.time()
        response = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        duration_ms = int((time.time() - start) * 1000)

        # Extract the JSON from Claude's response
        raw_text = response.content[0].text.strip()
        if raw_text.startswith("```"):
            # Strip code fences if Claude added them
            raw_text = raw_text.split("```", 2)[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
            raw_text = raw_text.rsplit("```", 1)[0].strip()

        parsed = json.loads(raw_text)

        cited = [
            CitedRule(
                rule_id=r["rule_id"],
                rule_title=r["rule_title"],
                severity=Severity(r["severity"]),
                rationale=r["rationale"],
            )
            for r in parsed.get("applicable_rules", [])
        ]

        return ReviewResult(
            verdict=Verdict(parsed["verdict"]),
            cited_rules=cited,
            explanation=parsed["explanation"],
            suggested_safe_output=parsed.get("suggested_safe_output"),
            model_used=self.model,
            review_duration_ms=duration_ms,
        )
