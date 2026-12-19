import json
from typing import List, Optional


def parse_line(line: str) -> Optional[dict]:
    line = line.strip()
    if not line:
        return None
    try:
        data = json.loads(line)
    except json.JSONDecodeError:
        return None

    info = data.get("info", {}) or {}
    return {
        "template_id": data.get("template-id") or data.get("template_id", ""),
        "name": info.get("name", "Без назви"),
        "severity": (info.get("severity") or "unknown").lower(),
        "matched_at": data.get("matched-at") or data.get("host", ""),
        "description": info.get("description", ""),
        "raw": json.dumps(data, ensure_ascii=False),
    }


def parse_stream(text: str) -> List[dict]:
    findings = []
    for line in text.splitlines():
        finding = parse_line(line)
        if finding:
            findings.append(finding)
    return findings
