# Vannam

A unified **Light** and **Dark** color theme designed for **VS Code**, **DBeaver**, **WezTerm**, and **Windows Terminal**.

---

## Project Goals

Switching daily between code editors, SQL IDEs, and terminal emulators often creates jarring visual mismatches in background brightness, syntax colors, and ANSI contrast.

**Vannam** solves color drift across tools by generating every target theme from a single canonical semantic palette—providing balanced, eye-friendly Light and Dark modes tailored for long coding and database sessions:

- **Single-source token architecture:** Canonical `tokens/vannam-light.json` and `tokens/vannam-dark.json` files define surface, foreground, syntax, diagnostic, and 16 ANSI color roles in perceptually balanced OKLCH/hex values.
- **Automated contrast validation:** A TypeScript generator pipeline validates schemas and WCAG contrast ratios (`>= 7:1` for primary text, `>= 4.5:1` for syntax and ANSI colors) before emitting deterministic theme files.

---

## Supported Editors & Terminals

| Application | Output Format / Target | Status |
| :--- | :--- | :--- |
| **Visual Studio Code** | Theme JSON & installable `.vsix` extension | Planned (`v0.1`) |
| **WezTerm** | Lua / TOML color scheme | Planned (`v0.1`) |
| **Windows Terminal** | `settings.json` color scheme | Planned (`v0.1`) |
| **DBeaver** | Eclipse CSS + SQL editor preferences | Planned (`v0.1`) |

---

## Repository Structure

    vannam/
    ├── tokens/                   # Canonical Light & Dark semantic color tokens
    ├── scripts/                  # TypeScript schema/WCAG validators & theme generators
    ├── themes/
    │   ├── vscode/               # Generated VS Code theme & extension files
    │   ├── dbeaver/              # Generated DBeaver / Eclipse styling & preferences
    │   ├── wezterm/              # Generated WezTerm color scheme files
    │   └── windows-terminal/     # Generated Windows Terminal schemes
    ├── docs/                     # Installation guides, color specs, and visual QA notes
    ├── LICENSE                   # GNU General Public License v3.0
    └── README.md                 # Project overview and documentation

---

## Contributing

Contributions, contrast feedback, and bug reports are welcome!

1. Fork the repository and create a branch from `main` (e.g., `git checkout -b feat/my-change`).
2. Keep color changes centralized in `tokens/` rather than editing generated files under `themes/` directly.
3. Run schema and contrast validation scripts before opening a pull request.
4. Open a pull request describing the change and affected targets.

---

## License

Copyright (C) 2026 Shivakumar Guhesh

This project is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License v3.0** as published by the Free Software Foundation. See the [LICENSE](LICENSE) file for details.
