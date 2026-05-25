# Contributing to agentforce-compliance

The most valuable contribution to this project is **rule packs**. If you are a compliance officer, lawyer, regulator, or domain expert who can codify rules for a jurisdiction or industry, you can add a rule pack without writing AI/ML code.

## Adding a new rule pack

1. Fork the repo and create a branch like `add-rbi-nbfc-rule-pack`.
2. Create a new JSON file under `src/agentforce_compliance/rule_packs/data/`. Name it with a stable id like `rbi_nbfc_fair_practices.json`.
3. Use the schema shown in `sebi_research_analyst_2025.json` as a reference.
4. For each rule, you must provide:
   - `id`: A stable citation (do not change it once published)
   - `title`: A one-line human-readable summary
   - `text`: The rule in plain English, with enough context for an LLM to apply it
   - `severity`: `info`, `warn`, or `block`
   - `applicable_workflow_types`: Optional list. Leave empty for universally-applicable rules.
   - `keywords`: Optional. Words that hint a rule is relevant.
5. Add a test in `tests/` that loads your pack and checks at least one rule.
6. Submit a pull request. Include a link to the official source of each rule.

## What makes a good rule

- **Atomic.** One regulatory requirement per rule, not bundles.
- **Cited.** Every rule must link to its primary source.
- **Currently in force.** Use `effective_from` and `effective_until` for time-bounded rules.
- **LLM-readable.** The `text` field should be self-contained — assume the LLM hasn't read the underlying statute.

## What we will not accept

- Rules invented to fit a product roadmap. Only published regulations.
- Rules that depend on the maintainer's judgment of "spirit" without citation.
- Vendor-specific compliance frameworks (those belong in your own private fork).

## Other contributions

- Bug fixes and test improvements: regular PRs welcome.
- New reviewer backends (e.g. for Gemini, local Llama models): open an issue first to discuss interface.
- Integrations with new platforms (Microsoft Dynamics, HubSpot, etc.): open an issue first.

## Code of conduct

Be respectful. Disagree with rules and architectures, not people.
