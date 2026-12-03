# Workbench delivery model

## Legacy single-file workbench

The existing `job-hunt-workbench.html` is a self-contained HTML/CSS/JavaScript application. It is now built deterministically from `verified_jobs.json` by `scripts/build_workbench.py`. The manual flow below describes older projects.

Current update path:

```text
ATS/Web discovery + verification + scoring
                  ↓
          report_zh.md
                  ↓
Agent converts accepted rows into JS objects
                  ↓
prepend/update const JOBS = [...] inside job-hunt-workbench.html
                  ↓
browser renders table, cards and kanban locally
```

The Agent also updates `CURRENT_VERSION`, `addedIn`, preferably `addedOn`, visible counts and footer metadata. Stable job IDs must be preserved.

Separate status path:

```text
Notion Job database
        ↓
sync_notion_status.py
        ↓
notion-status.js
        ↓
workbench status rendering
```

Browser remarks and fallback statuses live in `localStorage`; rebuilding the HTML must not overwrite them.

The “近期新增岗位” view reads `delivery.recent_search_days` from `.job-search/settings.ini` as its default rolling calendar-day window. The UI may expose a local `X`-day filter and remember that display override in `localStorage`; changing the UI filter does not rewrite project configuration. Keep the filter visible even when the selected window contains zero jobs so the user can widen it again.

Workbench interface language reads `delivery.workbench_language` (`zh`, `en` or `de`) independently from report language. A UI selector may provide a local display override, including a “follow settings” mode. Persist only that override key and do not rewrite project files from a static `file://` page. When the user changes the language through an agent command, update `settings.ini` and `preferences.md`, rerun the project configuration sync, and preserve job IDs, status values, remarks and other browser state. Stored job analysis may remain in its source/generated language until the next report/job-data regeneration; never pretend it was translated.

When localized job display text is available, keep the existing base field for backward compatibility and add `<field>Zh` / `<field>En` variants (for example `reasonZh` and `reasonEn`). English and bilingual views must fall back honestly to the stored base value when a translation is absent.


Workbench UI supports instant client-side theme switching across exactly 2 curated palettes:
- `notion` (Light, default): warm paper workspace — `#f7f6f3` canvas, `#ffffff` card surface, charcoal ink `#2e2d29`, forest accent `#1e5e3a`, soft three-layer warm shadows.
- `dark`: neutral charcoal — `#121417` canvas, `#1b1e23` surface, `#22262c` lift, `#2a2f37` hover, ink `#eaecef`, sage accent `#a8cdb5`, layered black shadows.

Both themes share the same layout, typography and component geometry; only tokens change. Runtime tokens live in `templates/workbench_template.html`, with a "Visual Polish" layer at the end of the stylesheet owning the final calibrated values. No separate theme pack is injected at build time — the generated workbench stays a single self-contained HTML file.

Theme selection is pure CSS-driven (zero LLM token consumption) and persists across page reloads in browser `localStorage`. Stored values outside the `notion` / `dark` allowlist fall back to Light; shortcuts are `1` (Light) and `2` (Dark).

### Theme verification

Verification after any theme change: run `scripts/test_workbench_browser.cjs` and
`scripts/test_analytics_layout.cjs` across both themes and all three locales.
Every foreground/background pair must meet WCAG AA (4.5:1 for normal text). The
current calibrated pairs are documented in `DESIGN.md` §2 — Light muted/subtle
4.54:1 and faint/white 5.55:1; Dark muted/surface 7.44:1 and faint/surface 5.38:1.
Do not introduce glass blur, neon glow or pure black while retuning tokens.

## Interactive candidate config editor

Workbench provides an integrated **Candidate Configuration & Preferences Drawer**:
- Reads and displays candidate facts (`profile.md`), search preferences (`preferences.md`), and deterministic thresholds (`settings.ini`).
- **File System Access API integration**: Users can click "关联本地目录" to authorize browser access to their local `.job-search/` folder. Edits made in the drawer (or through the visual form mode) can be written back directly to disk with one click (`Ctrl+S` / `Cmd+S`).
- **Graceful Fallback**: For browsers without direct File System Access (like Safari), users can export modified files or copy Markdown content to clipboard.
- **Visual Form & Source modes**: Defaults to local visual editing for all three configuration files, with section navigation, field completion counts, threshold meters, boolean controls and inline numeric validation. Markdown/INI parsing and rendering use deterministic browser code, with no model calls or token usage. Source mode shares the same draft; untouched content, unknown keys and comments are retained. Closing the drawer preserves in-memory drafts, and leaving the page warns about unsaved changes.

## Update notifications with one-click copy

Top notification banner and modal prompts display available updates alongside one-click copy buttons for upgrade commands (`/update-skill` and `npx skills update job-search-de -g`) with instant clipboard toast feedback.

## Report HTML

`report_zh.html` or another language-specific report is generated from Markdown only on explicit request by `scripts/build_html.sh --report`, then post-processed by `scripts/fix_html.py`. This is independent from the workbench.

## Deterministic architecture

```text
verified_jobs.json (job data)
candidate config (.job-search/profile.md, preferences.md, settings.ini)
              ↓
build_workbench.py + templates/workbench_template.html
              ↓
generated job-hunt-workbench.html (interactive, editable, 2 themes)
```


## Job field compatibility

The builder accepts a job list or an object containing `jobs`. It maps legacy
`fit/co/loc/mode/date/sal` to `score/company/location/workModel/datePosted/salary`.
Existing canonical fields win, including an explicit null score. Original fields,
IDs, evidence, and source JSON remain unchanged. Numeric scores from 0 through 100
are retained; missing, invalid, or out-of-range scores become null and display as
“Unrated” in all views. Unrated jobs remain visible with no score filter, are
excluded from high-fit counts/filters, and sort after scored jobs in either direction.
This adapter does not calculate or validate the evidence behind an existing score,
and does not infer freshness or role classification from legacy fields.

Regression checks: `python3 scripts/test_workbench.py` and
`node scripts/test_workbench_browser.cjs <generated-html>` (requires Playwright;
set `PLAYWRIGHT_MODULE` to its installed module path if necessary).

## Recent search results control

Always render this section above the job list. Count jobs by their `addedOn`
date within the last X local calendar days, including today. Exclude missing,
invalid, and future discovery dates; do not substitute posting dates or freshness.
Default to `[delivery].recent_search_days` (fallback 5). Accept whole numbers
1–3650 and persist the display override as `job_workbench_recent_search_days`.
“Use configured window” removes the override. Render a compact standalone card grid at the very top, before the full-list controls, with
company, title, score, location, and discovery date. Click a card for full details
and the apply link. Use five columns on wide desktop and responsive breakpoints
below that. Show two rows by default with expand/collapse.
Sort newest discovery dates first, then descending score. The main list filters
and table/kanban switch do not affect this section. Keep the section visible
when the count is zero. Older jobs and browser application state remain stored.
Every search refresh must preserve original `addedOn` for existing jobs and set
it to the discovery date for newly accepted jobs; do not renew it on each rebuild.

## Compact analysis layout

Main-list rows expand in place into two labeled panels: green for stored fit
evidence, rose for gaps and risks. Both use readable text and dark-theme variants.
On small screens they stack vertically. Filtering hides the expanded tray with
its parent job. Full details retain the same color distinction and all job data.
For rows with a validated `jobosAssessment`, the detail drawer also shows the
JobOS multi-dimensional breakdown: match score, Technical Fit, Hiring Readiness,
Application Priority, six category bars, hard constraints, coverage confidence
and recruiter verdict. Triage-only or unverified scores never render this panel.


## Collected-job tag statistics

The **Jobs / Analysis** switch adds location/industry/role/technology/work-model
counts, shares and coverage, plus location-by-role / role-by-technology matrices.
All analysis facets share main-list filters. Data contracts, unknowns, aggregation,
legacy enrichment and explicit demo builds are specified in
[analytics.md](analytics.md). Normal empty builds stay empty; use `--demo` for the
clearly labeled fictional fixture.

## Canonical UI Map

The vanilla workbench uses a themed custom listbox for the primary UI dropdowns
(language, theme, freshness, score) while keeping the native `<select>` in the
DOM for value storage, form semantics and `onchange` compatibility. The compact
`.kanban-status-select` and the configuration editor's boolean controls stay
native, with browser/OS-owned popup geometry accepted in those dense surfaces.
Buttons use the shared `.btn` recipe. SVG chart marks use the documented keyboard
button adapter in `templates/analytics.js`.

| Capability | Canonical owner | Source of truth | Allowed variants | Verification |
|---|---|---|---|---|
| Select/Listbox | `.lx` listbox (`enhanceSelect` in workbench template) for primary UI dropdowns; native select for kanban status and configuration booleans; native selects in analytics module | DESIGN.md and this contract | themed listbox with keyboard navigation / native option popup / multiple matrix display selectors | test_analytics_browser.cjs, test_workbench_browser.cjs and test_config_editor.cjs |
| Scrollbar | Platform scrollbar, global template stylesheet | Existing workbench layout | document / chart horizontal region / bounded exact-values table | test_analytics_layout.cjs keyboard scrolling and overflow |

Analytics is a local synchronous read-only projection. Empty/no-result states and
unknown categories remain distinct. No network request, mutation, permissions,
server failures or create/delete workflow is introduced. The source templates
are the audited product source; generated HTML mirrors them. Architecture docs
and historical design demos are separate documentation surfaces.

Letter/theme shortcuts only run without Ctrl, Meta or Alt. Preserve browser/OS
copy, paste, undo, tab and other combinations. Ignore IME composition and text
entry in native fields, contenteditable regions or textbox widgets. Ctrl/Meta+S
is intercepted only in the open configuration editor, without Alt or Shift.
`scripts/test_shortcuts_browser.cjs` verifies these boundaries and bare-key actions.

## Application actions

`templates/application-tracking.js` owns the today queue, versioned browser records, export/restore and detail date/contact/history controls. Existing `job_status_*` and `job_note_*` keys remain untouched and serve as fallback until a job is edited. The application JSON backup includes orphan records and has a versioned format; restore validates all records and keeps existing entries on collision. Export periodically to recover across browsers. File cleanup does not back up browser storage. Follow-up dates are local calendar dates, and the queue updates when the page renders or records change.
