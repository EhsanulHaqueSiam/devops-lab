"""Parse the JSON a lab's check.sh prints on its last line."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field


@dataclass
class CheckItem:
    name: str
    passed: bool
    message: str = ""
    hint: str = ""


@dataclass
class CheckResult:
    passed: bool
    checks: list[CheckItem] = field(default_factory=list)
    error: str = ""  # set when the checker itself could not run or misbehaved
    output: str = ""  # raw output, kept for debugging

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def failure(cls, error: str, output: str = "") -> "CheckResult":
        return cls(passed=False, error=error, output=output)


def parse_check_output(stdout: str) -> CheckResult:
    """Find the last line of stdout that is a JSON object with a "checks" list."""
    for line in reversed(stdout.strip().splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict) or not isinstance(data.get("checks"), list):
            continue
        items = []
        for raw in data["checks"]:
            if not isinstance(raw, dict) or "name" not in raw:
                return CheckResult.failure("checker returned a malformed check entry", stdout)
            items.append(
                CheckItem(
                    name=str(raw["name"]),
                    passed=bool(raw.get("passed", False)),
                    message=str(raw.get("message", "")),
                    hint=str(raw.get("hint", "")),
                )
            )
        # Never trust a bare "passed": true; every individual check must pass.
        passed = bool(items) and all(item.passed for item in items)
        return CheckResult(passed=passed, checks=items, output=stdout)
    return CheckResult.failure("checker did not print a JSON result", stdout)
