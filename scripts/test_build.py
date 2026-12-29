#!/usr/bin/env python3
"""Unit tests verifying build outputs across WezTerm, Windows Terminal, VS Code, and DBeaver."""

from __future__ import annotations

import copy
import json
import re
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

            self.assertEqual(len(run1), 10)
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
                "dbeaver/vannam-dark.css",
                "dbeaver/vannam-light.css",
            }
            actual_rel = {str(p.relative_to(out_dir)) for p in run1}
            self.assertEqual(actual_rel, expected_rel)

    def test_wezterm_toml_matches_tokens(self) -> None:
        import tomllib

        dark = json.loads(build.TOKEN_PATHS["dark"].read_text(encoding="utf-8"))
        light = json.loads(build.TOKEN_PATHS["light"].read_text(encoding="utf-8"))

        for mode, data in (("dark", dark), ("light", light)):
            toml_path = build.THEMES_DIR / "wezterm" / f"vannam-{mode}.toml"
            parsed = tomllib.loads(toml_path.read_text(encoding="utf-8"))
            colors = parsed["colors"]
            canvas = data["backgrounds"]["canvas"]["hex"]

            self.assertEqual(parsed["metadata"]["name"], data["name"])
            self.assertEqual(colors["background"], canvas)
            self.assertEqual(
                colors["foreground"], data["foregrounds"]["primary"]["hex"]
            )
            self.assertEqual(colors["cursor_bg"], data["chrome"]["cursor"]["hex"])
            self.assertEqual(colors["cursor_fg"], data["chrome"]["cursorText"]["hex"])
            self.assertEqual(colors["cursor_border"], data["chrome"]["cursor"]["hex"])
            self.assertEqual(
                colors["selection_fg"], data["foregrounds"]["primary"]["hex"]
            )
            self.assertEqual(
                colors["selection_bg"],
                build.composite_over(data["backgrounds"]["selection"]["hex"], canvas),
            )
            self.assertEqual(
                colors["scrollbar_thumb"],
                build.composite_over(data["chrome"]["scrollbar"]["hex"], canvas),
            )
            self.assertEqual(colors["split"], data["chrome"]["border"]["hex"])
            self.assertEqual(
                colors["compose_cursor"], data["accents"]["primary"]["hex"]
            )

            tab_bar = colors["tab_bar"]
            self.assertEqual(tab_bar["background"], data["backgrounds"]["panel"]["hex"])
            self.assertEqual(
                tab_bar["inactive_tab_edge"], data["chrome"]["borderSubtle"]["hex"]
            )
            self.assertEqual(tab_bar["active_tab"]["bg_color"], canvas)
            self.assertEqual(
                tab_bar["active_tab"]["fg_color"], data["foregrounds"]["primary"]["hex"]
            )
            self.assertEqual(
                tab_bar["inactive_tab"]["bg_color"], data["backgrounds"]["panel"]["hex"]
            )
            self.assertEqual(
                tab_bar["inactive_tab"]["fg_color"], data["foregrounds"]["muted"]["hex"]
            )
            self.assertEqual(
                tab_bar["inactive_tab_hover"]["bg_color"],
                data["backgrounds"]["elevated"]["hex"],
            )
            self.assertEqual(
                tab_bar["inactive_tab_hover"]["fg_color"],
                data["foregrounds"]["primary"]["hex"],
            )
            self.assertEqual(
                tab_bar["new_tab"]["bg_color"], data["backgrounds"]["panel"]["hex"]
            )
            self.assertEqual(
                tab_bar["new_tab"]["fg_color"], data["foregrounds"]["muted"]["hex"]
            )
            self.assertEqual(
                tab_bar["new_tab_hover"]["bg_color"], data["accents"]["primary"]["hex"]
            )
            self.assertEqual(
                tab_bar["new_tab_hover"]["fg_color"],
                data["foregrounds"]["inverse"]["hex"],
            )

            expected_ansi = [
                data["ansi"][k]["hex"]
                for k in (
                    "black",
                    "red",
                    "green",
                    "yellow",
                    "blue",
                    "magenta",
                    "cyan",
                    "white",
                )
            ]
            expected_brights = [
                data["ansi"][k]["hex"]
                for k in (
                    "brightBlack",
                    "brightRed",
                    "brightGreen",
                    "brightYellow",
                    "brightBlue",
                    "brightMagenta",
                    "brightCyan",
                    "brightWhite",
                )
            ]
            self.assertEqual(colors["ansi"], expected_ansi)
            self.assertEqual(colors["brights"], expected_brights)

    def test_wezterm_lua_matches_tokens_and_runs_cleanly(self) -> None:
        import shutil
        import subprocess

        lua_path = build.THEMES_DIR / "wezterm" / "vannam.lua"
        lua_text = lua_path.read_text(encoding="utf-8")
        self.assertIn('["Vannam Dark"]', lua_text)
        self.assertIn('["Vannam Light"]', lua_text)

        lua_bin = shutil.which("lua")
        if not lua_bin:
            return

        dark = json.loads(build.TOKEN_PATHS["dark"].read_text(encoding="utf-8"))
        light = json.loads(build.TOKEN_PATHS["light"].read_text(encoding="utf-8"))

        script = f"""
            local M = dofile({json.dumps(str(lua_path))})
            assert(M.scheme_for_appearance("Dark") == "Vannam Dark")
            assert(M.scheme_for_appearance("DarkHighContrast") == "Vannam Dark")
            assert(M.scheme_for_appearance("Light") == "Vannam Light")
            assert(M.scheme_for_appearance("LightHighContrast") == "Vannam Light")

            local cfg_light = {{}}
            M.apply_to_config(cfg_light, {{ mode = "Light" }})
            assert(cfg_light.color_scheme == "Vannam Light")
            assert(cfg_light.color_schemes["Vannam Light"].background == {json.dumps(light["backgrounds"]["canvas"]["hex"])})
            assert(cfg_light.color_schemes["Vannam Light"].ansi[2] == {json.dumps(light["ansi"]["red"]["hex"])})
            assert(cfg_light.window_frame.active_titlebar_bg == {json.dumps(light["backgrounds"]["panel"]["hex"])})

            local cfg_dark = {{}}
            M.apply_to_config(cfg_dark, {{ mode = "dark" }})
            assert(cfg_dark.color_scheme == "Vannam Dark")
            assert(cfg_dark.color_schemes["Vannam Dark"].background == {json.dumps(dark["backgrounds"]["canvas"]["hex"])})
            assert(cfg_dark.color_schemes["Vannam Dark"].ansi[5] == {json.dumps(dark["ansi"]["blue"]["hex"])})
            assert(cfg_dark.window_frame.active_titlebar_bg == {json.dumps(dark["backgrounds"]["panel"]["hex"])})
            """
        proc = subprocess.run(
            [lua_bin, "-e", script],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)

    def test_windows_terminal_schemes_match_tokens(self) -> None:
        dark = json.loads(build.TOKEN_PATHS["dark"].read_text(encoding="utf-8"))
        light = json.loads(build.TOKEN_PATHS["light"].read_text(encoding="utf-8"))

        wt_path = build.THEMES_DIR / "windows-terminal" / "vannam-schemes.json"
        payload = json.loads(wt_path.read_text(encoding="utf-8"))

        self.assertIn("schemes", payload)
        self.assertIsInstance(payload["schemes"], list)
        self.assertEqual(len(payload["schemes"]), 2)

        by_name = {s["name"]: s for s in payload["schemes"]}
        self.assertEqual(set(by_name.keys()), {"Vannam Dark", "Vannam Light"})

        required_keys = {
            "name",
            "background",
            "foreground",
            "cursorColor",
            "selectionBackground",
            "black",
            "red",
            "green",
            "yellow",
            "blue",
            "purple",
            "cyan",
            "white",
            "brightBlack",
            "brightRed",
            "brightGreen",
            "brightYellow",
            "brightBlue",
            "brightPurple",
            "brightCyan",
            "brightWhite",
        }
        opaque_hex_re = re.compile(r"^#[0-9a-f]{6}$")

        for data in (dark, light):
            scheme = by_name[data["name"]]
            self.assertEqual(set(scheme.keys()), required_keys)
            canvas = data["backgrounds"]["canvas"]["hex"]

            for key, val in scheme.items():
                if key != "name":
                    self.assertRegex(
                        val,
                        opaque_hex_re,
                        msg=f"Windows Terminal '{data['name']}.{key}' must be opaque #rrggbb",
                    )

            self.assertEqual(scheme["background"], canvas)
            self.assertEqual(
                scheme["foreground"], data["foregrounds"]["primary"]["hex"]
            )
            self.assertEqual(scheme["cursorColor"], data["chrome"]["cursor"]["hex"])
            self.assertEqual(
                scheme["selectionBackground"],
                build.composite_over(data["backgrounds"]["selection"]["hex"], canvas),
            )

            ansi_map = {
                "black": "black",
                "red": "red",
                "green": "green",
                "yellow": "yellow",
                "blue": "blue",
                "purple": "magenta",
                "cyan": "cyan",
                "white": "white",
                "brightBlack": "brightBlack",
                "brightRed": "brightRed",
                "brightGreen": "brightGreen",
                "brightYellow": "brightYellow",
                "brightBlue": "brightBlue",
                "brightPurple": "brightMagenta",
                "brightCyan": "brightCyan",
                "brightWhite": "brightWhite",
            }
            for wt_key, token_key in ansi_map.items():
                self.assertEqual(scheme[wt_key], data["ansi"][token_key]["hex"])

    def test_dbeaver_epf_and_css_match_tokens(self) -> None:
        dark = json.loads(build.TOKEN_PATHS["dark"].read_text(encoding="utf-8"))
        light = json.loads(build.TOKEN_PATHS["light"].read_text(encoding="utf-8"))

        for mode, data in (("dark", dark), ("light", light)):
            epf_path = build.THEMES_DIR / "dbeaver" / f"vannam-{mode}.epf"
            epf_text = epf_path.read_text(encoding="utf-8")
            prefs: dict[str, str] = {}
            for line in epf_text.splitlines():
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                k, v = line.split("=", 1)
                prefs[k] = v

            self.assertEqual(prefs["file_export_version"], "3.0")
            expected_themeid = (
                "org.eclipse.e4.ui.css.theme.e4_dark"
                if mode == "dark"
                else "org.eclipse.e4.ui.css.theme.e4_default"
            )
            self.assertEqual(
                prefs["/instance/org.eclipse.e4.ui.css.swt.theme/themeid"],
                expected_themeid,
            )

            canvas = data["backgrounds"]["canvas"]["hex"]
            panel = data["backgrounds"]["panel"]["hex"]
            fg_pri = data["foregrounds"]["primary"]["hex"]

            self.assertEqual(
                prefs[
                    "/instance/org.eclipse.ui.editors/AbstractTextEditor.Color.Background"
                ],
                build.to_rgb_csv(canvas, canvas),
            )
            self.assertEqual(
                prefs[
                    "/instance/org.eclipse.ui.editors/AbstractTextEditor.Color.Foreground"
                ],
                build.to_rgb_csv(fg_pri, canvas),
            )
            self.assertEqual(
                prefs[
                    "/instance/org.eclipse.ui.editors/AbstractTextEditor.Color.SelectionBackground"
                ],
                build.to_rgb_csv(data["backgrounds"]["selection"]["hex"], canvas),
            )
            self.assertEqual(
                prefs["/instance/org.eclipse.ui.editors/currentLineColor"],
                build.to_rgb_csv(data["backgrounds"]["highlight"]["hex"], canvas),
            )

            # SQL Editor ColorDefinitions (stored in org.eclipse.ui.workbench)
            wb = "/instance/org.eclipse.ui.workbench"

            self.assertEqual(
                prefs["/instance/org.jkiss.dbeaver.core/SQLEditor.format.boldKeywords"],
                "false",
            )
            self.assertEqual(
                prefs[
                    f"{wb}/org.jkiss.dbeaver.ui.customColorOverride.org.jkiss.dbeaver.sql.editor.color.keyword.foreground"
                ],
                build.to_rgb_csv(data["syntax"]["keyword"]["hex"], canvas),
            )
            self.assertEqual(
                prefs[
                    f"{wb}/{expected_themeid}.org.jkiss.dbeaver.sql.editor.color.keyword.foreground"
                ],
                build.to_rgb_csv(data["syntax"]["keyword"]["hex"], canvas),
            )

            for sql_key, token_group, token_key in (
                ("text.background", "backgrounds", "canvas"),
                ("text.foreground", "foregrounds", "primary"),
                ("keyword.foreground", "syntax", "keyword"),
                ("string.foreground", "syntax", "string"),
                ("function.foreground", "syntax", "function"),
                ("number.foreground", "syntax", "number"),
                ("comment.foreground", "syntax", "comment"),
                ("datatype.foreground", "syntax", "type"),
                ("parameter.foreground", "syntax", "parameter"),
                ("semanticError.foreground", "diagnostics", "error"),
                ("table.foreground", "syntax", "constant"),
                ("table.alias.foreground", "syntax", "variable"),
                ("schema.foreground", "syntax", "type"),
                ("column.foreground", "syntax", "property"),
            ):
                self.assertEqual(
                    prefs[f"{wb}/org.jkiss.dbeaver.sql.editor.color.{sql_key}"],
                    build.to_rgb_csv(data[token_group][token_key]["hex"], canvas),
                )

            # Result / Data Grid should remain uncustomized (DBeaver native defaults)
            for pref_key in prefs:
                self.assertNotIn("org.jkiss.dbeaver.sql.resultset.color.", pref_key)
                self.assertNotIn(
                    "org.jkiss.dbeaver.ui.editors.data.grid.color.", pref_key
                )

            # CSS artifact
            css_path = build.THEMES_DIR / "dbeaver" / f"vannam-{mode}.css"
            css_text = css_path.read_text(encoding="utf-8")
            self.assertEqual(css_text.count("{"), css_text.count("}"))
            self.assertIn(canvas, css_text)
            self.assertIn(panel, css_text)
            self.assertIn(fg_pri, css_text)
            self.assertIn(data["accents"]["primary"]["hex"], css_text)

    def test_vscode_themes_match_tokens_and_wezterm_terminal(self) -> None:
        dark = json.loads(build.TOKEN_PATHS["dark"].read_text(encoding="utf-8"))
        light = json.loads(build.TOKEN_PATHS["light"].read_text(encoding="utf-8"))

        for mode, data in (("dark", dark), ("light", light)):
            theme_path = (
                build.THEMES_DIR
                / "vscode"
                / "themes"
                / f"vannam-{mode}-color-theme.json"
            )
            theme = json.loads(theme_path.read_text(encoding="utf-8"))

            self.assertEqual(theme["$schema"], "vscode://schemas/color-theme")
            self.assertEqual(theme["name"], data["name"])
            self.assertEqual(theme["type"], mode)
            self.assertTrue(theme["semanticHighlighting"])

            colors = theme["colors"]
            canvas = data["backgrounds"]["canvas"]["hex"]

            for key in (
                "activityBar.background",
                "sideBar.background",
                "editor.background",
                "tab.activeBackground",
                "statusBar.background",
                "gitDecoration.modifiedResourceForeground",
                "diffEditor.insertedTextBackground",
                "diffEditor.removedTextBackground",
                "editorBracketHighlight.foreground1",
                "editorError.foreground",
                "editorWarning.foreground",
                "editorInfo.foreground",
            ):
                self.assertIn(key, colors)

            self.assertEqual(colors["terminal.background"], canvas)
            self.assertEqual(
                colors["terminal.foreground"], data["foregrounds"]["primary"]["hex"]
            )
            self.assertEqual(
                colors["terminalCursor.foreground"], data["chrome"]["cursor"]["hex"]
            )
            self.assertEqual(
                colors["terminalCursor.background"],
                data["chrome"]["cursorText"]["hex"],
            )
            self.assertEqual(
                colors["terminal.selectionBackground"],
                build.composite_over(data["backgrounds"]["selection"]["hex"], canvas),
            )
            self.assertEqual(
                colors["terminal.selectionForeground"],
                data["foregrounds"]["primary"]["hex"],
            )
            self.assertEqual(colors["terminal.border"], data["chrome"]["border"]["hex"])
            self.assertEqual(
                colors["editorGutter.background"],
                data["backgrounds"]["gutter"]["hex"],
            )
            self.assertEqual(
                colors["editorLineNumber.foreground"],
                data["foregrounds"]["muted"]["hex"],
            )

            ansi_map = {
                "terminal.ansiBlack": "black",
                "terminal.ansiRed": "red",
                "terminal.ansiGreen": "green",
                "terminal.ansiYellow": "yellow",
                "terminal.ansiBlue": "blue",
                "terminal.ansiMagenta": "magenta",
                "terminal.ansiCyan": "cyan",
                "terminal.ansiWhite": "white",
                "terminal.ansiBrightBlack": "brightBlack",
                "terminal.ansiBrightRed": "brightRed",
                "terminal.ansiBrightGreen": "brightGreen",
                "terminal.ansiBrightYellow": "brightYellow",
                "terminal.ansiBrightBlue": "brightBlue",
                "terminal.ansiBrightMagenta": "brightMagenta",
                "terminal.ansiBrightCyan": "brightCyan",
                "terminal.ansiBrightWhite": "brightWhite",
            }
            for vscode_key, token_key in ansi_map.items():
                self.assertEqual(colors[vscode_key], data["ansi"][token_key]["hex"])

            all_scopes = {
                scope
                for rule in theme["tokenColors"]
                for scope in (
                    rule["scope"]
                    if isinstance(rule["scope"], list)
                    else [rule["scope"]]
                )
            }

            scope_colors = {}
            for rule in theme["tokenColors"]:
                scopes = (
                    rule["scope"]
                    if isinstance(rule["scope"], list)
                    else [rule["scope"]]
                )
                for s in scopes:
                    scope_colors[s] = rule["settings"]["foreground"]

            self.assertEqual(
                scope_colors["constant.other.table-name.sql"],
                data["syntax"]["constant"]["hex"],
            )
            self.assertEqual(
                scope_colors["constant.other.database-name.sql"],
                data["syntax"]["type"]["hex"],
            )
            self.assertEqual(
                scope_colors["storage.type.sql"],
                data["syntax"]["type"]["hex"],
            )
            self.assertEqual(
                scope_colors["constant.other.column-name.sql"],
                data["syntax"]["property"]["hex"],
            )

            for expected_scope in (
                "entity.name.function",
                "support.class.component",
                "string.quoted.docstring",
                "constant.other.table-name.sql",
                "string.quoted.double.sql",
                "support.type.property-name",
                "entity.name.tag.yaml",
                "markup.heading",
                "markup.inline.raw",
                "storage.type.sql",
                "support.function.aggregate.sql",
            ):
                self.assertIn(expected_scope, all_scopes)

            sem = theme["semanticTokenColors"]
            for sem_key in (
                "keyword",
                "function",
                "method",
                "type",
                "class",
                "interface",
                "namespace",
                "typeParameter",
                "variable",
                "variable.readonly",
                "parameter",
                "property",
                "enumMember",
                "decorator",
                "comment",
                "*.deprecated",
            ):
                self.assertIn(sem_key, sem)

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

    def test_vscode_extension_manifest_is_valid(self) -> None:
        ext_dir = build.THEMES_DIR / "vscode"
        manifest = json.loads((ext_dir / "package.json").read_text(encoding="utf-8"))

        for field in (
            "name",
            "displayName",
            "description",
            "version",
            "publisher",
            "license",
            "engines",
            "repository",
            "icon",
            "contributes",
        ):
            self.assertIn(field, manifest)

        self.assertTrue((ext_dir / manifest["icon"]).is_file())
        self.assertTrue((ext_dir / "README.md").is_file())
        self.assertTrue((ext_dir / "LICENSE").is_file())
        self.assertTrue((ext_dir / ".vscodeignore").is_file())

        themes = manifest["contributes"]["themes"]
        by_label = {entry["label"]: entry for entry in themes}
        self.assertEqual(by_label["Vannam Dark"]["uiTheme"], "vs-dark")
        self.assertEqual(by_label["Vannam Light"]["uiTheme"], "vs")
        for entry in themes:
            self.assertTrue((ext_dir / entry["path"]).is_file())


if __name__ == "__main__":
    unittest.main()
