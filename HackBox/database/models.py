from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Finding:
    template_id: str
    name: str
    severity: str
    matched_at: str
    description: str = ""
    raw: str = ""

    def to_dict(self) -> dict:
        return {
            "template_id": self.template_id,
            "name": self.name,
            "severity": self.severity,
            "matched_at": self.matched_at,
            "description": self.description,
            "raw": self.raw,
        }

    @classmethod
    def from_row(cls, row: dict) -> "Finding":
        return cls(
            template_id=row.get("template_id", ""),
            name=row.get("name", ""),
            severity=row.get("severity", ""),
            matched_at=row.get("matched_at", ""),
            description=row.get("description", "") or "",
            raw=row.get("raw", "") or "",
        )


@dataclass
class ScanResult:
    id: Optional[int]
    tool: str
    target: str
    command: str
    profile: Optional[str]
    started_at: str
    finished_at: Optional[str] = None
    status: str = "running"
    findings: List[Finding] = field(default_factory=list)

    @classmethod
    def from_row(cls, row: dict) -> "ScanResult":
        return cls(
            id=row.get("id"),
            tool=row.get("tool", ""),
            target=row.get("target", ""),
            command=row.get("command", ""),
            profile=row.get("profile"),
            started_at=row.get("started_at", ""),
            finished_at=row.get("finished_at"),
            status=row.get("status", "running"),
        )
