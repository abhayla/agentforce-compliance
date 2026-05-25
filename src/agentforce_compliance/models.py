"""Core data model for agentforce-compliance.

Everything in this library traffics in three primary types:
- Rule: a single regulatory rule, with citation, applicability conditions, and severity
- AgentDecision: the input to be reviewed (what the agent said, in what context)
- ReviewResult: the output (verdict, cited rules, explanation, audit log id)
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Severity(str, Enum):
    """How serious a rule violation is.

    INFO: Worth flagging in the audit log but does not block the agent.
    WARN: Should pause for human review before the agent acts.
    BLOCK: Must not execute. Agent output is rejected.
    """

    INFO = "info"
    WARN = "warn"
    BLOCK = "block"


class Verdict(str, Enum):
    """The reviewer's overall decision on an agent action."""

    APPROVED = "approved"
    FLAGGED = "flagged"
    BLOCKED = "blocked"


class Rule(BaseModel):
    """A single codified regulatory rule.

    The id is a stable citation (e.g. 'SEBI-RA-2014-Reg-15(1)') used by
    compliance teams when auditing. Never change a rule's id once published;
    deprecate and add a new one instead.
    """

    id: str = Field(..., description="Stable citation, e.g. 'SEBI-RA-2014-Reg-15(1)'")
    title: str
    text: str = Field(..., description="The rule in plain language, suitable for LLM context")
    citation_url: str | None = None
    applicable_workflow_types: list[str] = Field(
        default_factory=list,
        description="e.g. ['advisory', 'recommendation', 'marketing']. Empty list = applies to all.",
    )
    severity: Severity = Severity.WARN
    keywords: list[str] = Field(
        default_factory=list,
        description="Keywords that, when present in agent output, raise this rule's priority for review.",
    )
    effective_from: datetime | None = None
    effective_until: datetime | None = None


class AgentDecision(BaseModel):
    """What the agent did, that we want to review.

    The reviewer evaluates whether `agent_output` complies with the rules
    in scope, given the `agent_input` (what the customer asked) and the
    `context` (channel, customer profile, agent role, etc.).
    """

    agent_input: str = Field(..., description="What the customer/system asked the agent")
    agent_output: str = Field(..., description="What the agent proposes to do/say")
    context: dict[str, Any] = Field(
        default_factory=dict,
        description="Channel, customer_id, agent_id, agent_role, workflow_type, etc.",
    )
    timestamp: datetime = Field(default_factory=_utcnow)


class CitedRule(BaseModel):
    """A rule the reviewer flagged as relevant to this decision, with reasoning."""

    rule_id: str
    rule_title: str
    severity: Severity
    rationale: str = Field(
        ..., description="Why the reviewer believes this rule applies to this specific decision"
    )


class ReviewResult(BaseModel):
    """The output of a compliance review.

    `verdict` is the bottom-line decision. `cited_rules` lists which rules
    drove the verdict. `explanation` is a plain-English narrative a
    compliance officer can read and sign off on. `audit_log_id` is the
    stable handle for retrieving the full audit record later.
    """

    verdict: Verdict
    cited_rules: list[CitedRule] = Field(default_factory=list)
    explanation: str = Field(
        ..., description="Plain-English explanation suitable for a compliance officer"
    )
    suggested_safe_output: str | None = Field(
        default=None,
        description="If verdict is FLAGGED or BLOCKED, an alternative output the agent could use instead",
    )
    audit_log_id: UUID = Field(default_factory=uuid4)
    reviewed_at: datetime = Field(default_factory=_utcnow)
    model_used: str | None = None
    review_duration_ms: int | None = None


class AuditLogEntry(BaseModel):
    """A single immutable audit log record.

    Persisted via the audit store backend. Once written, never modified.
    """

    audit_log_id: UUID
    decision: AgentDecision
    result: ReviewResult
    rule_pack_ids: list[str] = Field(default_factory=list)
    written_at: datetime = Field(default_factory=_utcnow)
