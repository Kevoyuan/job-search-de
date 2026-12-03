# Design System: Germany Job Hunt Workbench (德国求职工作台)

> Calibrated via **Stitch Design Taste** (`labs.google/stitch`) & **GStack Design Methodology**.
> Serves as the authoritative single source of truth for semantic design tokens, component behaviors, anti-slop constraints, and theme calibrations across the workbench ecosystem.

---

## 1. Visual Theme & Atmosphere

- **Atmosphere & Mood**: A restrained, razor-sharp career cockpit engineered for high-velocity software engineers. The aesthetic bridges the tactile precision of a modern developer IDE (Linear, Raycast) with the warmth of a curated editorial studio (Notion).
- **Taste Spectrum Calibration**:
  - **Density**: `Cockpit Dense` (**8/10**): Maximum informational throughput without perceptual fatigue. Prioritizes tabular scans, sticky navigational chrome, high-density monospace badges, and dense keyboard shortcuts.
  - **Variance**: `Offset Asymmetric` (**6/10**): Balanced structural asymmetry. Left-weighted data hierarchy, responsive multi-lane kanban, and side-sheet drawer overlays.
  - **Motion**: `Fluid Spring CSS` (**6/10**): Tactile, hardware-accelerated micro-interactions. Weighty spring-physics transitions (`cubic-bezier(0.16, 1, 0.3, 1)`), physical press states (`translateY(1px)`), and perpetual micro-interaction pulse loops.

---

## 2. Color Palette & Roles

The workbench supports **exactly 2 curated palettes** — Light (`data-theme="notion"`, default) and Dark (`data-theme="dark"`). Both enforce a single primary chromatic accent with saturation strictly controlled below 80%, absolute neutral bases, zero neon glow artifacts, and strict WCAG AA contrast compliance. Pure black (`#000000`) is strictly banned. Runtime tokens live in `templates/workbench_template.html`; a **"Visual Polish"** layer at the end of the stylesheet owns the final calibrated values for both themes.

### 2.1 Light (Default: Warm Paper & Ink Workspace)
- **Warm Paper Canvas** (`#f7f6f3`): Page backdrop; cards and table containers float on `--bg-surface: #ffffff`
- **Recessed Surface** (`#f2f0ec`): Subtle wells, stat chips, table headers
- **Hover Wash** (`#ebe8e2`): Row hover and interactive fills
- **Charcoal Ink** (`#2e2d29`): Primary text (13.78:1 on white, AAA)
- **Muted Slate** (`#6f6d68`): Secondary labels, timestamps, table headers (4.54:1 AA on subtle)
- **Faint Slate** (`#6b6862`): Placeholders and faint shortcuts (5.55:1 AA on white)
- **Whisper Border** (`#e7e4de`): 1px hairline dividers
- **Strong Hairline** (`#d5d0c8`): Focused card edges and interactive borders
- **Forest Ink Accent** (`#1e5e3a`): Primary chromatic accent for CTAs, active indicators and focus rings (Saturation: 51%, 7.73:1 on white, AAA)
- **Primary Tint** (`#e9f2ec`): Focus rings, active pills, selected listbox state
- **Verified Fresh Green** (`#1aae39`, tint `#d9f3e1`): High-freshness semantic indicator
- **Active Warning Amber** (`#dd5b00`, tint `#ffe8d4`): Medium-fit and recent-active indicator
- **Forest Slate Neutral Info** (`#1d5446`, tint `#e6f0ed`): Work model tags (7.49:1 AAA)
- **Elevation**: Three-layer warm shadows (`0 1px 2px rgba(55,53,47,.04)` → `0 12px 32px -8px rgba(55,53,47,.14)`), never neon or ungrounded

### 2.2 Dark (Neutral Charcoal & Soft Sage)
- **Void Canvas** (`#121417`): Deepest dark backdrop (never pure `#000000`)
- **Surface Elevation** (`#1b1e23`): Card bodies, table rows, control bars
- **Surface Lift** (`#22262c`): Recessed wells, stat chips, table headers
- **Hover Wash** (`#2a2f37`): Row hover and interactive fills
- **High-Contrast Ink** (`#eaecef`): Primary text (14.12:1 on surface, AAA)
- **Muted Steel** (`#a5aeb9`): Secondary text, metadata, column headers (7.44:1 AA)
- **Faint Steel** (`#8a939f`): Placeholders and faint shortcuts (5.38:1 AA)
- **Hairline Rule** (`#2c313a`): 1px card and divider borders; strong variant `#3a414c`
- **Soft Sage Accent** (`#a8cdb5`): Primary chromatic accent and focus rings (9.60:1 on surface, AAA); primary CTA carries dark carbon text `#17251c`
- **Primary Tint** (`#26372e`): Focus rings and active pills
- **Semantic Green** (`#92cda3`): Verified status; **Semantic Amber** (`#dfbd82`): Active status
- **Elevation**: Layered black shadows; no glow, no glass blur

---

## 3. Typography Rules

- **Display & Headlines**:
  - **Stack**: `Geist, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`
  - **Scale**: `16px - 18px`, `font-weight: 700`, `letter-spacing: -0.015em`.
  - **Hierarchy**: Established strictly through font weight and subtle tonal value, never through screaming oversized headlines.
- **Body Text**:
  - **Stack**: Same as Display.
  - **Scale**: `13px - 14px`, `line-height: 1.5`, `font-weight: 400 - 500`.
  - **Measure**: Max 65 characters per line (`max-w-[65ch]`) for reading comfort.
- **Monospace & High-Density Tabular Data**:
  - **Stack**: `Geist Mono, JetBrains Mono, ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace`
  - **Scale**: `11px - 12px`, `font-weight: 500 - 600`.
  - **Mandatory**: `font-variant-numeric: tabular-nums` across all dates, match scores, job IDs, and metrics.
- **Typography Bans**:
  - `Inter` is BANNED in favor of `Geist` to prevent generic AI interface monotony.
  - Generic serif fonts (`Times New Roman`, `Georgia`, `Garamond`) are strictly BANNED in dashboard software UIs.

---

## 4. Component Stylings & Interaction Behaviors

- **Buttons (`.btn`)**:
  - Flat, tactile push feedback. No outer glow or ungrounded drop shadows.
  - Geometry: Strict `border-radius: var(--radius-md)` (8px), consistent across both themes. Minimum 34px control height.
  - Hover: Subtle background shift (`transform: translateY(-1px)`).
  - Active: Physical tactile depression (`transform: translateY(1px)`).
  - Focus: Dedicated `:focus-visible` ring (`2px solid var(--border-focus)`, `outline-offset: 2px`).
- **Dropdowns (`.lx` custom listbox)**:
  - Native `<select>` elements for language, theme, freshness and score are wrapped by `enhanceSelect()` into a themed listbox (`.lx-trigger` / `.lx-menu` / `.lx-option`). The native select stays in the DOM (hidden) for value storage, form semantics and `onchange` compatibility — the popup is fully owned by the design system.
  - Trigger: 34px, `--bg-surface`, hairline border, caret rotates 180deg on open. Selected option carries a check glyph and `--primary` text.
  - Keyboard: ArrowUp/ArrowDown navigate, Enter/Space select, Escape closes and returns focus to the trigger, Tab dismisses. Click-outside closes. `aria-haspopup="listbox"`, `aria-expanded`, `role="option"`, `aria-selected`.
  - Language switches re-sync option labels through `window.__lxRefresh` (called from `applyLanguage`). The compact `.kanban-status-select` remains native to preserve its dense layout.
- **Cards & Rows (`.kanban-card`, `.job-row`)**:
  - Elevation communicates semantic hierarchy. Tinted whisper shadows matching background tone.
  - Micro-motion: `will-change: transform; transition: transform 0.15s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.15s;`.
- **Inputs & Filters (`.search-input`, `.select-dropdown`)**:
  - Integrated SVG search icon, keyboard shortcut hint (<kbd>/</kbd>), and tactile clear button.
  - Label strictly above or contextual placeholder; zero floating label animations.
  - Focus state: Crisp 3px colored focus ring (`box-shadow: 0 0 0 3px var(--primary-bg)`).
- **Indicators & Micro-Interactions**:
  - **Perpetual Breathing Pulse**: High-freshness jobs feature `.status-dot-pulse` with an infinite keyframe loop (`pulse-ring 2.4s cubic-bezier(0.16, 1, 0.3, 1) infinite`).
  - **Dirty Status Dot**: Visual feedback on candidate config modifications.
- **Iconography (Open Design Standard)**:
  - Strict 14–16px geometric SVG stroke icons (`stroke-width: 1.75`, `stroke: currentColor`, `stroke-linecap: round`). Zero external CDN runtime dependencies.
- **Empty States**:
  - Composed, illustrated SVG composition paired with an explicit action button ("重置所有筛选条件"), never a broken string.

---

## 5. Layout Principles

- **Grid-First Cockpit Architecture**:
  - Max container width constrained to `1600px` centered with fluid gutters.
  - Multi-lane Kanban: 4-column desktop grid (`repeat(4, 1fr)`) -> 2-column tablet (`repeat(2, 1fr)`) -> single horizontal touch-snapping carousel (<768px).
- **No Overlapping Elements**:
  - Every element occupies its own clean spatial zone. No absolute-positioned content stacking or ungrounded floating chips.
- **Mobile-First Responsiveness (<768px)**:
  - Kanban transforms into a smooth horizontal touch-scroller (`scroll-snap-type: x mandatory`).
  - Control bar & search collapse vertically to full width.
  - Minimum touch target for all interactive elements: `44px` or accessible padding.
  - Zero horizontal page overflow (`overflow-x: hidden; max-width: 100vw;`).

---

## 6. Motion Philosophy & Spring Dynamics

- **Spring Physics Engine**: `cubic-bezier(0.16, 1, 0.3, 1)` provides weighty, organic acceleration without bouncy oscillations (`stiffness: 100, damping: 20` equivalent).
- **Hardware Acceleration**: Transitions strictly restricted to `transform` and `opacity`. Never animate `width`, `height`, `top`, `left`, or `margin`.
- **Perpetual Micro-Interactions**: Active status indicators feature infinite breathing micro-loops to signal live intelligence.
- **Performance Budget**: Zero external runtime JavaScript libraries; zero heavy CSS frameworks. 100% pure vanilla CSS variables and client-side ECMAScript.

---

## 7. Anti-Patterns (Banned AI Clichés)

- 🚫 **Banned: Cartoon Emoji Decoration**: Zero consumer emojis (🎯, 🚀, 💬, 📝, ⚙️, 🇩🇪, 🎨) in interface labels, buttons, or badge elements. All icons must be clean Open Design SVG glyphs.
- 🚫 **Banned: AI Neon Purple/Cyan Glows**: No uncalibrated gradients from `#6366f1` to `#ec4899`, no radial neon backdrops.
- 🚫 **Banned: Pure Black (`#000000`)**: Dark canvas must use off-black (`#121417`), primary text must use charcoal ink (`#2e2d29`).
- 🚫 **Banned: `Inter` Font Monotony**: Use `Geist` and `Geist Mono` for distinctive, modern software character.
- 🚫 **Banned: Generic Serifs**: No `Times New Roman`, `Georgia`, or `Garamond` in dashboard interfaces.
- 🚫 **Banned: Unchecked Outline Stripping**: Never declare `outline: none` without providing an explicit `:focus-visible` replacement.
- 🚫 **Banned: Uniform Bubbly Border-Radius**: No applying the same 16px+ border radius to every button, tag, input, and card.
- 🚫 **Banned: Centered Everything**: No centering tabular data, job titles, or column layouts. Alignment must be functional.
- 🚫 **Banned: AI Marketing Copy Slop**: No empty buzzwords like "Unlock Next-Gen Potential", "Seamless Workflow Synergy", "Elevate Your Career". Keep all copy factual and concrete.
- 🚫 **Banned: Filler UI Text**: No "Scroll to explore", "Swipe down", scroll arrows, or bouncing chevrons.
- 🚫 **Banned: Layout-Shifting Sprites**: All icons and spinners must have fixed structural dimensions.
- 🚫 **Banned: Custom Mouse Cursors**: Native cursor interaction only.
- 🚫 **Banned: Overlapping Content Stacks**: Clean spatial zones only.
- 🚫 **Banned: Oversaturated Accents**: Color saturation strictly below 80%.
- 🚫 **Banned: Fake Precision Numbers**: No artificial `99.99%` claims. Factual score metrics only.


## 8. Configuration editor ownership

- Scope: the profile, preferences and settings drawer, not the job dashboard. The existing vanilla HTML architecture and palette remain canonical. Runtime tokens live in the template stylesheet; generated workbenches inherit them.
- `parseConfigDocument`, `populateFormFromData` and `updateConfigSpan` in `templates/workbench_template.html` own all three visual editors. Parse Markdown headings/bullet fields and INI sections/keys locally. Never use model calls, remote renderers or runtime packages for configuration visualization.
- Visual mode is the default. Cards follow source order, with section navigation and an honest filled-field count. Free-form content remains editable; source mode handles structural changes. Unknown fields, Markdown fences, comments and unedited line endings must survive edits. No generated candidate facts.
- The existing `.form-input`, `.btn`, drawer, mode switch and theme variables are shared owners. Boolean settings intentionally use native select controls; OS-owned popup geometry is acceptable for the two-option control. Numeric settings use inline validation and do not overwrite the last valid value until corrected.
- Visual edits and source edits share one in-memory draft per file. Switching tabs and closing the drawer preserve drafts. Reloading/leaving warns about unsaved changes. Save uses the existing local file permission flow; without a connected folder it exports a file. Drafts containing personal data are not persisted to browser storage.
- Desktop cards use two columns; narrow screens use one. The drawer body owns scrolling, footer actions wrap, controls have 44px targets, and textareas grow with content. English, Chinese and German UI labels follow the existing language selector; source document wording is retained.
- Regression coverage: `scripts/test_config_editor.cjs` checks zero-request operation, source round trips, CRLF/comments/code fences, safe text rendering, drafts, validation and three languages at 390/1440/1728px.

### Dark (`data-theme="dark"`)

Neutral charcoal canvas `#121417`, elevated surface `#1b1e23`, muted surface `#22262c`, text `#eaecef`, secondary text `#a5aeb9`, border `#2c313a`, and soft sage accent `#a8cdb5` with dark button text `#17251c`. Preserves the default layout and fonts. Select Dark in the theme dropdown or press `2` (`1` switches back to Light); the existing local preference persists across reloads. Stored theme values outside the `notion` / `dark` allowlist fall back to Light.

## 9. Collected-job analytics

This is a product comparison tool within the existing cockpit, not a report hero.
The runtime CSS variables remain canonical (token mapping model B). The analysis
shell consumes `--font-sans`, `--text`, `--text-muted`, `--bg-surface`, `--border`,
`--border-strong`, `--border-focus` and `--radius-md` from the existing themes.
An 18px title, 22px tabular sample count and a single 44px control row preserve
the job-list density. Mobile controls reflow without changing filter semantics.

The user's explicit Lieflat Charts direction is a scoped exception to the Inter
ban: only chart cards use embedded Inter and Mono paper `#F0EFEB`, ink `#1C1C1A`,
muted `#6A6963`, grid `#DEDDD6`, and 24px card radii. The surrounding analysis
controls and matching-job links inherit the application theme. The countable
unit-stroke ranking is the analytics signature; everything around it remains
quiet and functional. No candidate scores or radar graphics are part of this view.

`templates/analytics.css` owns the scoped card tokens; `assets/vendor/lieflat-mono.js`
implements the same Mono palette for SVG marks. Chart labels render at 12px in
physical CSS pixels. SVG viewBoxes must never be enlarged to fill the page.
Distribution charts cap at 1120px and reflow labels to their measured widths.
Cross charts wrap full horizontal labels, retain circle-area counting, and scroll
within a keyboard-reachable region when the genuine matrix exceeds the viewport.
Exact-values tables have a 360px maximum scroll region and sticky headings.
No rotated or ellipsized category names, giant sample-count hero, full-width
category selector on desktop, or repeated stacked control rows.

`references/analytics.md` owns aggregation/filter behavior; the Canonical UI Map
in `references/workbench.md` owns controls. Layout measurements, label bounds,
keyboard scrolling, themes/locales and mobile evidence are verified by
`scripts/test_analytics_layout.cjs` plus the existing analytics browser test.

### Primary track view

The primary analytics view is a compact horizontal bar breakdown with one main
track per job. Use 13px full text labels, 18px bars (12px on phones), exact right-
aligned counts and 44px interactive rows. Phones wrap the meter under its label.
No animation/replay is needed. Today/latest/all scope is visible and shares filters
with the job list. Existing Mono charts remain secondary controls; missing category
and technology states are omitted from the technical cross matrix and retain their
own information-quality view.
