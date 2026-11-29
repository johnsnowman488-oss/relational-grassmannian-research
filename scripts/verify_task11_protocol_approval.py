#!/usr/bin/env python3
"""Require the single canonical APPROVED status before Task 11 pilot execution."""
from pathlib import Path

PROTOCOL = Path(
    "docs/experiments/HLG_BABI_TASK11_ARCHITECTURE_FEASIBILITY_v1_0.md"
)


def validate_protocol_approval(protocol_path: Path = PROTOCOL) -> None:
    statuses = [
        line.strip()
        for line in protocol_path.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("**Status:**")
    ]
    if statuses != ["**Status:** APPROVED"]:
        raise SystemExit(
            f"expected exactly one APPROVED protocol status, got {statuses!r}"
        )


if __name__ == "__main__":
    validate_protocol_approval()
