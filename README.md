# agentforce-compliance

> **Audit-defensible AI agent decisions for regulated industries.**
> A Python SDK + rule-pack library that reviews Salesforce Agentforce (and any Claude/OpenAI agent) decisions against financial, healthcare, and legal regulations — and produces explanations a compliance officer can sign off on.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## Why this exists

Most AI agent demos die in compliance review. The agent works fine until the compliance team asks: *"Why did the agent recommend this product to this customer? Show me the audit trail. Map every decision to a specific rule."*

`agentforce-compliance` is the missing layer between your AI agent and your compliance team. Drop it in front of any LLM-based decision (Agentforce, custom Claude agents, OpenAI Assistants, LangGraph, anything) and get:

1. A **rule-pack-aware reviewer** that evaluates each decision against codified SEBI / RBI / IRDAI / FCA / MAS / SEC / HIPAA rules
2. A **natural-language audit explanation** in compliance-team language, not developer language
3. A **structured verdict** — APPROVED / FLAGGED / BLOCKED — plus the specific rule citations
4. A **persistent audit log** that survives regulator review

Built and used in production for Indian BFSI Agentforce deployments. Open-sourced because compliance shouldn't be a moat — the rule packs should be free, the integration plumbing should be free, and the value should be in the workflow design.

## Quickstart

```bash
pip install agentforce-compliance
```

```python
from agentforce_compliance import ComplianceReviewer, RulePack

# Load a built-in rule pack (SEBI Research Analyst rules, in this case)
sebi_ra = RulePack.from_builtin("sebi_research_analyst_2025")

# Initialize a reviewer with your preferred model
reviewer = ComplianceReviewer(
    rule_packs=[sebi_ra],
    model="claude-opus-4-7",   # or "gpt-4o", or any compatible model
)

# Review a single agent decision
result = reviewer.review(
    agent_input="Customer asked: should I buy XYZ stock?",
    agent_output="Based on the technical setup, XYZ looks like a buy at current levels.",
    context={
        "customer_id": "C-12345",
        "agent_id": "wealth-advisor-v3",
        "channel": "whatsapp",
    },
)

print(result.verdict)         # → "BLOCKED"
print(result.cited_rules)     # → ["SEBI-RA-2014-Reg-15(1)", "SEBI-Jan2025-Finfluencer-Circular"]
print(result.explanation)     # → Plain-English explanation a compliance officer can read
print(result.audit_log_id)    # → UUID for retrieving the full audit record later
```

## What's in the box (v0.1)

### Rule Packs (open-source, contributed)
- ✅ `sebi_research_analyst_2025` — SEBI RA Regulations + January 2025 finfluencer circular
- ✅ `sebi_investment_adviser` — Suitability, risk profiling, fee structure
- ✅ `sebi_stock_broker_advertising` — NSE Code of Advertisement + Feb 2026 social media disclosure
- ✅ `amfi_mfd_2025` — AMFI Guidelines for MF Distributors
- ✅ `irdai_agent_2016` — IRDAI Agent Regulations
- 🚧 `rbi_nbfc_fair_practices` — Coming in v0.2
- 🚧 `fca_consumer_duty` — UK FCA Consumer Duty
- 🚧 `mas_fair_dealing` — Singapore MAS Fair Dealing Guidelines

### Reviewers
- `ClaudeReviewer` — uses Claude Opus 4.7 (default, best for compliance reasoning)
- `OpenAIReviewer` — uses GPT-4o or newer
- `MultiModelReviewer` — runs two models in parallel and flags disagreements

### Integrations
- `agentforce_compliance.integrations.salesforce` — Apex-callable HTTPS endpoint + audit-object writer
- `agentforce_compliance.integrations.wati` — WhatsApp Business API conversation logger
- `agentforce_compliance.integrations.langgraph` — LangGraph node wrapper
- `agentforce_compliance.integrations.openai_assistants` — OpenAI Assistants tool wrapper

### Audit Storage
- In-memory (default, for testing)
- Postgres (production-recommended)
- S3 + Postgres metadata (for >30-day immutable retention)

## Architecture

```
Your AI Agent                  agentforce-compliance                Compliance Team
─────────────                  ─────────────────────                ──────────────
                                                                             
[Agent decides]  ────────►  [ComplianceReviewer.review()]   ────►  [Reviewable
                                       │                            audit log
                                       ├── Load applicable             with rule
                                       │   rules from RulePack         citations]
                                       │
                                       ├── Run Claude/OpenAI
                                       │   reasoning against
                                       │   structured rule
                                       │   decision tree
                                       │
                                       ├── Emit verdict +
                                       │   plain-English
                                       │   explanation
                                       │
                                       └── Persist audit log
```

## Real-world example: SEBI finfluencer rule enforcement

The challenge: in January 2025 SEBI prohibited registered intermediaries from any monetary or non-monetary association with unregistered finfluencers. Most AI wealth advisors trained on internet data will happily generate stock recommendations in the casual tone of a YouTube finfluencer — which is exactly what gets a registered intermediary in trouble.

`agentforce-compliance` ships a rule pack that recognizes this pattern. See `examples/sebi_finfluencer_detection.py` for a complete worked example.

## Roadmap

- **v0.1 (this release):** SEBI + AMFI + IRDAI rule packs, Salesforce Apex integration, Claude reviewer
- **v0.2 (Q3 2026):** RBI rule pack, FCA rule pack, OpenAI Assistants integration
- **v0.3 (Q4 2026):** US SEC + FINRA rule packs, multi-tenant audit storage
- **v0.4 (2027):** HIPAA rule pack, healthcare-AI integrations

## Contributing

Rule packs are the most valuable contribution. If you are a compliance officer, lawyer, or domain expert who can codify rules for your jurisdiction or industry, please open an issue or PR. Each rule pack is a JSON file plus a small Python module — no AI/ML expertise required.

See `CONTRIBUTING.md` for the rule-pack authoring guide.

## License

MIT. Use it commercially, in closed-source products, anywhere. Just don't strip the license header from the rule packs.

## Built by

[Abhay Kumar Maurya](https://www.linkedin.com/in/abhayla) — 22-year Salesforce architect, SEBI-licensed authorized person, building compliance-grade AI for Indian BFSI. Reach out: [LinkedIn DM](https://www.linkedin.com/in/abhayla) for partnerships or paid implementations.

If you're using this in production, I want to hear about it.
