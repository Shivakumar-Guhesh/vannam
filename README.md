# Vannam

A unified **Light** and **Dark** color theme for **VS Code**, **DBeaver**, **WezTerm**, and **Windows Terminal**—generated from a single semantic palette.

Vannam is heavily inspired by **Monokai Soda**, pairing a neutral charcoal dark canvas (`#1a1a1a`) with a crisp, pure-white light canvas (`#ffffff`) while keeping syntax roles, UI chrome, and all 16 ANSI terminal colors consistent across every tool.

---

## Why Vannam?

Switching daily between code editors, SQL IDEs, and terminal emulators often creates jarring visual mismatches in background brightness, syntax colors, and ANSI contrast.

Vannam eliminates color drift across tools using a single-source token pipeline:

- **Canonical semantic tokens:** `tokens/vannam-dark.json` and `tokens/vannam-light.json` define identical surface, foreground, chrome, accent, diagnostic, diff, syntax, and 16 ANSI color roles in dual `hex` + `oklch` format, enforced by `tokens/schema.json`.
- **Automated contrast & distinctness checks:** A zero-dependency Python validator verifies schema parity, WCAG 2.1 contrast (`>= 7.0:1` primary text, `>= 4.5:1` accents/diagnostics, `>= 4.0:1` syntax & chromatic ANSI, `>= 3.0:1` muted UI/diff indicators), and Oklab perceptual distance (`dE_ok >= 0.055`) between normal and bright ANSI pairs.
- **Deterministic generation:** A single build script emits ready-to-use configurations for every target application with zero manual edits.

---

## Supported Applications

| Application | Artifacts | Auto Light/Dark Support | Details |
| :--- | :--- | :--- | :--- |
| **Visual Studio Code** | `themes/vscode/` (`Vannam Dark`, `Vannam Light`) | Yes (`window.autoDetectColorScheme`) | [VS Code README](themes/vscode/README.md) |
| **WezTerm** | `themes/wezterm/vannam.lua`, `*.toml` | Yes (`wezterm.gui.get_appearance()`) | [WezTerm helper](themes/wezterm/vannam.lua) |
| **Windows Terminal** | `themes/windows-terminal/vannam-schemes.json` | Yes (`colorScheme` dark/light object) | [Windows Terminal README](themes/windows-terminal/README.md) |
| **DBeaver** | `themes/dbeaver/*.epf`, `*.css` | Manual switch via `.epf` import | [DBeaver README](themes/dbeaver/README.md) |

---

## Installation

### Visual Studio Code

Install the extension locally from a packaged `.vsix` (generated in `dist/vannam-0.1.0.vsix`):

```bash
# Package the .vsix (requires Node.js/npx or @vscode/vsce)
python3 scripts/package_vscode.py

# Install into VS Code
code --install-extension dist/vannam-0.1.0.vsix
```

Or in VS Code, open the **Extensions** view → `...` menu → **Install from VSIX…** and select `dist/vannam-0.1.0.vsix`.

To switch automatically with your OS appearance, add to your VS Code `settings.json`:

```json
{
  "window.autoDetectColorScheme": true,
  "workbench.preferredDarkColorTheme": "Vannam Dark",
  "workbench.preferredLightColorTheme": "Vannam Light"
}
```

### WezTerm

#### Option A — Dynamic OS Light/Dark switching (recommended)

Copy `themes/wezterm/vannam.lua` into your WezTerm configuration directory (e.g., `~/.config/wezterm/vannam.lua`), then load it in `wezterm.lua`:

```lua
local wezterm = require("wezterm")
local config = wezterm.config_builder()
local vannam = require("vannam")

-- Auto-detects OS Dark/Light appearance
vannam.apply_to_config(config)

-- Or pin a specific mode:
-- vannam.apply_to_config(config, { mode = "dark" })
-- vannam.apply_to_config(config, { mode = "light" })

return config
```

#### Option B — Static TOML schemes

Copy `themes/wezterm/vannam-dark.toml` and `themes/wezterm/vannam-light.toml` into your WezTerm `colors/` directory and set:

```lua
config.color_scheme = "Vannam Dark" -- or "Vannam Light"
```

### Windows Terminal

1. Open Windows Terminal **Settings** (`Ctrl+,`) and click **Open JSON file** (`settings.json`).
2. Copy the `"Vannam Dark"` and `"Vannam Light"` objects from `themes/windows-terminal/vannam-schemes.json` into the `"schemes"` array of your `settings.json`.
3. Enable automatic Dark/Light switching under `"profiles.defaults"`:

```json
"profiles": {
  "defaults": {
    "colorScheme": {
      "dark": "Vannam Dark",
      "light": "Vannam Light"
    }
  }
}
```

### DBeaver

1. Open DBeaver and go to **File → Import… → General → Preferences**.
2. Browse to `themes/dbeaver/vannam-dark.epf` or `themes/dbeaver/vannam-light.epf`.
3. Ensure **Import all** is checked, click **Finish**, and restart DBeaver.

For optional Eclipse E4 workbench CSS overrides (`vannam-dark.css` / `vannam-light.css`), see [`themes/dbeaver/README.md`](themes/dbeaver/README.md).

---

## Development & Building

All validation, build, preview, and test scripts use the **Python 3.11+ standard library** with no external Python packages required.

```bash
# 1. Validate token schema, Dark/Light key parity, WCAG contrast, and ANSI distinctness
python3 scripts/validate_tokens.py

# Recompute exact OKLCH strings from hex values after editing tokens
python3 scripts/validate_tokens.py --sync-oklch

# 2. Generate all 10 theme files under themes/
python3 scripts/build.py

# Verify generated files on disk match deterministic build output (useful in CI)
python3 scripts/build.py --check

# 3. Run unit tests across all four target formats
python3 -m unittest scripts/test_build.py

# 4. Open a side-by-side Dark & Light HTML preview in your browser
python3 scripts/preview_tokens.py

# 5. Regenerate the extension icon and package dist/vannam-0.1.0.vsix (needs Node.js/npx or vsce)
python3 scripts/package_vscode.py
```

---

## Repository Structure

```text
vannam/
├── tokens/                   # Canonical schema.json, vannam-dark.json, and vannam-light.json
├── scripts/                  # Python validators, theme builders, previewer, tests, and .vsix packager
├── themes/
│   ├── vscode/               # Generated VS Code themes, icon, and extension manifest
│   ├── dbeaver/              # Generated DBeaver .epf preferences and Eclipse E4 CSS overrides
│   ├── wezterm/              # Generated WezTerm .toml schemes and vannam.lua helper
│   └── windows-terminal/     # Generated Windows Terminal schemes JSON
├── docs/                     # Token schema documentation (docs/token-schema.md)
├── dist/                     # Locally packaged .vsix extension output
├── LICENSE                   # Mozilla Public License 2.0
└── README.md                 # Project overview and installation guide
```

---

## License

Copyright (C) 2026 Shivakumar Guhesh

This Source Code Form is subject to the terms of the **Mozilla Public License, v. 2.0**. If a copy of the MPL was not distributed with this file, you can obtain one at <https://mozilla.org/MPL/2.0/>. See [LICENSE](LICENSE) for details.
