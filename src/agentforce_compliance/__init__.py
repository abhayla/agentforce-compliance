"""agentforce-compliance: audit-defensible AI agent decisions for regulated industries."""
from .models import (
    AgentDecision,
    AuditLogEntry,
    CitedRule,
    ReviewResult,
    Rule,
    Severity,
    Verdict,
)
from .reviewers.claude_reviewer import ClaudeReviewer
from .rule_packs import RulePack

# Maintain a friendly top-level alias matching the README quickstart
ComplianceReviewer = ClaudeReviewer

__version__ = "0.1.0"

__all__ = [
    "AgentDecision",
    "AuditLogEntry",
    "ClaudeReviewer",
    "CitedRule",
    "ComplianceReviewer",
    "ReviewResult",
    "Rule",
    "RulePack",
    "Severity",
    "Verdict",
    "__version__",
]
