# Vannam for Windows Terminal

Single-file scheme bundle containing both **Vannam Dark** and **Vannam Light** in [`vannam-schemes.json`](./vannam-schemes.json).

## Installation

1. Open Windows Terminal **Settings** (`Ctrl+,`) and click **Open JSON file** (`settings.json`).
2. Copy the two scheme objects from the `"schemes"` array in `vannam-schemes.json` into the `"schemes"` array of your `settings.json`.
3. Set `"profiles.defaults.colorScheme"` to auto-switch with Windows Dark/Light mode:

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

> Tip: Vannam already validates WCAG contrast and Oklab distinctness across all 16 ANSI colors. Setting "adjustIndistinguishableColors": "indexed" (or "never") preserves exact Vannam hues, though "always" also works cleanly.
