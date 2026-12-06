# Changelog

## 1.8.1 — 2026-12-06

- Speed up job analytics and requirement extraction by 10–19× with byte-identical output: compile the 336 technology-alias patterns and the requirement-clause patterns once at import instead of rebuilding them for every field of every job, skip an alias regex scan when a lowercase substring test already rules the alias out, and replace the O(n²) requirement de-duplication scan with a set key.
- `parse_ats.py` on a 1,142-row corpus drops from ~210 s to ~11 s and `build_workbench.py` on 1,000 jobs from ~45 s to ~4.4 s. `ats_results.json` and the embedded workbench job payload are unchanged.

## 1.8.0 — 2026-12-03

- Replace Stage 2 scoring with the JobOS v0.3 multi-dimensional model: requirement-level `MATCH/PARTIAL/GAP/UNKNOWN` valuation feeding backward-compatible `matchScore`, separate **Technical Fit** and **Hiring Readiness**, and rule-based **Application Priority**. Preferences affect priority only, never technical scores.
- Add `scripts/jobos_scoring.py` and update `evidence_score.py` to prepare requirement-by-requirement reviews and deterministically compute category scores, hard constraints, coverage confidence and recruiter verdicts. `UNKNOWN` requirements are excluded and disclosed instead of being scored as failures; hard-constraint `FAIL` remains a separate eligibility gate.
- Render the full multi-dimensional breakdown in the job detail drawer (headline metrics, six category bars, hard constraints, confidence and verdict). Existing triage/unverified scores, table badges and browser state remain unchanged.
- Consolidate the workbench from five palettes to two — Light (warm paper) and Dark (neutral charcoal with sage accent) — with recalibrated tokens at WCAG AA or better, refined component craft, and updated DESIGN.md / docs / architecture assets.
- Replace the native language, theme, freshness and score dropdowns with a keyboard-accessible custom listbox; collapse the empty daily action queue into a single inline hint; align all documentation and test contracts with the two-theme, hybrid-select model.

## 1.7.1 — 2026-11-17

- Recognize experience requirements such as “7+ years in engineering”, including lists of alternative specialties, while keeping equivalent qualifications for review and avoiding company-age claims.
- Preserve reviewed exclusion decisions with supporting evidence and preference provenance when normalizing jobs and rebuilding the workbench.

## 1.7.0 — 2026-11-17

- Add a daily action queue for due follow-ups, applications being prepared and evidence-scored jobs to review.
- Track application and follow-up dates, contacts and status history locally, with versioned JSON export and conflict-preserving restore. Existing browser notes and statuses remain readable.
- Make reports opt-in. Add centralized, change-aware backups with retention controls, a preview command and a cleanup status snapshot in the workbench.
- Write workbench and job analysis files atomically and skip unchanged data writes.

Application records remain in the current browser until exported; filesystem backup cleanup does not back them up. Automatic scheduled cleanup is configured per machine, not installed by the skill.

## 1.6.0 — 2026-10-08

- Add offline job analytics with primary track breakdown, collection-date scopes, distributions and cross-analysis. Charts share filters with the job list and support keyboard controls, three languages, five themes and mobile layouts.
- Persist evidence-backed job directions, roles and technology tags during acquisition. Expand local rules to 25 occupational categories, 78 professional tools and 29 methods/standards; preserve remote and multiple-location qualifiers.
- Add deterministic seniority and optional management exclusions, structured seniority settings, score-stage provenance and an evidence-review scoring helper. Triage and unverified scores no longer enter high-fit filters or counters. Existing scores remain visible with their verification status.
- Fix Markdown visual-form parsing for bold labels, education entries, separators and empty sections while preserving source edits. Render HTML job descriptions as inert readable text.
- Preserve Ctrl/Meta browser shortcuts and restrict configuration-save shortcuts to the configuration editor.
- Vendor offline chart/font resources with licenses; ship only explicitly fictional demonstration data.
- Add analytics, acquisition, occupation, scoring and browser regressions. Extend CI with data/scoring unit tests.

Migration: configure `[seniority] target_years_min/max` and optionally `[thresholds] max_required_years`. Complete an `evidenceAssessment` using `scripts/evidence_score.py` before publishing an evidence match score. Legacy numeric scores without complete evidence are displayed as unverified. Hard exclusions override numeric scores.
