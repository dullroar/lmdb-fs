#!/usr/bin/env python3
"""Compare the full level of test-levels.toml with the hosted workflow.

Run: python3 tests/test_levels_parity.py
Uses the standard library only. It reads the workflow as text. Each `run:`
command of the workflow must be in the full level, or start with a `ci_only`
entry. The full level must have no command that the workflow does not run.
Known differences, each named in test-levels.toml:
- `python3 scripts/secret_guard.py --range` needs the pull request SHAs.
- The FUSE device check loads a kernel module on the hosted runner.
Two workflow jobs run the same command more than once. The comparison uses
sets, so a repeated command is one command.
"""
from __future__ import annotations

import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECLARATION = ROOT / "test-levels.toml"
LEVEL_KEYS = {"commands", "timeout_minutes", "exclusive", "ids", "ci_workflow", "ci_only"}
ESCALATE_KEYS = {"reason", "paths", "level", "compare_ids"}


def normal(text: str) -> str:
    return " ".join(text.split())


def workflow_commands(workflow: str) -> list[str]:
    """Return the `run:` commands of all jobs. A block scalar is one command."""
    lines = workflow.splitlines()
    commands: list[str] = []
    i = 0
    while i < len(lines):
        m = re.match(r"^(\s*)(?:- )?run:\s*(.*)$", lines[i])
        i += 1
        if not m:
            continue
        indent, value = len(m.group(1)), m.group(2).strip()
        if value[:1] in ("|", ">"):
            body = []
            while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > indent):
                body.append(lines[i])
                i += 1
            value = " ".join(body)
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if normal(value):
            commands.append(normal(value))
    return commands


def parity(data: dict, workflow: str) -> list[str]:
    """Return the differences between the full level and the workflow."""
    full = data["levels"]["full"]
    ci_only = full.get("ci_only", [])
    declared = {normal(c) for c in full["commands"]}
    ran = set(workflow_commands(workflow))
    errors = []
    for cmd in sorted(ran):
        if cmd not in declared and not any(cmd.startswith(normal(p)) for p in ci_only):
            errors.append(f"workflow runs a command that the full level lacks: {cmd}")
    for cmd in sorted(declared - ran):
        errors.append(f"full level has a command that the workflow does not run: {cmd}")
    return errors


def missing_paths(data: dict, root: Path) -> list[str]:
    """Return each escalate path whose literal part has no file or directory."""
    missing = []
    for rule in data.get("escalate", []):
        for path in rule["paths"]:
            literal = re.split(r"[*?\[]", path)[0].rstrip("/")
            if not literal or not (root / literal).exists():
                missing.append(path)
    return missing


class Parity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tomllib.loads(DECLARATION.read_text(encoding="utf-8"))
        cls.workflow = (ROOT / cls.data["levels"]["full"]["ci_workflow"]).read_text(encoding="utf-8")

    def test_keys_are_known(self):
        self.assertEqual(self.data["schema_version"], 1)
        full = self.data["levels"]["full"]
        self.assertTrue(set(full) <= LEVEL_KEYS)
        self.assertIs(full["exclusive"], True)
        self.assertTrue(full["commands"])
        self.assertGreaterEqual(full["timeout_minutes"], 30)
        self.assertNotIn("ids", full)
        for rule in self.data["escalate"]:
            self.assertTrue(set(rule) <= ESCALATE_KEYS)
            self.assertTrue(rule["reason"])
            self.assertEqual(rule["level"], "full")

    def test_repository_files_agree(self):
        self.assertEqual(parity(self.data, self.workflow), [])

    def test_workflow_commands_are_found(self):
        ran = workflow_commands(self.workflow)
        self.assertIn("bash scripts/test_docker.sh", ran)
        self.assertTrue(any(c.startswith("python3 scripts/secret_guard.py --range") for c in ran))
        self.assertTrue(any(c.startswith("if [[ ! -c /dev/fuse ]]; then") for c in ran))

    def test_escalate_paths_exist(self):
        self.assertEqual(missing_paths(self.data, ROOT), [])

    def test_missing_escalate_path_is_found(self):
        data = {"escalate": [{"paths": ["no-such-dir/**", "tests/conftest.py"]}]}
        self.assertEqual(missing_paths(data, ROOT), ["no-such-dir/**"])

    def test_changed_workflow_command_is_found(self):
        changed = self.workflow.replace("run: bash scripts/test_docker.sh", "run: bash scripts/test_docker.sh --fast")
        self.assertNotEqual(changed, self.workflow)
        errors = parity(self.data, changed)
        self.assertEqual(len(errors), 2)

    def test_new_workflow_command_is_found(self):
        changed = self.workflow + "      - run: python3 scripts/extra.py\n"
        errors = parity(self.data, changed)
        self.assertEqual(len(errors), 1)
        self.assertIn("extra.py", errors[0])

    def test_removed_workflow_command_is_found(self):
        changed = self.workflow.replace("run: python3 scripts/plan_preflight.py --all", "run: echo skipped")
        self.assertNotEqual(changed, self.workflow)
        self.assertTrue(any("plan_preflight" in e for e in parity(self.data, changed)))

    def test_ci_only_entry_is_needed(self):
        full = {**self.data["levels"]["full"], "ci_only": []}
        errors = parity({"levels": {"full": full}}, self.workflow)
        self.assertTrue(any("--range" in e for e in errors))
        self.assertTrue(any("/dev/fuse" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
