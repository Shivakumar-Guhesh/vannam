# Vannam Semantic Color Token Schema

This document describes the canonical token schema defined in `tokens/schema.json` and how it enforces consistency across **Vannam Light** (`tokens/vannam-light.json`) and **Vannam Dark** (`tokens/vannam-dark.json`).

---

## Design Principles

1. **Identical Key Parity:** Every token group in `tokens/schema.json` sets `"additionalProperties": false` and lists all keys under `"required"`. Neither `vannam-light.json` nor `vannam-dark.json` can omit a key or introduce an unmatched key.
2. **Dual Color Representation (`hex` + `oklch`):** Each color token stores both an sRGB hex string (ready for target theme files) and an OKLCH value (used for perceptual balance and automated WCAG checks):

       {
         "hex": "#1e1e2e",
         "oklch": "oklch(0.24 0.03 280)"
       }

   - Hex values accept `#RRGGBB` or `#RRGGBBAA` (when transparency is needed, such as `selection`, `highlight`, `scrollbar`, or `accents.subtle`).
   - OKLCH values follow CSS syntax: `oklch(L C H)` or `oklch(L C H / A)`.
3. **WCAG Contrast Targets:**
   - `foregrounds.primary` against `backgrounds.canvas`: **>= 7:1** (AAA)
   - `syntax.*`, `diagnostics.*`, `diff.*`, and `ansi.*` (excluding background-matched `black`/`white` extremes where applicable) against `backgrounds.canvas`: **>= 4.5:1** (AA)

---

## Token Groups & Target Mapping

### 1. `backgrounds`
| Token | Role | VS Code | WezTerm / Windows Terminal | DBeaver |
| :--- | :--- | :--- | :--- | :--- |
| `canvas` | Main editor/terminal surface | `editor.background` | `background` | SQL editor & view background |
| `panel` | Sidebars & status bar | `sideBar.background`, `statusBar.background` | Tab bar / inactive tab | Database Navigator & Properties |
| `elevated` | Popovers, menus, modals | `editorWidget.background` | Command palette / overlay | Content assist & dialogs |
| `selection` | Selected text background | `editor.selectionBackground` | `selection_bg` / `selectionBackground` | Editor & cell selection |
| `highlight` | Active line & find matches | `editor.lineHighlightBackground` | Cursor line / search highlight | Current line highlight |

### 2. `foregrounds`
| Token | Role | VS Code | WezTerm / Windows Terminal | DBeaver |
| :--- | :--- | :--- | :--- | :--- |
| `primary` | Main text & code | `editor.foreground` | `foreground` | Primary SQL text & UI labels |
| `muted` | Secondary UI text | `editorLineNumber.foreground`, `tab.inactiveForeground` | Inactive tab text | Line numbers & secondary labels |
| `subtle` | Disabled / ghost text | `editorGhostText.foreground` | Dimmed hints | Disabled controls & placeholders |
| `inverse` | Text on solid accents | `button.foreground`, `badge.foreground` | Active badge text | Primary button text |

### 3. `chrome`
| Token | Role | VS Code | WezTerm / Windows Terminal | DBeaver |
| :--- | :--- | :--- | :--- | :--- |
| `border` | Pane & input borders | `panel.border`, `input.border` | Pane split / tab border | View borders & toolbar dividers |
| `borderSubtle` | Guides & hairlines | `editorIndentGuide.background1` | Subtle dividers | Grid lines / section dividers |
| `borderFocus` | Active focus ring | `focusBorder` | Focused pane border | Focused editor / input border |
| `cursor` | Caret / cursor fill | `editorCursor.foreground` | `cursor_bg` / `cursorColor` | SQL editor caret |
| `cursorText` | Block cursor text | `editorCursor.background` | `cursor_fg` | Caret inverted text |
| `scrollbar` | Scrollbar thumb | `scrollbarSlider.background` | `scrollbar_thumb` | Editor & tree scrollbar |

### 4. `accents`
| Token | Role | VS Code | WezTerm / Windows Terminal | DBeaver |
| :--- | :--- | :--- | :--- | :--- |
| `primary` | Brand & active UI | `textLink.foreground`, `button.background`, `activityBar.activeBorder` | Active tab accent | Links, active tab indicator |
| `secondary` | Secondary indicators | `statusBarItem.prominentBackground`, `badge.background` | Bell / indicator | Badges & secondary highlights |
| `subtle` | Soft selection wash | `list.activeSelectionBackground` | Hover/selection tint | Active navigator row tint |

### 5. `diagnostics`
| Token | Role | VS Code | WezTerm / Windows Terminal | DBeaver |
| :--- | :--- | :--- | :--- | :--- |
| `error` | Errors & failures | `editorError.foreground` | Error indicator | SQL syntax error marker |
| `warn` | Warnings | `editorWarning.foreground` | Warning indicator | SQL warning marker |
| `info` | Info & hints | `editorInfo.foreground` | Info indicator | Execution info / hints |
| `ok` | Success states | `testing.iconPassed` | Success indicator | Query success status |

### 6. `diff`
| Token | Role | VS Code | WezTerm / Windows Terminal | DBeaver |
| :--- | :--- | :--- | :--- | :--- |
| `added` | Added lines / files | `gitDecoration.addedResourceForeground`, `editorGutter.addedBackground` | *(Unused directly)* | Compare/diff added indicator |
| `modified` | Modified lines / files | `gitDecoration.modifiedResourceForeground`, `editorGutter.modifiedBackground` | *(Unused directly)* | Compare/diff modified indicator |
| `deleted` | Deleted lines / files | `gitDecoration.deletedResourceForeground`, `editorGutter.deletedBackground` | *(Unused directly)* | Compare/diff deleted indicator |

### 7. `syntax`
Covers code highlighting in **VS Code** (TextMate scopes + Semantic tokens) and SQL highlighting in **DBeaver**:
- `keyword`, `string`, `function`, `type`, `comment`, `constant`, `operator`, `number`, `variable`, `parameter`, `property`, `punctuation`, `tag`, `regex`.

### 8. `ansi`
Maps 1-to-1 to the standard 16 terminal colors used across **WezTerm**, **Windows Terminal**, and **VS Code's integrated terminal**:
- Normal (`0–7`): `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`
- Bright (`8–15`): `brightBlack`, `brightRed`, `brightGreen`, `brightYellow`, `brightBlue`, `brightMagenta`, `brightCyan`, `brightWhite`
