#!/usr/bin/env python3
"""Generate an HTML side-by-side visual preview of Vannam Dark and Light tokens."""

import html
import json
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = Path("/tmp/vannam-preview.html")


def hx(data: dict, group: str, key: str) -> str:
    return data[group][key]["hex"]


def span(color: str, text: str, extra: str = "") -> str:
    return f'<span style="color:{color};{extra}">{html.escape(text)}</span>'


def render_panel(data: dict) -> str:
    bg_canvas = hx(data, "backgrounds", "canvas")
    bg_panel = hx(data, "backgrounds", "panel")
    bg_elev = hx(data, "backgrounds", "elevated")
    bg_sel = hx(data, "backgrounds", "selection")
    bg_hi = hx(data, "backgrounds", "highlight")

    fg_pri = hx(data, "foregrounds", "primary")
    fg_mut = hx(data, "foregrounds", "muted")
    fg_sub = hx(data, "foregrounds", "subtle")
    fg_inv = hx(data, "foregrounds", "inverse")

    bd = hx(data, "chrome", "border")
    bd_sub = hx(data, "chrome", "borderSubtle")
    bd_foc = hx(data, "chrome", "borderFocus")
    cur = hx(data, "chrome", "cursor")
    cur_txt = hx(data, "chrome", "cursorText")

    ac_pri = hx(data, "accents", "primary")
    ac_sec = hx(data, "accents", "secondary")
    ac_sub = hx(data, "accents", "subtle")

    d_err = hx(data, "diagnostics", "error")
    d_wrn = hx(data, "diagnostics", "warn")
    d_inf = hx(data, "diagnostics", "info")
    d_ok = hx(data, "diagnostics", "ok")

    df_add = hx(data, "diff", "added")
    df_mod = hx(data, "diff", "modified")
    df_del = hx(data, "diff", "deleted")

    kw = hx(data, "syntax", "keyword")
    st = hx(data, "syntax", "string")
    fn = hx(data, "syntax", "function")
    ty = hx(data, "syntax", "type")
    cm = hx(data, "syntax", "comment")
    cn = hx(data, "syntax", "constant")
    op = hx(data, "syntax", "operator")
    nm = hx(data, "syntax", "number")
    vr = hx(data, "syntax", "variable")
    pm = hx(data, "syntax", "parameter")
    pr = hx(data, "syntax", "property")
    pn = hx(data, "syntax", "punctuation")
    tg = hx(data, "syntax", "tag")
    rx = hx(data, "syntax", "regex")

    # Code lines (TypeScript + SQL)
    code_lines = [
        (1, "", span(cm, "// Vannam preview: TypeScript + SQL + JSX")),
        (2, df_add, span(kw, "import") + " " + span(pn, "{ ") + span(ty, "Palette") + span(pn, " } ") + span(kw, "from") + " " + span(st, "'./tokens'") + span(pn, ";")),
        (3, "", ""),
        (4, "", span(kw, "const") + " " + span(cn, "MIN_CONTRAST") + " " + span(op, "=") + " " + span(nm, "4.5") + span(pn, ";")),
        (5, df_mod, span(kw, "export function") + " " + span(fn, "buildTheme") + span(pn, "(") + span(pm, "mode") + span(pn, ": ") + span(ty, "ThemeMode") + span(pn, ") {")),
        (6, "", "  " + span(kw, "const") + " " + span(vr, "pattern") + " " + span(op, "=") + " " + span(rx, "/^#[0-9a-f]{6}$/i") + span(pn, ";")),
        (7, "", "  " + span(kw, "const") + " " + span(vr, "sql") + " " + span(op, "=") + " " + span(st, '"SELECT id, name FROM themes WHERE ok = ') + span(cn, "TRUE") + span(st, '"') + span(pn, ";")),
        (8, df_del, "  " + span(kw, "if") + " " + span(pn, "(") + span(op, "!") + span(vr, "pattern") + span(pn, ".") + span(fn, "test") + span(pn, "(") + span(vr, "hex") + span(pn, ")) {")),
        (9, "", "    " + span(fn, "reportError") + span(pn, "(") + f'<span style="color:{vr};text-decoration:underline wavy {d_err};">badHex</span>' + span(pn, ", ") + span(vr, "opts") + span(pn, ".") + span(pr, "fallback") + span(pn, ");")),
        (10, "", "  " + span(pn, "}")),
        (11, "", "  " + span(kw, "return") + " " + span(pn, "<") + span(tg, "Badge") + " " + span(pr, "active") + span(op, "=") + span(pn, "{") + span(cn, "true") + span(pn, "} />") + span(pn, ";")),
        (12, "", span(pn, "}")),
    ]

    rendered_code = []
    for num, diff_color, content in code_lines:
        row_bg = bg_hi if num == 7 else "transparent"
        gutter = f'<span style="display:inline-block;width:4px;height:16px;background:{diff_color or "transparent"};margin-right:8px;vertical-align:middle;border-radius:2px;"></span>'
        ln = f'<span style="color:{fg_sub};display:inline-block;width:20px;text-align:right;margin-right:12px;user-select:none;">{num}</span>'
        if num == 5:
            content = content.replace("buildTheme", f'<span style="background:{bg_sel};border-radius:3px;padding:0 2px;">buildTheme</span>')
        if num == 11:
            content += f'<span style="display:inline-block;width:8px;height:15px;background:{cur};color:{cur_txt};vertical-align:middle;margin-left:2px;"> </span>'
        rendered_code.append(f'<div style="background:{row_bg};padding:1px 10px;">{gutter}{ln}{content or "&nbsp;"}</div>')

    # ANSI swatches & terminal
    ansi_names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    ansi_pairs_html = ""
    for n in ansi_names:
        b = "bright" + n.capitalize()
        c_norm = hx(data, "ansi", n)
        c_bright = hx(data, "ansi", b)
        ansi_pairs_html += (
            f'<div style="display:flex;flex-direction:column;gap:4px;font-size:11px;">'
            f'<div style="display:flex;gap:4px;">'
            f'<div title="{n}: {c_norm}" style="width:28px;height:22px;background:{c_norm};border:1px solid {bd};border-radius:4px;"></div>'
            f'<div title="{b}: {c_bright}" style="width:28px;height:22px;background:{c_bright};border:1px solid {bd};border-radius:4px;"></div>'
            f'</div>'
            f'<span style="color:{fg_mut};text-align:center;">{n}</span>'
            f'</div>'
        )

    # All token swatches
    groups_html = ""
    for grp in ("backgrounds", "foregrounds", "chrome", "accents", "diagnostics", "diff", "syntax"):
        items = ""
        for k, v in data[grp].items():
            items += (
                f'<div style="display:flex;align-items:center;gap:6px;padding:4px 6px;border:1px solid {bd_sub};border-radius:6px;background:{bg_panel};">'
                f'<span style="width:16px;height:16px;border-radius:4px;background:{v["hex"]};border:1px solid {bd};flex-shrink:0;"></span>'
                f'<span style="font-size:11px;color:{fg_pri};">{k}</span>'
                f'<span style="font-size:10px;color:{fg_sub};margin-left:auto;">{v["hex"]}</span>'
                f'</div>'
            )
        groups_html += f'<div style="margin-top:10px;"><div style="font-size:11px;font-weight:700;color:{fg_mut};text-transform:uppercase;margin-bottom:4px;">{grp}</div><div style="display:grid;grid-template-columns:repeat(2,1fr);gap:5px;">{items}</div></div>'

    return f"""
    <section style="flex:1;min-width:520px;background:{bg_canvas};color:{fg_pri};border:1px solid {bd};border-radius:12px;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,0.18);">
      <header style="display:flex;align-items:center;justify-content:space-between;padding:12px 16px;background:{bg_panel};border-bottom:1px solid {bd};">
        <div>
          <strong style="font-size:16px;">{html.escape(data['name'])}</strong>
          <span style="margin-left:8px;font-size:12px;color:{fg_mut};">canvas {bg_canvas}</span>
        </div>
        <div style="display:flex;gap:8px;">
          <span style="font-size:11px;padding:3px 9px;border-radius:999px;background:{ac_pri};color:{fg_inv};font-weight:600;">Primary Accent</span>
          <span style="font-size:11px;padding:3px 9px;border-radius:999px;background:{ac_sec};color:{fg_inv};font-weight:600;">Secondary</span>
        </div>
      </header>

      <div style="display:grid;grid-template-columns:150px 1fr;border-bottom:1px solid {bd};">
        <aside style="background:{bg_panel};border-right:1px solid {bd};padding:10px;font-size:12px;">
          <div style="color:{fg_sub};font-size:10px;font-weight:700;margin-bottom:6px;">EXPLORER</div>
          <div style="padding:4px 6px;border-radius:4px;background:{ac_sub};border-left:2px solid {ac_pri};color:{fg_pri};">tokens.ts</div>
          <div style="padding:4px 6px;color:{fg_mut};">queries.sql</div>
          <div style="padding:4px 6px;color:{df_add};">+ new.json</div>
          <div style="padding:4px 6px;color:{df_mod};">~ schema.json</div>
          <div style="padding:4px 6px;color:{fg_sub};">disabled.txt</div>
          <div style="margin-top:12px;padding:6px;background:{bg_elev};border:1px solid {bd_foc};border-radius:6px;font-size:11px;">
            <div style="color:{fg_pri};font-weight:600;">Popup / Focus</div>
            <div style="color:{d_ok};">✓ OK: passed</div>
            <div style="color:{d_inf};">ℹ Info hint</div>
            <div style="color:{d_wrn};">⚠ Warning</div>
            <div style="color:{d_err};">✖ Error msg</div>
          </div>
        </aside>

        <div style="position:relative;font-family:'JetBrains Mono','Fira Code',monospace;font-size:12.5px;line-height:1.65;padding:8px 0;">
          <div style="display:flex;gap:12px;padding:0 12px 6px;border-bottom:1px solid {bd_sub};font-family:sans-serif;font-size:12px;">
            <span style="color:{fg_pri};border-bottom:2px solid {ac_pri};padding-bottom:3px;font-weight:600;">tokens.ts</span>
            <span style="color:{fg_mut};">queries.sql</span>
          </div>
          <div style="padding-top:6px;">{"".join(rendered_code)}</div>
        </div>
      </div>

      <div style="padding:12px 16px;border-bottom:1px solid {bd};font-family:'JetBrains Mono','Fira Code',monospace;font-size:12px;line-height:1.6;">
        <div style="font-family:sans-serif;font-size:11px;font-weight:700;color:{fg_mut};margin-bottom:6px;">TERMINAL &amp; 16 ANSI COLORS (normal | bright)</div>
        <div style="margin-bottom:10px;padding:8px 10px;border:1px solid {bd_sub};border-radius:6px;">
          <div>{span(hx(data,"ansi","green"), "shivakumar@vannam")} {span(hx(data,"ansi","blue"), "~/data/vannam")} {span(hx(data,"ansi","magenta"), "(main)")} $ python3 scripts/validate_tokens.py</div>
          <div>{span(hx(data,"ansi","cyan"), "[INFO]")} Checking {span(hx(data,"ansi","yellow"), "tokens/vannam-*.json")} ... {span(hx(data,"ansi","brightGreen"), "PASS")}</div>
          <div>{span(hx(data,"ansi","red"), "ERR")} {span(hx(data,"ansi","brightRed"), "BRIGHT_ERR")} | {span(hx(data,"ansi","yellow"), "WARN")} {span(hx(data,"ansi","brightYellow"), "BRIGHT_WARN")} | {span(hx(data,"ansi","blue"), "BLUE")} {span(hx(data,"ansi","brightBlue"), "BRIGHT_BLUE")} | {span(hx(data,"ansi","magenta"), "MAG")} {span(hx(data,"ansi","brightMagenta"), "BMAG")} | {span(hx(data,"ansi","cyan"), "CYAN")} {span(hx(data,"ansi","brightCyan"), "BCYAN")}</div>
          <div>{span(hx(data,"ansi","brightBlack"), "# muted comment / dim output")} &nbsp; {span(hx(data,"ansi","white"), "white")} &nbsp; {span(hx(data,"ansi","brightWhite"), "brightWhite")}</div>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:10px;">{ansi_pairs_html}</div>
      </div>

      <div style="padding:12px 16px;">
        <details open>
          <summary style="cursor:pointer;font-size:12px;font-weight:700;color:{fg_mut};">All Token Swatches</summary>
          {groups_html}
        </details>
      </div>
    </section>
    """


def main() -> None:
    dark = json.loads((ROOT / "tokens" / "vannam-dark.json").read_text(encoding="utf-8"))
    light = json.loads((ROOT / "tokens" / "vannam-light.json").read_text(encoding="utf-8"))

    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Vannam Token Preview — Dark &amp; Light</title>
  <style>
    body {{ margin: 0; padding: 20px; background: #80808022; font-family: system-ui, -apple-system, sans-serif; }}
    .wrap {{ display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start; }}
  </style>
</head>
<body>
  <div class="wrap">
    {render_panel(dark)}
    {render_panel(light)}
  </div>
</body>
</html>
"""
    OUT_PATH.write_text(doc, encoding="utf-8")
    print(f"Preview generated at: {OUT_PATH}")
    webbrowser.open(OUT_PATH.as_uri())


if __name__ == "__main__":
    main()
