# Changelog

All notable changes to the **AskJamie™** public repository are recorded here.

## [Unreleased]

### Changed
- Brought `theme.css` level with OverKill Hill (pull request 441 there). The change fixes
  dark mode on Glee-fully. AskJamie's own colors stay as they were.
- The weekly sync from OverKill Hill now also brings in `app.js` and `mermaid-init.js`,
  and a test fails when one of them is edited here.
- Paused project services across the site: removed the Fiverr links, the BrandGuard
  conversation buttons, and the service options on the Contact page. Questions still go
  to contact@askjamie.bot. Reverting the pull request that made this change restores them.
- Brought `theme.css`, `app.js`, `mermaid-init.js` and the vendored Mermaid
  runtime level with OverKill Hill. Mermaid moves from 12.4.1 to 13.0.0.
- The search box now suggests writing, resume, decisions and clarity, and its
  button is named "Search" instead of "Open search" for screen readers.
- Universe maps keep their rounded boxes and theme colors under Mermaid 13.
- Added the OverKill Hill P³ Discord invite to the Connect list in every footer,
  after YouTube. The three sites share that server.
- Removed every link to a ChatGPT GPT or private ChatGPT project from public
  pages and templates. OpenAI retired custom GPTs on December 11, 2026 for most
  accounts and workspaces. Former links now go to `/whats-next/`.
- Reworded pages that still described the GPTs as live, in migration, or
  something a visitor could build today.
- Removed the GPT link probe (`check-public-gpt-links.py`) and its workflow. The
  GPTs are retired, and a 200 response no longer meant that a visitor could open one.
- Took the Enterprise Sleuth recipe pack and white-glove offer off the site. The
  offer is paused. Reverting the pull request that made this change restores it.
- `theme.css` is now the same file as on OverKill Hill. The site looks the same, except that a menu taller than the
  window can be scrolled, long items in the mobile menu can wrap, and at exactly 768 px the mobile menu lists its
  sub-items. Edit the file in OverKill Hill; `scripts/sync-theme-css.py` and a weekly workflow bring changes here.
- BrandGuard pages carry `data-brandguard-fonts="google"` on the `<html>` tag. It keeps the line reservations that go
  with Google Fonts, and keeps the shared file's local font policy off these pages.
- Make LF the default line ending in `.gitattributes`, so a Windows checkout read from Linux no longer shows
  unchanged files as modified. `tests/test_line_endings.py` checks it. No stored file changes its bytes.
- The live hero-style check no longer runs after a Site Validation run that skipped
  publishing because `main` had moved on. It would have compared the wrong release.

## [1.2] — 2026-05-27 — Documentation refresh & portfolio-fit audit (Task #16)

### Updated
- **`README.md`** — expanded from a 33-line marketing overview to a full
  developer reference: "What this site demonstrates" section, site structure
  tree, scripts reference, quality-gate commands, and local-dev instructions.
- **`ROADMAP.md`** — Current/Next/Shipped sections brought to v1.2 accuracy;
  v1.0 and v1.1 added to Shipped; v0.8 entry added (was previously missing);
  Next section restructured around active tasks (#5, #8–10, #13, #17, #18).
- **`llms.txt`** — added `Last-Updated: 2026-05-27` metadata line.
- **`CHANGELOG.md`** — [1.0] expanded to consolidate Tasks #11 + #12
  comprehensively; [1.1] and [1.2] entries added.

### Added
- **`assets/docs/audit-askjamie-portfolio-fit.md`** — structured per-page portfolio-fit
  audit of all 25 public pages. Each page assessed across five dimensions:
  Portfolio Role, Strength, Weakness, Risk, Required Fix. Summary scorecard:
  19 portfolio-ready · 5 partial · 0 fails. Prioritised remediation list
  (4 items). Two gaps surfaced as new tasks: #19 (About/Universe CTAs)
  and #20 (GPT placeholder buttons).
- **`about/index.html`** — new "What this site demonstrates" section (three
  card-grid) covering static-site discipline, GPT portfolio packaging, and
  agent-assisted build culture.

### Fixed
- **`scripts/audit-site.py`** — added `.agents` to `EXCLUDE_DIRS` so
  Replit skill HTML files in `.agents/skills/skill-creator/` are no longer
  scanned as site pages (was producing 23 false-positive issues).

### Validated
- `python3 scripts/audit-site.py --quiet` → 0 issues (26 HTML pages)
- `node scripts/responsive-qa.mjs --static` → 208/208 pass
- Search index rebuilt: 33 pages, 131.5 KB

---

## [1.1] — 2026-05-27 — Accessibility & semantic polish (Task #15)

### Changed
- **BrandGuard hub case-study grid** (`lens-system/okhp3-brandguard/index.html`) —
  converted `<div class="grid grid-3 brandguard-cases-grid">` to a `<ul>` with
  each of the 13 case-study cards wrapped in `<li>`. Screen readers now announce
  "list, 13 items" and navigate by card; visual layout unchanged.
- **Universe Mermaid scroll wrapper** (`universe/index.html`) — wrapped the
  `<div class="mermaid">` block in `<div class="mermaid-scroll-wrap">` to prevent
  page-wide horizontal overflow on 360–768 px viewports.
- **Search page heading order** (`search/index.html`) — added
  `<h2 class="sr-only">Search results</h2>` between the `<h1>` and the results
  area to close the h1→h3 (footer) skip that was unique to the search page.
- **`assets/css/theme.css`** — `.brandguard-cases-grid` gains `list-style:none;
  padding:0;` plus `>li{display:flex}` and `>li>.brandguard-case-card{flex:1}` so
  the flex-grid layout is visually unchanged. Added `.mermaid-scroll-wrap
  {overflow-x:auto; -webkit-overflow-scrolling:touch}`.

### Validated
- `python3 scripts/audit-site.py --quiet` → 0 issues (26 HTML pages)
- `node scripts/responsive-qa.mjs --static` → 208/208 pass
- Heading-order audit script → no skips across all 26 pages
- No generic link text ("read more", "click here") found anywhere

---

## [1.0] — 2026-05-27 — Portfolio polish milestone (Tasks #11 + #12)

This release consolidates two rounds of portfolio-readiness work. Task #11
applied baseline quality fixes; Task #12 added the homepage CTA hierarchy,
Ko-fi callout, and BFS deep-content navigation.

### Removed (Task #11)
- **Construction overlays** stripped from all 6 Lens System pages — blocking
  modals removed from publicly-linked, content-rich pages.
- **Construction-overlay dismiss logic** removed from `assets/js/app.js`.

### Fixed (Task #11)
- **BFS legal copy** (`index.html`): implied exclusivity language replaced with
  "A public-information BrandGuard™ case study focused on Builders FirstSource."
- **Copyright year static fallback**: all 33 HTML files contain `2026` as the
  default text in `#current-year-askjamie` span — JS-free display guaranteed.
- **`.grid-3` tablet breakpoint**: 2 columns at 769–1024 px (tablet),
  1 column at ≤768 px (mobile).

### Added (Task #11)
- **GA4 custom event tracking** (`app.js`): `cta_click`, `outbound_click`,
  `contact_click`, `mermaid_affiliate_click`, `search_open`, `search_submit`.
  All guarded by `typeof gtag === "function"` via `window._gtag_event()`.
- **Contact page inquiry paths** (`contact/index.html`): six labeled cards with
  subject-line tags (`[BrandGuard]`, `[Resume Representative]`,
  `[Professional Portfolio]`, `[Enterprise Sleuth]`, `[Architecture]`,
  `[Collaboration]`).
- **Footer `/search/` link** on all 28 applicable pages.
- **`scripts/responsive-qa.mjs`**: Playwright + static-fallback QA script
  (26 pages × 8 viewports = 208 checks).
- **`assets/docs/og-image-requirements.md`**: spec for 1200×630 OG images.

### Changed (Task #12)
- **Homepage CTA hierarchy** (`index.html`) — primary CTA is now the BrandGuard™
  button (`btn-primary`); Lens System button demoted to `btn-secondary`. Aligns
  the homepage hierarchy with the site's strongest portfolio signal.
- **BrandGuard demo notice order** — on all 13 BrandGuard case pages the demo
  notice block now appears at the top of `<main>` (before the hero), ensuring it
  is the first thing a visitor sees on every case study.

### Added (Task #12)
- **Ko-fi callout section** (`index.html`) — new "Support the work" section on
  the homepage with a Ko-fi CTA linking to `https://ko-fi.com/overkillhillp3`.
- **BFS page in-page navigation** (`bfs-framing-intelligent-futures/index.html`)
  — table-of-contents nav block at the top linking to all 5 major content sections,
  plus back-to-top anchor links at the close of each section.

### Validated
- `python3 scripts/audit-site.py --quiet` → 0 issues (26 HTML pages)
- `node scripts/responsive-qa.mjs --static` → 208/208 pass

---

## [0.9] — 2026-05-26 — Site Polish & Responsive QA (Task #1)

### Removed
- **Construction overlays** stripped from all 6 Lens System pages
  (`lens-system/`, `enterprise-sleuth/`, `okhp3-brandguard/`, `lego/`,
  `professional-portfolio/`, `resume-representative/`). Blocking modals
  no longer appear on publicly-linked, content-rich pages.
- **Construction-overlay dismiss logic** removed from `assets/js/app.js`
  (DOMContentLoaded bootstrap). `isAnotherOverlayOpen()` retained as a no-op stub.
- **Duplicate `.grid` declaration** removed from `assets/css/theme.css`.

### Fixed
- **BFS legal copy** (`index.html`): "built exclusively for Builders FirstSource"
  changed to "A public-information BrandGuard™ case study focused on Builders
  FirstSource."
- **Copyright year static fallback**: all 33 HTML files now contain `2026` as
  default text in `#current-year-askjamie` span.
- **`.grid-3` tablet breakpoint**: 2 columns at 769–1024 px (tablet),
  1 column at ≤768 px (mobile). Sister-site sync required.

### Added
- **GA4 custom event tracking** (`app.js`): `cta_click`, `outbound_click`,
  `contact_click`, `mermaid_affiliate_click`, `search_open`, `search_submit`.
  All guarded by `typeof gtag === "function"`.
- **Contact page inquiry paths** (`contact/index.html`): six labeled cards with
  subject-line tags (`[BrandGuard]`, `[Resume Representative]`,
  `[Professional Portfolio]`, `[Enterprise Sleuth]`,
  `[Architecture]`, `[Collaboration]`).
- **Footer `/search/` link** on all 28 applicable pages.
- **`scripts/responsive-qa.mjs`**: Playwright + static-fallback QA script
  (24 pages × 8 viewports).
- **`assets/docs/og-image-requirements.md`**: spec for 1200×630 OG images.
- **`assets/docs/audit-askjamie-2026-responsive.md`** and
  **`assets/docs/audit-askjamie-2026-replit-fixes.md`**: QA results + full fix log.

### Updated
- Search index rebuilt: 33 pages, 130.5 KB.
- Site auditor: 0 issues at close (26 HTML pages).


### Changed (repo structure)
- **Renamed `tools/` → `scripts/`** — aligns naming with the convention
  used across all three OKHP³ sites (OverKill Hill, Glee-fully Tools,
  AskJamie™). All internal self-references within each script updated.
  All documentation (replit.md, ROADMAP.md, CHANGELOG.md, INDEX.md,
  .gitignore, TEMPLATE-SYSTEM-PROMPT.md) updated in place. Auditor
  confirmed 0 issues after rename.
- **Created `assets/docs/`** — new subfolder under `assets/` for generated
  documentation assets (image usage reports, cross-reference files, and
  any other non-page reference documents produced by scripts).
- **Updated `assets/templates/TEMPLATE-SYSTEM-PROMPT.md`** — now references
  `scripts/` (not `tools/`) and includes Step 9 (create `assets/docs/`),
  reflecting current AskJamie™ structure as the canonical reference.

### Added (modern 2025/2026 baseline — security, perf, accessibility)
- **Site-wide security headers** via `<meta>` tags on all 26 pages
  (GitHub Pages can't set HTTP headers directly):
  * `<meta name="referrer" content="strict-origin-when-cross-origin">`
    — privacy default that strips path + query when navigating to a
    different origin, while still sending the bare origin for analytics.
  * `<meta http-equiv="Content-Security-Policy" content="...">` — full
    allow-list locking down every resource type:
      - `default-src 'self'` (deny by default)
      - `script-src` allows GTM (GA4) + jsdelivr (Mermaid v11 ESM
        module) + `'unsafe-inline'` (required by the 26 lazy-CSS
        `onload="this.media='all'"` handlers — documented future
        refactor opportunity)
      - `style-src` allows Google Fonts CSS + `'unsafe-inline'`
        (Mermaid generates SVG with inline `style=` attrs at runtime)
      - `font-src` Google Fonts files
      - `img-src 'self' data: https:` (permissive — brand-guard pages
        reference many third-party logos)
      - `connect-src` GA4 endpoints
      - **Hardened**: `object-src 'none'`, `base-uri 'self'`,
        `form-action 'self'` — close common XSS / clickjacking vectors.
- **Image performance** — Core Web Vitals best practice now enforced
  on every image (92 of 92 imgs explicitly declared):
  * 24 LCP-candidate images (first `<img>` inside `<main>`) marked
    `fetchpriority="high"` + `loading="eager"`.
  * 76 below-the-fold images marked `loading="lazy"`.
  * 92/92 already had `decoding="async"` (carried over from v0.7).
- **Theme-color media queries** — the legacy single
  `<meta name="theme-color" content="#2c5e6f">` on every page is now
  split into a light/dark pair using the modern `media` attribute:
  cream `#f5efe1` for `(prefers-color-scheme: light)` and the existing
  teal `#2c5e6f` for `(prefers-color-scheme: dark)`. Browser chrome
  (Android URL bar, iOS Safari, desktop PWAs) now matches the user's
  color-scheme preference, complementing the existing
  `color-scheme: light dark` declaration in `theme.css`.
- **Accessibility** — `assets/css/theme.css` now has a global
  `prefers-reduced-motion: reduce` umbrella rule that neutralises
  every animation, transition, and smooth-scroll site-wide for users
  who request reduced motion (WCAG 2.2 baseline). The pre-existing
  targeted `.brand-stripes` rule is preserved.
- **Repo standards files**:
  * `.gitignore` rewritten — comprehensive 2025 patterns covering
    OS junk (`.DS_Store`, `Thumbs.db`), editor backups (`.bak`,
    `.swp`), Python caches (`__pycache__`), Node cruft, regenerated
    artifacts (`assets/docs/audit-report.md`), and secrets (defense in
    depth). Mirrors the cruft patterns the auditor scans for.
  * `.editorconfig` — UTF-8, LF, final newline, 2-space default
    (4-space Python, tab Makefile), aligned with the existing
    codebase.
- **Tooling** — new `scripts/apply-modern-baseline.py`: idempotent
  one-shot script that applies all of the above to any HTML file.
  Safe to re-run after adding new pages — no-op when already
  upgraded.
- **Auditor** (`scripts/audit-site.py`) — four new checks lock in the
  modern baseline so future pages can't regress:
  * Every page must carry `<meta name="referrer">`.
  * Every page must carry a CSP meta tag with `default-src 'self'`.
  * Every `<img>` must declare `loading=` explicitly (lazy or eager —
    no silent defaults).
  * Quality-gate count is now **17** (13 per-page checks + 2 cross-
    file reconciliations + 2 repo-wide). All green.

### Changed (JavaScript consolidation — v0.9)
- **`assets/js/app.js`** is now the single JS entry point for all 26
  pages. Three previously separate files have been merged into it:
  * **`analytics.js`** → §0 of `app.js`: 4-line GA4 `gtag` bootstrap
    runs at the top of the module, same timing as before (`defer`).
  * **`search.js`** → §1a of `app.js`: full site-search modal
    (lazy index fetch, keyboard shortcuts, focus trap, highlighting).
    Previously dynamically injected via `loadSiteSearch()` IIFE — that
    loader is removed; the module now parses with the rest of `app.js`.
  * **`search-page.js`** → §1b of `app.js`: dedicated `/search/` page
    logic (category chips, URL `?q=` sync, result cards). Self-gates on
    `.search-page` body class — no-op on every other page.
- **`assets/js/` now contains 2 files** (down from 5):
  `app.js` (39 KB) and `mermaid-init.js` (702 B, universe page only).
- **All 26 HTML pages updated**: removed the now-redundant
  `<script defer src="/assets/js/analytics.js">` tag. `search/index.html`
  also had its `<script src="/assets/js/search-page.js" defer>` tag and
  the associated stale comment removed.
- **Net effect**: each page now makes **2 fewer JS network requests**
  (analytics.js + search.js were both fetched on every page-load; the
  lazy-loaded search.js was a deferred round-trip on first interaction).
  With one `app.js`, browsers cache the entire feature set after the
  first page and serve all subsequent navigations from cache.

### Removed (repo cruft — detritus audit)
- **`scripts/__pycache__/`** — Python bytecode cache; auto-regenerated on
  every `python3` run. Already covered by `.gitignore`.
- **`askjamie-replit-theme.json`** and **`askjamie-replit-theme-guide.md`** —
  Replit IDE "Manage app themes" panel artifacts from v0.2. Zero
  references in codebase; not served to the website; superseded by the
  site's own `theme.css`.
- **`AUDIT-REPORT.md`** (root) — v1.0 historical audit snapshot (May 3
  morning). All findings closed. The live regenerated output is
  `assets/docs/audit-report.md`; root copy was stale redundancy.
- **`AUDIT-ASKJAMIE-FINAL.md`** (root) — v2.0 "Maximum Replit Audit
  Prompt" snapshot (May 3). All findings closed; no ongoing use.
- **`scripts/restructure-theme.py`** — One-shot theme.css section-reorder
  script (v0.4). Its own docstring states *"Re-running…will fail"*.
  Migration was completed, the `.bak` safety copies were deleted in the
  same round; the script can never run again safely.
- **`scripts/generate-templates.py`** — One-shot Phase 13 template
  generator. All 9 template files in `assets/templates/` were written
  and are manually maintained going forward; re-running would overwrite
  those edits. The 10 "references" were all `Generator:` header
  comments inside the template files themselves.
- Deleted `assets/css/theme.css.bak` and
  `assets/css/theme.css.pre-reorder.bak` — leftover safety copies from
  the v0.4 theme restructure (May 2). 90 KB each, no longer referenced.

### Changed (search index rebuilt)
- Regenerated `assets/data/search-index.json` so it reflects today's
  edits to the 13 BrandGuard case pages and `universe/index.html`.
  33 pages indexed, 128.6 KB.

### Added (auditor preventive guards)
- `scripts/audit-site.py` — five new checks total:
  * **Duplicate id** — flags any `id="..."` appearing more than once
    on a single page (breaks anchor nav, `querySelector`, screen-reader
    landmarks).
  * **Broken in-page anchor** — flags any `href="#foo"` whose target
    `id="foo"` does not exist on the same page.
  * **og:image existence** — when `og:image` points to askjamie.bot,
    the URL-decoded path must resolve to a real file on disk. Catches
    social cards that would 404 when shared on LinkedIn / X / Slack.
  * **Repo cruft scan** — flags `.bak`, `.orig`, `.swp`, `.DS_Store`,
    `Thumbs.db`, and `~` files anywhere in production directories.
    Caught the two stale `theme.css.*.bak` files this round.
  * **Search-index freshness** — flags any HTML file modified after
    `search-index.json` was last built, with a prompt to rebuild.
    Catches the exact drift we hit this round (13 case pages newer
    than the index).
  All five pass clean on the current repo.

### Added (Mermaid affiliate referral)
- `universe/index.html` — added a centered referral note directly under
  the Mermaid universe diagram: *"Diagram rendered with Mermaid.js.
  **Try Mermaid.AI →** if you want to explore the syntax yourself."*
  The link points to the OKH affiliate URL
  `https://mermaidchart.cello.so/UhVlNtC2MlS`, opens in a new tab with
  `noopener noreferrer`, and is styled in the official Mermaid hot pink
  **#FF3670** (hover **#ff6b95**) — matching the OverKill Hill
  reference page (`writings/first-diagram-is-a-liar`).
- `assets/css/theme.css` — new reusable `.mermaid-referral-note` and
  `a.mermaid-referral-link` rules so the same pattern works on any
  future AskJamie page that embeds Mermaid.
- `scripts/audit-site.py` — new per-page check: any page containing
  `<pre class="mermaid">` must also carry the `mermaidchart.cello.so`
  link **and** the `mermaid-referral-link` class. Prevents future
  Mermaid pages from shipping without the affiliate link.

### Added (llms.txt sync)
- `llms.txt` — added the `/search/` page entry. It was already in
  `sitemap.xml` but missing from `llms.txt` (caught by a sitemap ↔
  llms diff during a final pre-push sweep).

### Changed
- Bumped `dateModified` to `2026-05-03` in the `Article` JSON-LD on all
  13 BrandGuard case pages (they were materially updated today by the
  v0.7 demo-notice + theme-color sweep).

### Added (image audit)
- `assets/docs/image-usage-report.md` — generated report cross-referencing
  every file under `assets/img/` against every HTML / CSS / JS / JSON /
  MD / XML / webmanifest in the repo. Result: 120 image files on disk,
  45 referenced, **75 unreferenced**. Report-only — no files removed,
  pending cross-check against off-repo uses (sister sites, social
  cards, marketing materials).

### Added (Phase 13 — template library)
- `/assets/templates/` directory with **9 templates**, one per Page Type:
  `template--homepage.html`, `template--interior-single.html`,
  `template--interior-form.html`, `template--hub.html`,
  `template--lens-detail.html`, `template--case-study.html`,
  `template--error.html`, `template--holding.html`,
  `template--utility.html`. Each follows the Phase 13 rules:
  full-fidelity copy of the representative production page with
  page-specific content swapped to `[[DOUBLE-BRACKET]]` tokens, a
  template header comment block at the top, and section-level comments
  above every `<section>` inside `<main>`.
- `scripts/generate-templates.py` — deterministic generator. Tokenises
  meta tags (title, description, OG, Twitter, canonical), clears
  JSON-LD bodies to a placeholder, replaces hero/section/card
  text with named tokens, and tokenises non-shared images (nav and
  footer logos preserved as Rule 5 exceptions).
- `/assets/templates/INDEX.md` — full Page-Type → template mapping
  for all 26 HTML files, plus token reference table and
  "Adding a New Template" workflow.
- `scripts/audit-site.py` — `templates/` added to `EXCLUDE_DIRS` so the
  auditor skips token-bearing template files.

### Planned
- Expand Lens System with additional BrandGuard™ case studies
- Create landscape (1200×630) OG images for optimal social card display
- Audit and prune the ~85 unused brand image variants
- Mirror v0.7 shared-asset changes (`theme.css`, `scripts/audit-site.py`)
  into OverKill Hill and Glee-fully repos

## [v0.7 — 2026-05-03] — Audit-tooling, BG demo notice, hero CTA cluster

See `AUDIT-ASKJAMIE-FINAL.md` at the repo root for the full v2.0 cycle
write-up.

### Added
- **`scripts/audit-site.py`** — reproducible static-site auditor. Walks
  every `.html` file in the repo and reports per-page issues
  (title/description length, missing canonical, missing OG fields,
  image alt/width/height, `target=_blank` links missing
  `rel="noopener noreferrer"`, known placeholders, wrong `theme-color`),
  plus sitemap ↔ disk and search-index ↔ disk reconciliation.
  Writes `assets/docs/audit-report.md`. Current run: **0 issues**.
- **Reusable BrandGuard™ demo notice block** injected above `</main>`
  on all 13 BrandGuard case-study pages, plus `.brandguard-demo-notice`
  CSS in the ASKJAMIE tier of `theme.css`. The notice clarifies the
  case is a public-information demonstration, not an endorsement, and
  links to `/legal/`.
- **Multi-CTA homepage hero cluster** — replaces the single
  "Open Résumé Representative" button with three buttons:
  Explore the Lens System (primary), See BrandGuard™ in action,
  Talk with Jamie. Hero-actions container is now `flex-wrap` so the
  cluster stacks on narrow viewports.
- **`AUDIT-ASKJAMIE-FINAL.md`** — v2.0 cycle deliverable.

### Fixed
- **Four broken internal links** in the BrandGuard hub
  ("Part of the AskJamie portfolio" section) repaired:
  `/resume-representative/`, `/professional-portfolio/`,
  `/enterprise-sleuth/`, and `/bfs-framing-intelligent-futures/` all
  pointed at non-existent root-level paths. Now correctly prefixed
  with `/lens-system/` (and `/lens-system/okhp3-brandguard/` for BFS).
- **Site-wide `theme-color` sweep** — 16 pages had dark-template
  leftovers (`#0f172a`, `#111827`, `#1e40af`, `#1f2937`, `#c46a2c`)
  or brand-of-the-page colors (`#006241` Starbucks, `#d4002a` Coca-Cola,
  `#2d6f7e` LVMH). All now resolve to the AskJamie brand teal `#2c5e6f`
  for consistent address-bar tinting.
- **"Discount Tires" → "Discount Tire"** typo fix in
  `universe/index.html` Mermaid diagram (label `BRG10`).
- **README** — "Resume Representative" → "Résumé Representative" for
  spelling consistency with the on-site copy.

## [v0.6 — 2026-05-03] — Search + full-site audit pass

See `AUDIT-REPORT.md` at the repo root for the full per-issue breakdown.

### Added
- **Dedicated `/search/` page** matching the OverKill Hill pattern: hero
  banner, big input, live result count, category-filter chips, and large
  result cards with category pill, URL crumb, title, and snippet with
  highlighted matches. Reads the existing
  `/assets/data/search-index.json` (no re-indexing required); the existing
  modal/overlay search continues to work site-wide.
- New `assets/js/search-page.js` (page logic only; coexists with the
  overlay's `search.js`), `.search-page` styles appended to `theme.css`,
  and `/search/` added to `sitemap.xml`.
- Deep-linkable `?q=...` query param on the search page.
- **`#fit` "Where it fits" section** on the homepage — three-card grid
  positioning AskJamie™ alongside OverKill Hill P³™ and Glee-fully PT™.
  Resolves a long-standing dead nav anchor.
- **Expanded `about/index.html`** — three new card-grid sections
  ("Who Jamie is", "What AskJamie™ is not", "Who this is for") in the
  established brand voice. Page now matches the depth of `lens-system/`.
- **Expanded `legal/index.html`** — added Trademarks, BrandGuard™
  disclaimer (public-data only / not impersonation), Privacy (GA4 only,
  no first-party cookies), and Terms-of-use sections. Stamped
  "Last updated: 2026-05-03".
- **`.btn-disabled` CSS** for non-interactive "Coming soon" CTAs.

### Fixed
- **JSON-LD `SearchAction` lie repaired site-wide.** 18 pages declared
  `target: https://askjamie.bot/?s={search_term_string}` — a pattern the
  site never implemented. Rewritten to point at the new `/search/` page
  with the correct `?q=` parameter.
- **`index.html`** "View this milestone" anchor was missing `href` —
  now points at the BFS BrandGuard case study.
- **Two placeholder GPT URLs** (`ASK-JAMIE-GPT-ID-HERE`) in
  `lens-system/index.html` and `under-construction.html` converted to
  non-link "Coming soon" buttons (`role="link"`, `aria-disabled="true"`).
- **Defer/aria shortcut fix on the dedicated search page** — global
  `/` and `Cmd+K` now focus the page input on `/search/` instead of
  popping the overlay on top of it.
- **Highlight token ordering** in `search-page.js` — sort tokens
  longest-first so a shorter token doesn't match inside the `<mark>`
  tag of a longer one (e.g. "brand" inside "brandguard").
- **`P3` → `P³`** in keyword metas across 6 pages. Body copy already
  used the correct superscript.

### Removed
- **Dead Ko-fi overlay-widget script** removed from 8 pages — the
  `kofiWidgetOverlay.draw(...)` config call was never present, so the
  third-party download had no visible effect. Ko-fi link in the footer
  Connect column remains.
- **Unused `mermaid-init.js` script tags** removed from 22 pages that
  have no `<pre class="mermaid">` blocks. Now loaded only on
  `universe/index.html` (the one page with a real diagram).

### Security
- **`rel="noopener noreferrer"`** on every external `target="_blank"`
  link site-wide (**101 occurrences** — initial `sed` pass caught 34 in
  the footer Connect column; a broader Perl regex pass caught the
  remaining 67 inside the 13 BrandGuard case-study pages and a few
  others). `noreferrer` blocks referrer leakage and implies `noopener`.

### Accessibility
- "Coming soon" CTA semantics fixed on `lens-system/index.html` and
  `under-construction.html`. Original draft used a
  `<span role="link" aria-disabled="true">` (announces interactive link
  semantics on a non-interactive element). Replaced with the correct
  `<button type="button" disabled aria-disabled="true">` so screen
  readers announce a real disabled control.

### PWA / manifest
- **`site.webmanifest` colors** corrected from a leftover dark-mode
  template (`#111827` / `#020617`) to the actual brand palette
  (`theme_color: #2c5e6f` muted teal, `background_color: #f5efe1` cream).
  PWA splash will no longer flash black on install.

### Tooling
- **Search index rebuilt** (`scripts/build-search-index.py`) to capture
  the new `#fit` section and the expanded About / Legal copy.
  Now 101.7 KB / 24 pages.
- **`sitemap.xml` `<lastmod>`** bumped to 2026-05-03 on every page that
  changed.

## [v0.5 — 2026-05-02] — Showpiece pass

### Added
- **Built-with-Replit footer credit** on every page (25 / 25). Left-aligned
  "Built with **Replit**" badge in brand orange (`#f26207`, hover `#ff7a2a`)
  pointing at the OverKill Hill P³ Replit referral link
  (`https://replit.com/refer/overkillhillp3/`); copyright stays optically
  centred via a flex-row layout with a same-width spacer on the opposite
  side.
- **`llms.txt`** at the project root — the emerging convention for guiding
  LLM crawlers / AI agents.  Points at every canonical URL in the site
  (core pages, Lens System GPTs, all 13 BrandGuard case studies).
- **Article JSON-LD** on every BrandGuard case study page (13 pages):
  headline, description, image, `datePublished` / `dateModified`,
  publisher / author, `inLanguage`, `mainEntityOfPage`.
- **BreadcrumbList JSON-LD** on every inner page (22 pages — all except
  homepage, 404, and under-construction).
- **`<link rel="preconnect" href="https://www.googletagmanager.com">`**
  added on all 25 pages so the GA4 handshake starts in parallel with the
  fonts handshake.
- **All 13 BrandGuard cases grid** on the BrandGuard hub
  (`lens-system/okhp3-brandguard/`).  Resolves the 4 previously
  orphaned cases (`coca-cola`, `dollar-general`, `lego`, `mathews-archery`)
  and surfaces all 12 previously-unused `Company Logos/*.png` assets.

### Changed
- **21 over-length meta descriptions tightened** to ≤165 chars (longest was
  `lego` at 299 → 148).  Mirrored to `og:description` and
  `twitter:description` on every page.
- **2 over-length titles tightened** to ≤70 chars (`enterprise-sleuth`
  80 → 70; `okhp3-brandguard/index` 75 → 64).  Mirrored to `og:title` and
  `twitter:title`.
- **78 `<img>` elements** gained `decoding="async"`; 7 below-the-fold
  images gained `loading="lazy"` (the first 2 images per page — usually
  the LCP candidates — were intentionally left eager).
- **`sitemap.xml`** rewritten with `<lastmod>2026-05-02</lastmod>` on every
  URL (the original sitemap had no `<lastmod>` tags at all).

### Fixed
- **`scripts/build-search-index.py`** — body excerpts were silently empty for
  every page in the index because of two bugs:
  1. `STRIP_CLASSES_CONTAINS` included `askjamie-paper`, `brand-stripes`
     and `site-specials` — but those classes wrap the actual page
     content, not chrome.  Removed.
  2. The HTML tag stack was being polluted by void elements
     (`<img>`, `<br>`, `<input>`, …) that never receive a matching
     `handle_endtag`, so a later `</a>` would pop the wrong entry and
     leave the site `<header>` strip-zone permanently open.  Fixed by
     adding a `VOID_TAGS` set that's never pushed, plus a
     pop-the-nearest-match end-tag handler that also cleans up any
     intervening unclosed tags (e.g. HTML5 optional `</p>`).

  Result: the index went from 7.7 KB / 0 body chars → 100.6 KB / 79,965
  body chars across 23 pages.  Internal site search is now actually
  searchable.
- **`mathews-archery` canonical URL** — fixed a path-case typo
  (`okhp3-BrandGuard` → `okhp3-brandguard`).

### Tooling
- **`scripts/enhance-pages.py`** — new idempotent bulk editor for
  site-wide passes (footer markup, preconnects, image attribute polish,
  meta-description / title rewrites, BreadcrumbList JSON-LD,
  Article JSON-LD, canonical typo fixes).  Re-runnable safely.

### Verified
- Inline-content audit: 0 `<style>` blocks, 0 `style=""` attributes,
  0 real inline `<script>` blocks (61 `application/ld+json` blocks
  intentionally remain inline per Google's structured-data spec).
- HTTP smoke test: every key URL returns 200
  (`/`, `/lens-system/okhp3-brandguard/`, all CSS/JS/data assets,
  `/llms.txt`, `/sitemap.xml`).
- Visual: BrandGuard cases grid renders cleanly with all 13 logos in a
  responsive 4-up grid.

## [v0.4 — 2026-05-02]

### Restructured
- **`assets/css/theme.css`** reorganised into a stable, diff-friendly order:
  `1. GLOBAL` → `2. OVERKILL HILL P³` → `3. GLEE-FULLY` → `4. ASKJAMIE`.
  Every section now lives under exactly one tier; a SECTION INDEX header at
  the top of the file lists every section + its source-line range.
  - 21 GLOBAL sections (~2420 lines): tokens, reset, layout, header/nav,
    typography, footer, scroll reveal, article styles, construction overlay,
    Ko-fi, GPT Hero base, cross-site utilities, site search.
  - 3 OKH sections (~271 lines): Blueprint Forge hero, OKH 404, OKH Mermaid.
  - 9 GLEE sections (~745 lines): Glee tokens + hero + about/contact/legal
    paper-effect heroes + Glee Mermaid (×2).
  - 5 ASKJAMIE sections (~570 lines): AskJamie tokens, system pages,
    AskJamie Mermaid, BFS GPT-hero variant, BFS hero.
  - Brace counts verified preserved (593 opens / 594 closes — identical to
    pre-reorganise file).  No visual regression — homepage, BrandGuard case,
    About, and Universe screenshots all pixel-equivalent.
- **`scripts/restructure-theme.py`** — deterministic rebuild tool: reads
  `assets/css/theme.css.bak`, slices verbatim by an explicit section map,
  reassembles in tier order with banners + TOC, and refuses to write if the
  brace count drifts.  Re-runnable any time the canonical order needs
  re-applying.

### Externalised
- **All 25 Google Analytics inline `<script>` blocks** moved to a single
  shared file: `assets/js/analytics.js` (defers cleanly behind the async
  `gtag.js` loader).  HTML pages now use:
  ```html
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-MT9Y10YY0G"></script>
  <script defer src="/assets/js/analytics.js"></script>
  ```
  Benefits: one place to update the GA4 ID, browser caches across pages,
  CSP-friendly (no need for `'unsafe-inline'` or per-page nonces), trivial
  to extend with custom `gtag('event', ...)` calls.
- **`assets/js/app.js`** restructured with explicit GLOBAL section banners:
  self-initializing IIFEs (search loader, reading progress, sticky TOC) at
  the top, single DOM-ready bootstrap below.  Removed a redundant
  DOMContentLoaded handler whose target element didn't exist yet — fixes a
  latent dark→light theme flash on subsite navigation.

### Verified
- Inline-content audit across all 25 HTML files:
  - **0** `<style>` blocks  •  **0** `style="..."` attributes  •  **0**
    inline `<script>` blocks  •  26 JSON-LD blocks (intentionally inline
    per Google's structured-data spec).
- All 7 critical assets serve HTTP 200 (`/`, `theme.css`, `app.js`,
  `analytics.js`, `search.js`, `mermaid-init.js`, `search-index.json`).

## [v0.3 — 2026-04-11]

### Added
- **Internal site search** — zero-dependency, static, client-side search engine
  - `scripts/build-search-index.py` — extracts title / description / h1 / h2-h3 / body excerpts from every `.html` file into a single JSON index
  - `assets/data/search-index.json` — 23 pages, ~100 KB raw / ~25 KB gzipped
  - `assets/js/search.js` — modal UI, live results, keyboard navigation (`/` or `⌘K`, `↑↓`, `Enter`, `Esc`), match-term highlighting
  - Search trigger button injected into `.site-header` on every page
  - Search modal styles appended to `assets/css/theme.css` (light + dark theme variants, mobile responsive)
  - `app.js` lazy-loads `search.js` after DOM parse; the JSON index is only fetched when the user actually opens the modal
- Full site audit recorded in `replit.md` (orphaned pages, orphaned assets, metadata over-length report)

### Updated
- `assets/js/app.js` — added lazy loader for `search.js` at top of file
- `replit.md` — documented search architecture, audit findings, expanded "Known Gaps"

## [v0.2 — 2026-04-10]

### Changed
- Mermaid JS updated from v10 inline blocks to v11 ESM external module pattern (`assets/js/mermaid-init.js`)
- Async font loading applied to all 25 HTML files (removes render-blocking)
- Emoji removed from all `<title>` tags sitewide (retained in H1s and body)
- `Organization` JSON-LD schema added to homepage alongside `WebSite`
- `twitter:creator` standardized to `@overkillhillp3` across all pages
- `og:image:width` and `og:image:height` added to homepage

### Added
- `robots.txt` with AI bot governance rules and sitemap reference
- `sitemap.xml` with all 23 indexable pages and correct priorities
- `publisher`, `revisit-after`, `mobile-web-app-capable`, `apple-mobile-web-app-capable`, `apple-mobile-web-app-status-bar-style`, `og:image:type` meta tags added to all pages
- Cross-site sync CSS utility classes appended to `theme.css`
- `site.webmanifest` updated with correct brand name, colors, and favicon paths
- Repository governance files: `AGENTS.md`, `CHANGELOG.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `LICENSE`, `LICENSE.md`, `ROADMAP.md`, `SECURITY.md`

### Fixed
- `under-construction.html` changed from `index, follow` to `noindex, nofollow`
- Inline styles extracted to utility CSS classes across 8 pages

## [v0.1 — 2026-04-07]

### Established
- Core brand README
- Public website source for askjamie.bot
- AskJamie™ homepage, About, Contact, Legal, Universe pages
- Lens System index and 13 BrandGuard™ case study pages
- Resume Representative and Professional Portfolio pages
- Custom 404 page
