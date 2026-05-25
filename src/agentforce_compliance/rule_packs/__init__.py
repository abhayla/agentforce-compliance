"""RulePack: a curated collection of compliance rules for a specific regime.

Rule packs are the unit of community contribution. Each pack is identified by
a stable id (e.g. 'sebi_research_analyst_2025') and bundles a set of `Rule`
objects with shared jurisdiction and effective dates.

Pack data lives in JSON files under `rule_packs/data/`. To add a new pack,
drop a JSON file there with the schema documented in CONTRIBUTING.md.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import ClassVar

from pydantic import BaseModel, Field

from ..models import Rule, Severity


class RulePackMetadata(BaseModel):
    """Metadata about a rule pack — jurisdiction, version, authority."""

    pack_id: str
    name: str
    jurisdiction: str
    regulatory_authority: str
    version: str = "0.1.0"
    source_url: str | None = None
    last_updated: str | None = None
    maintainer: str | None = None


class RulePack(BaseModel):
    """A curated collection of compliance rules for a specific regime.

    Use `RulePack.from_builtin('sebi_research_analyst_2025')` to load shipped packs,
    or `RulePack.from_json(path)` to load a custom pack from disk.
    """

    metadata: RulePackMetadata
    rules: list[Rule] = Field(default_factory=list)

    _BUILTIN_DIR: ClassVar[Path] = Path(__file__).parent / "data"

    @classmethod
    def from_builtin(cls, pack_id: str) -> "RulePack":
        """Load a rule pack shipped with the library."""
        path = cls._BUILTIN_DIR / f"{pack_id}.json"
        if not path.exists():
            available = [p.stem for p in cls._BUILTIN_DIR.glob("*.json")]
            raise ValueError(
                f"Built-in rule pack '{pack_id}' not found. Available: {available}"
            )
        return cls.from_json(path)

    @classmethod
    def from_json(cls, path: Path | str) -> "RulePack":
        """Load a rule pack from a JSON file."""
        path = Path(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls.model_validate(data)

    @classmethod
    def list_builtin(cls) -> list[str]:
        """Return the ids of all built-in rule packs."""
        if not cls._BUILTIN_DIR.exists():
            return []
        return sorted(p.stem for p in cls._BUILTIN_DIR.glob("*.json"))

    def rules_for_workflow(self, workflow_type: str | None) -> list[Rule]:
        """Return only the rules applicable to a given workflow type.

        Rules with empty `applicable_workflow_types` apply universally.
        """
        if workflow_type is None:
            return list(self.rules)
        return [
            r for r in self.rules
            if not r.applicable_workflow_types
            or workflow_type in r.applicable_workflow_types
        ]

    def blocking_rules(self) -> list[Rule]:
        """Return only the BLOCK-severity rules in this pack."""
        return [r for r in self.rules if r.severity == Severity.BLOCK]

    def __len__(self) -> int:
        return len(self.rules)
