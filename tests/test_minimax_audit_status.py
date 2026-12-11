#!/usr/bin/env python3
"""Tests for the bounded macOS MiniMax audit status probe."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "minimax_audit_status.py"


def load_status_module():
    spec = importlib.util.spec_from_file_location("minimax_audit_status_macos", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load minimax_audit_status.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_fixture(
    root: Path,
    *,
    zh_version: str = "1.2.3",
    en_version: str = "1.2.3",
    verifier_exit: int = 0,
    include_protocol: bool = True,
) -> None:
    (root / "scripts").mkdir(parents=True)
    (root / "references").mkdir()
    (root / "SKILL.md").write_text(
        f"---\nmetadata:\n  version: {zh_version}\n---\n",
        encoding="utf-8",
    )
    (root / "SKILL.en.md").write_text(
        f"---\nmetadata:\n  version: {en_version}\n---\n",
        encoding="utf-8",
    )
    (root / "scripts" / "verify_package.py").write_text(
        "import sys\n"
        'print("fixture verifier")\n'
        f"raise SystemExit({verifier_exit})\n",
        encoding="utf-8",
    )
    if include_protocol:
        (root / "references" / "minimax-audit-protocol.en.md").write_text(
            "# Fixture protocol\n",
            encoding="utf-8",
        )


class MiniMaxAuditStatusTests(unittest.TestCase):
    def test_packaged_files_and_skill_entrypoints(self) -> None:
        self.assertTrue(SCRIPT.is_file())
        for relative in (
            "references/minimax-audit-protocol.md",
            "references/minimax-audit-protocol.en.md",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)
        self.assertIn(
            "references/minimax-audit-protocol.md",
            (ROOT / "SKILL.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "references/minimax-audit-protocol.en.md",
            (ROOT / "SKILL.en.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "scripts/minimax_audit_status.py",
            (ROOT / "scripts" / "verify_package.py").read_text(encoding="utf-8"),
        )

    def test_status_probe_pass_and_fail_paths(self) -> None:
        module = load_status_module()
        cases = (
            ({}, "pass"),
            ({"en_version": "1.2.4"}, "fail"),
            ({"include_protocol": False}, "fail"),
            ({"verifier_exit": 1}, "fail"),
        )
        for overrides, expected in cases:
            with self.subTest(overrides=overrides):
                with tempfile.TemporaryDirectory(prefix="macos-minimax-status-") as temp:
                    base = Path(temp)
                    root = base / "package"
                    root.mkdir()
                    write_fixture(root, **overrides)
                    status = module.build_status(root, base / "work")
                self.assertEqual(status["status"], expected)
                self.assertEqual(status["source"].split(":", 1)[0], "user-observed")


if __name__ == "__main__":
    unittest.main()
