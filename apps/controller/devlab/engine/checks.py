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
    error: str = ""
    output: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def failure(cls, error: str, output: str = "") -> "CheckResult":
        return cls(passed=False, error=error, output=output)


def parse_check_output(stdout: str) -> CheckResult:
    last = stdout.rstrip().rpartition("\n")[2]
    try:
        data = json.loads(last)
    except json.JSONDecodeError:
        return CheckResult.failure("checker did not print a JSON result on the final line", stdout)
    if not isinstance(data, dict) or not isinstance(data.get("checks"), list):
        return CheckResult.failure("checker result must contain a checks list", stdout)
    if not data["checks"]:
        return CheckResult.failure("checker returned no checks", stdout)
    items = []
    for raw in data["checks"]:
        if (not isinstance(raw, dict) or not isinstance(raw.get("name"), str)
                or not raw["name"].strip() or not isinstance(raw.get("passed"), bool)):
            return CheckResult.failure("checker returned a malformed check entry", stdout)
        items.append(
            CheckItem(
                name=raw["name"],
                passed=raw["passed"],
                message=str(raw.get("message", "")),
                hint=str(raw.get("hint", "")),
            )
        )
    return CheckResult(passed=all(item.passed for item in items), checks=items, output=stdout)
