#!/usr/bin/env python3

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DAG = "proposal -> spec + design -> tasks -> apply -> verify -> archive"
PROMPT_TEXT_ONLY = (
    "Derived checkpoints are Phase 1 paste-ready text-only outputs; never claim or "
    "perform live Notion, GitHub, Medium, or other external integrations"
)


@dataclass(frozen=True)
class TextCheck:
    name: str
    path: str
    needles: tuple[str, ...]


def read_text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def run_text_check(check: TextCheck) -> list[str]:
    content = read_text(check.path)
    return [needle for needle in check.needles if needle not in content]


def load_json(path: str) -> dict:
    return json.loads(read_text(path))


def main() -> int:
    failures: list[str] = []
    checks_run = 0

    text_checks = [
        TextCheck("canonical DAG in README", "README.md", (DAG,)),
        TextCheck("canonical DAG in docs/architecture.md", "docs/architecture.md", (DAG,)),
        TextCheck("canonical DAG in docs/persistence.md", "docs/persistence.md", (DAG,)),
        TextCheck("canonical DAG in docs/sub-agents.md", "docs/sub-agents.md", (DAG,)),
        TextCheck(
            "canonical DAG in skills/_shared/persistence-contract.md",
            "skills/_shared/persistence-contract.md",
            (DAG,),
        ),
        TextCheck(
            "overlay checkpoints in README",
            "README.md",
            ("State 2.5", "State 8", "State 9", "State 10"),
        ),
        TextCheck(
            "overlay checkpoints in docs/architecture.md",
            "docs/architecture.md",
            ("State 2.5", "State 8", "State 9", "State 10"),
        ),
        TextCheck(
            "overlay checkpoints in docs/persistence.md",
            "docs/persistence.md",
            ("State 2.5", "State 8", "State 9", "State 10"),
        ),
        TextCheck(
            "overlay checkpoints in docs/sub-agents.md",
            "docs/sub-agents.md",
            ("State 2.5", "State 8", "State 9", "State 10"),
        ),
        TextCheck(
            "overlay checkpoints in examples/opencode/commands/sdd-continue.md",
            "examples/opencode/commands/sdd-continue.md",
            (
                "State 2.5",
                "State 8",
                "0, 1, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10",
            ),
        ),
        TextCheck(
            "Phase 1 text-only wording in docs/persistence.md",
            "docs/persistence.md",
            (
                "In Phase 1, the documentation layer stays text-only:",
                "they are not live integrations and do not replace the canonical artifacts",
            ),
        ),
        TextCheck(
            "Phase 1 text-only wording in docs/sub-agents.md",
            "docs/sub-agents.md",
            (
                "Phase 1 keeps every documentation-layer output as paste-ready text; no live Notion, GitHub, or Medium integration happens here",
            ),
        ),
        TextCheck(
            "Phase 1 text-only wording in examples/opencode/commands/sdd-new.md",
            "examples/opencode/commands/sdd-new.md",
            (
                "The issue draft is Phase 1 paste-ready text only. Do NOT claim a live GitHub issue was created.",
            ),
        ),
        TextCheck(
            "Phase 1 text-only wording in examples/opencode/commands/sdd-ff.md",
            "examples/opencode/commands/sdd-ff.md",
            (
                "Keep all outputs as Phase 1 structured text only; do NOT claim live Notion or GitHub actions",
            ),
        ),
        TextCheck(
            "Notion output after propose",
            "skills/sdd-propose/SKILL.md",
            ("A post-proposal Notion note",),
        ),
        TextCheck(
            "Notion output after spec",
            "skills/sdd-spec/SKILL.md",
            ("**Derived Output**: Phase 1 paste-ready Notion note",),
        ),
        TextCheck(
            "Notion output after design",
            "skills/sdd-design/SKILL.md",
            ("**Derived Output**: Phase 1 paste-ready Notion note",),
        ),
        TextCheck(
            "Notion output after tasks",
            "skills/sdd-tasks/SKILL.md",
            ("**Derived Output**: Phase 1 paste-ready Notion task board summary",),
        ),
        TextCheck(
            "task board buckets in skills/sdd-tasks/SKILL.md",
            "skills/sdd-tasks/SKILL.md",
            ("### todo", "### in_progress", "### done"),
        ),
        TextCheck(
            "task board buckets in examples/opencode/commands/sdd-ff.md",
            "examples/opencode/commands/sdd-ff.md",
            ("`todo`, `in_progress`, and `done`",),
        ),
    ]

    for check in text_checks:
        checks_run += 1
        missing = run_text_check(check)
        if missing:
            failures.append(
                f"[FAIL] {check.name}: missing {', '.join(repr(item) for item in missing)} in {check.path}"
            )
        else:
            print(f"[PASS] {check.name}")

    prompt_paths = (
        "examples/opencode/opencode.single.json",
        "examples/opencode/opencode.multi.json",
    )
    prompt_needles = (
        DAG,
        "State 2.5",
        "State 8",
        "State 9",
        "State 10",
        PROMPT_TEXT_ONLY,
    )

    for path in prompt_paths:
        checks_run += 1
        try:
            data = load_json(path)
        except json.JSONDecodeError as exc:
            failures.append(f"[FAIL] parse {path}: {exc}")
            continue
        print(f"[PASS] parse {path}")

        checks_run += 1
        prompt = data["agent"]["sdd-orchestrator"]["prompt"]
        missing = [needle for needle in prompt_needles if needle not in prompt]
        if missing:
            failures.append(
                f"[FAIL] orchestrator prompt contract in {path}: missing {', '.join(repr(item) for item in missing)}"
            )
        else:
            print(f"[PASS] orchestrator prompt contract in {path}")

    checks_passed = checks_run - len(failures)
    print(f"checks_run={checks_run} passed={checks_passed} failed={len(failures)}")

    if failures:
        print("\nFailures:")
        for failure in failures:
            print(failure)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
