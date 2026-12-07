#!/usr/bin/env python3
"""Unit tests verifying THM-129 acceptance criteria for scripts/build.py."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build  # noqa: E402


class TestThemeBuild(unittest.TestCase):
    def test_generates_all_targets_deterministically(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            run1 = build.generate_artifacts(themes_dir=out_dir)
            run2 = build.generate_artifacts(themes_dir=out_dir)

            self.assertEqual(len(run1), 8)
            self.assertEqual(run1, run2)

            expected_rel = {
                "wezterm/vannam-dark.toml",
                "wezterm/vannam-light.toml",
                "wezterm/vannam.lua",
                "windows-terminal/vannam-schemes.json",
                "vscode/themes/vannam-dark-color-theme.json",
                "vscode/themes/vannam-light-color-theme.json",
                "dbeaver/vannam-dark.epf",
                "dbeaver/vannam-light.epf",
            }
            actual_rel = {str(p.relative_to(out_dir)) for p in run1}
            self.assertEqual(actual_rel, expected_rel)

    def test_missing_semantic_token_raises_build_error(self) -> None:
        dark = json.loads(build.TOKEN_PATHS["dark"].read_text(encoding="utf-8"))
        light = json.loads(build.TOKEN_PATHS["light"].read_text(encoding="utf-8"))

        broken_dark = copy.deepcopy(dark)
        del broken_dark["syntax"]["keyword"]

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            dark_path = tmp_dir / "vannam-dark.json"
            light_path = tmp_dir / "vannam-light.json"
            dark_path.write_text(json.dumps(broken_dark), encoding="utf-8")
            light_path.write_text(json.dumps(light), encoding="utf-8")

            with self.assertRaises(build.BuildError):
                build.generate_artifacts(
                    token_paths={"dark": dark_path, "light": light_path},
                    themes_dir=tmp_dir / "themes",
                )

    def test_placeholder_detection_fails(self) -> None:
        with self.assertRaises(build.BuildError):
            build.verify_rendered_output("test.toml", 'background = "{{canvas}}"')


if __name__ == "__main__":
    unittest.main()
