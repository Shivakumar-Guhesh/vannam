# Vannam for DBeaver

Cross-platform DBeaver / Eclipse configurations generated from the canonical Vannam tokens:

- **Preferences (`.epf`):** [`vannam-dark.epf`](./vannam-dark.epf), [`vannam-light.epf`](./vannam-light.epf)
- **Eclipse E4 CSS (`.css`):** [`vannam-dark.css`](./vannam-dark.css), [`vannam-light.css`](./vannam-light.css)

## Option A — Import Preferences (`.epf`, recommended & portable)

Works identically across Windows, Linux, and macOS without modifying DBeaver's installation directory:

1. Open DBeaver and go to **File → Import…**
2. Select **General → Preferences** and click **Next**.
3. Browse to `themes/dbeaver/vannam-dark.epf` or `themes/dbeaver/vannam-light.epf`.
4. Ensure **Import all** is checked and click **Finish**.
5. Restart DBeaver when prompted so the Eclipse workbench theme (`Dark` / `Light`), SQL editor syntax colors, result grid rows, and ER diagram colors apply cleanly.

## Option B — Apply Eclipse E4 CSS overrides (optional workbench chrome polish)

If you also want exact Vannam surface/tab/tree colors on the Eclipse workbench chrome:

1. Locate DBeaver's built-in E4 CSS theme directory (`plugins/org.eclipse.ui.themes_*/css/` inside your DBeaver install) or pass a custom CSS theme via `plugin_customization.ini`.
2. Append or import `vannam-dark.css` (for Dark mode) or `vannam-light.css` (for Light mode) and restart DBeaver.

## Verification Checklist

1. **SQL Editor:** Open a `.sql` script with keywords (`SELECT`, `FROM`, `JOIN`), functions (`COUNT`), strings, numbers, comments, tables/columns, and an intentional syntax error.
2. **Result Grid:** Execute a query and verify alternating even/odd rows, column headers, `NULL` cells, selected cell highlights, and modified cell tints are legible in both Dark and Light modes.
3. **Workbench & ERD:** Switch between Dark (`vannam-dark.epf`) and Light (`vannam-light.epf`) and inspect Database Navigator, tabs, and an ER Diagram.
