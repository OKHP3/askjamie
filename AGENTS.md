# Agent Guidelines: AskJamie

This is the canonical agent guide for the AskJamie repository. Read it before
changing files. It applies to coding, content, QA, documentation, and asset
work performed in this repository.

Work in small, reviewable steps. Keep changes localized. Preserve existing
user changes. Ask before a large refactor or a change that crosses repository
boundaries. Never invent credentials or secrets.

## 1. Target and scope

- Repository root:
  - Windows: `C:\Users\jamie\OKH-Local\04_GitHub_Mirrors\askjamie`
  - Mac: `/Volumes/OKH-Local/04_GitHub_Mirrors/AskJamie`.
- Git repository: `OKHP3/AskJamie`, with `main` tracking `origin/main`.
- Site origin: `https://askjamie.bot`.
- Deployment model: source HTML remains at the repository root. GitHub Actions
  verifies the committed search index and universe maps, validates the source, prepares
  an allowlisted release artifact, and deploys that exact artifact to GitHub
  Pages. There is no application compilation or server-side runtime.
- No nested independent Git repository was found during the July 13, 2026
  context inspection.

This guide describes the root project only. The `.agents/skills/` directory is
agent tooling, not application source. The `assets/docs/sister-site-sync/`
directory contains reference material for sibling repositories, not a second
project in this repository.

### Instruction precedence

`AGENTS.md` is the canonical project guide. `CLAUDE.md` is a short pointer for
Claude-specific tooling. `replit.md` contains Replit workflow notes and must
agree with the current facts here. `.github/copilot-instructions.md` contains
general Copilot response guidance. A more specific instruction file would
apply only within its directory.

When this guide is silent on language, file naming, stray files, `.gitignore`,
or general guardrails, follow Sections 0, 1, 2.1, 3, 4, and 7 of
[OverKill Hill's `AGENTS.md`](https://github.com/OKHP3/OverKill-Hill/blob/main/AGENTS.md).
This guide wins where the two differ. When you add a deliberate difference, call
it an override and give the reason.

## 2. Project understanding

### Confirmed purpose

AskJamie is a public marketing and documentation site for a warm, technically
literate AI helpdesk persona and thinking partner. The site presents the Lens
System portfolio, including GPT architecture case studies, BrandGuard public
information demonstrations, Enterprise Sleuth, Professional Portfolio, and
Resume Representative.

The primary user value is clear explanation of decisions, workflows, systems,
and AI-related questions. The site is also a portfolio artifact showing how a
small static site can package AI concepts for human readers and AI crawlers.

### Mission and vision

- Confirmed mission: demonstrate AskJamie and its Lens System through readable,
  inspectable web pages and case studies.
- Inferred vision: make intentional brand and AI reasoning easier to understand
  before a visitor needs to adopt a tool or workflow.
- Unknown: no separate owner-approved mission or product roadmap was found
  beyond the site copy, README, and existing planning documents.

### Scope and non-goals

In scope:

- Static HTML pages for the homepage, About, Contact, Legal, Universe, Search,
  Lens System, and BrandGuard case studies.
- Shared CSS, browser JavaScript, metadata, structured data, images, templates,
  search indexing, and static-site QA.
- Documentation and maintenance scripts that support this site or its sibling
  site synchronization workflow.

Out of scope unless explicitly requested:

- A backend, database, authentication, form-processing service, or API server.
- A framework migration, bundler, package replacement, or new runtime.
- Claims that a public page is a live production AI service when the page is a
  portfolio demonstration or public-information proof of concept.
- Changes to sibling repositories, external websites, GitHub settings, or
  connected services.

## 3. Current implementation

### Confirmed architecture

- Frontend: vanilla HTML5, CSS3 custom properties, and browser JavaScript.
- Diagramming: Mermaid.js 13.0.0 is vendored locally under
  `assets/vendor/mermaid/` and imported by `universe/index.html`.
  The vendor directory, `app.js` and `mermaid-init.js` are byte-identical to
  OverKill Hill's. Edit them there. Map colors and corners for Mermaid 13 live
  in `assets/css/critical-hero.css`. Mermaid 13 needs a current browser;
  native page-map links remain the fallback. Chromium checks do not establish
  Firefox/WebKit or human screen-reader acceptance.
- Typography: AskJamie pages load Baloo 2, Open Sans, and Kalam from the
  Google Fonts stylesheet declared in each page shell.
- Search: zero-dependency client-side search in `assets/js/app.js`, backed by
  generated `assets/data/search-index.json`.
- Analytics: Google tag `G-MT9Y10YY0G` loads from the page shell, while the
  shared browser script provides the no-op-safe event wrapper.
- Security baseline: generated page-level CSP and referrer metadata. `_headers`
  is a portable hosting configuration file; its presence does not establish
  that GitHub Pages applies those response headers. Verify live responses
  before claiming an edge control is enforced.
- QA tooling: Playwright and Lighthouse are development dependencies in
  `package.json`. CI installs Chromium and runs browser responsive QA plus
  JavaScript smoke tests. Local dependency availability must be checked for
  each run; static QA is a separate source check.

### Repository shape

```text
index.html                  Homepage
about/ contact/ legal/      Primary interior pages
found-ry/                   Public feature page for the private local workbench
whats-next/                 Public GPT retirement and replatforming update
how-askjamie-works/          Explanation of the Lens System and its boundaries
universe/                   Mermaid ecosystem map
search/                     Dedicated client-side search page
lens-system/                Portfolio hub and case studies
  resume-representative/
  professional-portfolio/
  enterprise-sleuth/
  okhp3-brandguard/         Hub plus 13 public-information case studies
assets/css/theme.css        Canonical shared stylesheet
assets/js/app.js            Shared browser behavior and search
assets/js/mermaid-init.js   Mermaid module initializer
assets/data/                Generated runtime data, including search index
assets/img/                 Served images, favicons, OG cards, and references
assets/templates/           Developer scaffolding, excluded from public QA
assets/docs/                Human-authored audits and sync documentation
scripts/                    Validation, build, audit, and maintenance tools
docs/adr/                   Architecture Decision Records (key design choices)
docs/brandguard/            BrandGuard-specific working documentation
docs/security/              Security threat-model documentation
brand-styles/               Visual style registry and AskJamie brand profile
.github/                    GitHub workflow and Copilot guidance
SUPPORT.md                  Where to file bugs, ask questions, and get help
CONTRIBUTING.md             Contribution guidelines
SECURITY.md                 Security reporting policy
```

The September 5, 2026 source inventory contains 36 HTML files: nine developer
templates and 27 QA-relevant source pages. The sitemap and search index each
cover 25 content routes. Responsive QA checks those 25 routes at eight
viewports, producing 200 route/viewport rows. The two utility pages,
`404.html` and `under-construction.html`, are covered by structural and audit
checks. Tracked generated copies under `dist-pages/` are not additional source
pages. Refresh counts from source rather than recursive on-disk totals.
The 2026-09-07 feature-page change adds `/found-ry/` to the source, search,
sitemap and release allowlist: 28 QA-relevant source pages and 26 content
routes, producing 208 responsive route/viewport rows. The older counts above
record the September 5 baseline. The current evidence boundaries are recorded in
`assets/docs/project-scorecard.md`.

The September 29, 2026 transition update adds `/whats-next/`: 29 public HTML
pages including two utilities, 27 content routes, and 216 responsive
route/viewport checks. The update introduced a transition dialog. The November 27
update removed it from the homepage and dedicated GPT pages. The inline notices
and links remain available without JavaScript.
Published GPT names remain historical references. A notice does not establish a
tested or available replacement skill or plugin. OpenAI retired custom GPTs on
December 11, 2026 for most accounts and workspaces, so public pages and
templates do not link to `chatgpt.com/g/` destinations. Link to `/whats-next/`.

The October 6, 2026 Replit integration keeps 27 content routes and expands
responsive QA to ten viewports, including 320px and 360px, for 270
route/viewport rows. CI serves the prepared Pages artifact for browser QA.
Universe checks cover generated map geometry, color-scheme changes, blocked
Mermaid, and no-JavaScript navigation. These checks do not establish human
screen-reader spoken output or Firefox/WebKit compatibility.

The October 14, 2026 BrandGuard font-stability integration adds 350px and
370px edge viewports for 324 route/viewport rows. Real-font checks cover all
14 sitemap-listed BrandGuard routes at 360px and 390px, plus the hub and
representative short and long case studies at 350px and 370px. The four
measurements, loaded-face evidence and 1px tolerance remain unchanged. This
coverage does not establish other widths, engines or human spoken output.

The tablet and 320px font-stability integration expands the inventory to 14
viewports and 378 route/viewport rows, including 769px and 900px theme edges.
Font checks cover all 14 BrandGuard routes at 320px, 360px, 390px, 768px and
899px. The production font loader reserves fallback block heights before
activating fonts at 320px and tablet widths. Theme and font activation evidence
remain separate, with the existing 1px tolerance. Human spoken output remains
incomplete.

The October 15, 2026 font-stability extension configures real-font checks for
every sitemap-listed BrandGuard route at 350px and 370px, in addition to the
existing 320px, 360px, 390px, 768px and 899px checks. The route/viewport
inventory remains 378 rows. The four measured elements, loaded-face evidence
and 1px tolerance are unchanged. The three-route representative inventory is
retained for separate 355px and 365px boundary work under task #272.
The expanded checks exposed LEGO heading and Starbucks tagline shifts at
350px, plus transition-copy shifts on eleven additional cases at 370px.
Scoped line-height reservations preserve their measured fallback space.

The October 15, 2026 responsive-QA inventory uses 16 viewports for 432
route/viewport rows.
It additionally measures the BrandGuard hub, shortest LVMH case study and
longest BFS case study at 355px and 365px before and after their expected web
fonts load. The same four breadcrumb and hero elements, matching loaded-face
evidence and 1px geometry threshold apply. These boundary checks do not
establish other widths, browser engines or human-spoken output. Browser evidence
is supplied by CI.

BrandGuard tablet font activation waits for DOMContentLoaded initialization to
finish before measuring fallback reservations. A delayed-initialization PING
fixture at 899px checks the notice and four hero elements against the
existing 1px threshold, with matching loaded-font faces. This focused regression
does not establish human spoken output or every initialization timing.

Fallback height reservations are released when the viewport width changes,
including changes within the tablet range. Height-only changes retain them.
The browser resize regression covers the BrandGuard hub and the shortest and
longest case studies from initial 320px, 899px and 1440px widths, with separate
light, dark and automatic scheme measurements. This does not establish native
browser zoom or human spoken output.

Universe browser checks sample rendered label contrast across theme changes,
horizontal panning at 320px in light mode, and every generated fallback link's
local destination with Mermaid blocked. The Universe font loader activates the
full theme before measuring fallback text, reserves visible text blocks, and
then activates web fonts. Reservations survive height-only changes, are
invalidated by width changes, and extend to groups opened during font loading.
A required browser fixture compares x, y, width and height at 390px and 1280px
with a 1px tolerance and loaded-face evidence. The return action has a shared
minimum width; the legal-page map description reserves its measured seven lines
around 390px. The earlier font diagnostic remains preserved separately.
These focused checks do not establish every width or font-loading timing.
Native 200% browser zoom is incomplete. Headless shortcuts, viewport resizing
and CSS scaling do not establish native zoom or human spoken output.

The October 22, 2026 preserved Replit candidate expands responsive QA to 28
viewports and 756 route/viewport rows across the same 27 content routes.
It adds narrow-width font boundaries, forced-color and theme-outage checks,
keyboard and touch navigation checks, and retained per-destination evidence.
The Costco subtitle reserves its measured two fallback lines at exactly 350px.
This inventory describes configured coverage. Use the current run receipt for
results; it does not establish other engines, native zoom or human speech.

### Agent skills

The `.agents/skills/` directory holds Agent Skills for AI assistants. Not all
installed skills apply to this tech stack. Two are retained as reference only
and must not be activated for this repo:

- **`okhp3-vite-github-pages`** — a runbook for a separate React/Vite app
  deployed to GitHub Pages. This repo is a static HTML site with no Vite
  build step or React code. Its Vite instructions do not apply to this
  repository's GitHub Pages deployment. Do not add a
  `vite.config.ts`, `package.json` build scripts, or React components on the
  basis of this skill.
- **`vercel-react-best-practices`** — React and Next.js optimization rules.
  This repo contains no React or Next.js code. Do not apply these rules here.

All other installed skills are applicable. See `.agents/skills/README.md` for
the full applicability table.

### Translation tooling and activation

Translation drafting uses the five exact-pair `okhp3-translation-en-us-*`
skills and their canonical hyphenated Python helpers. The workflow named
`i18n Page Sync` calls a separate drift detector from an Agent Skill; it is
part of this approach and never translates pages itself.

As inspected September 5, 2026, this clone has no `i18n/sync.config.json`,
published translated routes, locale search indexes, or language-switcher
markup. A successful unconfigured detector run proves no translation coverage.
Shared CSS/JavaScript retains an inactive language disclosure for family
consumers. AskJamie searches its English catalog, including future draft-page
fixtures, until a reviewed locale index is deliberately connected.

See `assets/docs/translation-cleanup-2026-09-05/README.md` for the cleanup
record and activation boundary. Do not infer a pilot's locale or route scope
from installed skills or inherited browser comments.

### Brand contract

Pages must use `<body class="askjamie-main">` unless a utility page has a
documented reason to differ. Preserve the AskJamie paper-first treatment:

| Element | Value |
| --- | --- |
| Page background | `#f6f2ee` |
| Card surface | `#fdfbf7` |
| Text | `#2e2b29` |
| AskJamie accent | `#2d6f7e` |
| Footer surface | `#f7f3ee` |
| Dark-mode metadata teal | `#2c5e6f` |
| Heading font | Baloo 2 |
| Body font | Open Sans |
| Accent font | Kalam |
| Mono font | JetBrains Mono |

Do not make dark mode the default visual treatment for new pages. Do not
introduce the OverKill Hill rust-orange palette, Glee-fully coral palette,
industrial forge styling, Alfa Slab One, or Fredoka into AskJamie-specific
work. Builders FirstSource references are valid in the existing BrandGuard case
study and related site content. They are not forbidden content for this repo.

## 4. Development and validation

### Local server

Run from the repository root:

```bash
python3 -m http.server 5000 --bind 0.0.0.0
```

Open `http://localhost:5000`. The Replit `Start application` workflow uses the
same command.

### Quality gates

Run the relevant checks after HTML, CSS, JavaScript, metadata, asset, or copy
changes:

```bash
python3 scripts/validate-site.py
python3 scripts/check-links.py
python3 -m pytest
node --test tests/test_capture_visual_baseline.mjs tests/test_font_baseline_readiness.mjs
python3 scripts/cache-bust.py --check
python3 scripts/build-search-index.py --check
python3 scripts/sync-universe-map.py --check
node scripts/responsive-qa.mjs --static
python3 scripts/audit-site.py --quiet
```

The Node visual-capture regression checks safe capture destinations, readiness,
and the small responsive header-avatar sources across tracked public pages.
The font-baseline fixture also verifies that measurement waits for deferred
application startup. Site Validation runs these tests as a required check.

The Universe freshness check verifies generated page content and the search
index provenance hash without rewriting outputs. CI runs it after search-index
freshness and before preparing the Pages artifact.

`validate-site.py` is the structural validator. `check-links.py` writes a
dated JSON report under `assets/audit/`. `responsive-qa.mjs --static` checks
the 25 sitemap routes at eight viewport configurations for 200 source-check
rows without a browser. These rows do not establish rendered behavior. A
full browser run requires Playwright and Chromium. `audit-site.py` is the
canonical site audit and writes `assets/docs/audit-report.md`.

### Visual baseline updates

The committed visual reference set lives in `assets/audit/visual-baseline/`.
After an intentional visual change, run the capture script against the local
server:

```bash
node scripts/capture-visual-baseline.mjs
```

Review the resulting homepage, BrandGuard card, and Universe diagram images at
1280px and 390px before replacing the committed references. Update the dated
performance report and commit the new images only when the visual change is
intentional and understood.

The July 24, 2026 inspection re-ran these checks against the working tree
(last commit `93d4b02`, 2026-07-22; working tree clean):

- `validate-site.py`: passed, 26 HTML pages clean.
- `check-links.py`: passed, 26 pages scanned, 711 internal and 559 external
  links checked, 0 broken links, 0 style issues.
- `responsive-qa.mjs --static`: passed, 208 of 208 checks in that historical
  route inventory. The current script uses the sitemap inventory and reports
  192 checks.
- `audit-site.py --quiet`: exited successfully but reported historical findings
  involving an ignored `.DS_Store`, a stale generated search index, and an
  index-shape warning. Those findings are not the current release result. Use
  the current scorecard and rerun the commands above instead of treating this
  dated inspection as present state.

### Technology updates

`requirements-qa.txt` is the exact Python QA input consumed by Site Validation.
Run `python3 scripts/technology-audit.py --check` to verify dependency manifests
and their CI consumer without contacting the network. The weekly Technology
Version Audit queries publisher releases and retains a complete report.
`.github/dependabot.yml` proposes npm, pip, and GitHub Actions updates through
pull requests. Major upgrades stay separate and require compatibility review.
Node updates follow the latest LTS release. Mermaid remains a reviewed vendor
update. See `docs/technology-update-policy.md` for activation and update steps.

The inherited `scripts/check-stack-conformance.py` has historical fixed-version
and layout assumptions that conflict with this repository. Do not use its
`--fix` mode as an upgrade mechanism. The technology audit checks version
consistency without requiring old releases.

### Generated data and mutation rules

After a content change, rebuild the search index with:

```bash
python3 scripts/build-search-index.py
```

After shared CSS or JavaScript changes, run `python3 scripts/cache-bust.py`
and then `python3 scripts/generate-csp.py` to refresh owned fingerprints and
CSP hashes. Review the generated diff.

Do not hand-edit `assets/data/search-index.json`, `dist-pages/`, or audit output.
Scripts that mutate HTML should be idempotent and retain their existing `AUTOGEN` marker
conventions where applicable. `scripts/post-merge.sh` verifies core files,
rebuilds the search index, and runs the canonical audit. Review its effects
before running it in a worktree with uncommitted content changes.

### CI and deployment

`.github/workflows/validate.yml` runs on pushes and pull requests targeting
`main`. It checks source structure, asset fingerprints, links, Python
regressions, search-index freshness, browser responsive behavior, JavaScript
smoke behavior, and the canonical audit. The responsive browser report is
retained for one day as `responsive-qa-evidence-<source-revision>` whenever
the report exists, including after a later browser check fails. Its recorded
mode, browser versions and route measurements remain separate from static QA
and human acceptance.

Both responsive-QA report modes record the Git revision and working-tree
status observed at startup, or explicitly mark Git metadata unavailable.
Browser reports checkpoint completed routes with runtime versions and counts.
Their status distinguishes `in_progress`, `early_stop` and `complete`; handled
interruptions and runtime errors retain a failure reason. An uncatchable stop
can leave the last `in_progress` checkpoint and does not establish completion.
These fields identify the local source observation, not the revision served by
an independently hosted URL or human acceptance.

On a successful push to `main`, the workflow
prepares `.scratch/pages-release/` and passes that exact commit-named artifact
to a deploy job that depends on validation. The isolated deploy runner downloads
that artifact into `dist-pages/`. Before publishing, the runner checks the live
`main` ref. A superseded commit can finish validation, and only the current
commit can publish. `CNAME` declares `askjamie.bot`.

After the Pages action succeeds, `scripts/check-deployed-pages.py` compares four
served files with the exact downloaded artifact and checks three representative
repository-only exclusions. JSON and Markdown evidence is retained outside the
public artifact even on probe failure. This finite sample does not identify a
remote revision or establish complete route, exclusion, behavior or performance
coverage. A failed post-deployment probe does not undo the successful Pages action.

`post-deployment-hero-styles.yml` separately follows a successful main push's
Site Validation run, or manual dispatch. It runs Chromium fixtures and checks
the published BrandGuard hub and Universe at 390 by 844 pixels for the critical
stylesheet response, selected computed hero styles, and route-specific browser
failures. It is skipped when the triggering run did not publish because `main`
had moved on. It retains JSON and Markdown receipts outside the public artifact.
The triggering source revision is not a served-revision identity. This finite
two-route check does not establish complete behavior, performance, other
browser engines, or human spoken output. For local use of
`scripts/check-deployed-hero-styles.mjs`, set `--output` to the approved private
evidence home. See `scripts/README.md` for the fixture command and scope.

`hosted-js-smoke.yml` provides a separate scheduled hosted check with retained
reports. Its presence does not
prove the most recent run passed. `.replit` still declares `publicDir = "."`
for a separate Replit deployment configuration; that is not the GitHub Pages
artifact boundary. No Replit publication is implied by the local preview.

## 5. Safe change conventions

- Use US English in all new user-facing copy, documentation, comments intended
  for people, prompts, and QA reports.
- Do not use em dashes anywhere in new or edited content. Use a period or
  restructure the sentence.
- Avoid filler claims such as "seamlessly," "robust," "powerful," and
  "effortlessly." Keep intentional short paragraphs intact.
- Edit `theme.css`, `app.js` and `mermaid-init.js` in OverKill Hill only. The
  copies here come from `scripts/sync-theme-css.py`, and a test fails when one was
  changed locally. `mermaid-init.js` waits until both sites use the same Mermaid
  version.
- Keep one canonical stylesheet in `assets/css/theme.css`. Do not add page
  style blocks or new component stylesheets without explicit approval.
- Keep browser-served JavaScript in `assets/js/`. Keep maintenance tooling in
  `scripts/`, using lowercase kebab-case for new plain script filenames.
- Keep published HTML in the root or named content directories. Keep templates
  in `assets/templates/` and exclude their placeholder tokens from public QA.
- New asset, data, documentation, and plain-script filenames use lowercase
  kebab-case. Preserve ecosystem-required names such as `AGENTS.md`,
  `README.md`, `package.json`, and `site.webmanifest`.
- Every published page should retain a title, description, canonical URL,
  language attribute, one h1, JSON-LD where appropriate, image alt/size/loading
  attributes, and root-relative internal links.
- Do not add dependencies unless explicitly requested. Do not add credentials
  to source, documentation, workflows, or examples.
- Before changing `theme.css` or `assets/js/app.js`, read
  `assets/docs/sister-site-sync.md`. These files are shared family sources and
  may require coordinated work in sibling repositories, but do not modify
  sibling repositories without explicit authorization.

### Mermaid pages

Any page containing `<div class="mermaid">` must include the existing
`mermaid-referral-link` affiliate note directly under the diagram, with
`target="_blank" rel="noopener noreferrer"`. The canonical referral URL is
`https://mermaidchart.cello.so/UhVlNtC2MlS`. The audit enforces this rule.

### Shared-file and filename changes

If a file is renamed, update every importer and deployed URL reference in the
same change. Run the validator and audit afterward. Do not use destructive Git
commands such as `git reset --hard` or `git checkout --` to discard work.

## 6. Known gaps and risks

These are current evidence-backed observations, with dated historical context
retained where it matters:

- The canonical audit is a generated release check. Rebuild
  `assets/data/search-index.json` after copy changes, then run
  `python3 scripts/audit-site.py --quiet`; do not report a historical finding
  as current.
- `scripts/README.md` classifies every maintenance script. Only the active
  scripts remain at the top level. Reference-only and retired scripts are
  preserved in `scripts/archive/` with a prominent warning because several
  contain sibling-site constants or historical names.
- Use `scripts/audit-site.py` for the canonical AskJamie audit,
  `scripts/validate-site.py` for structural validation, and
  `scripts/responsive-qa.mjs` for responsive QA. Do not run archived scripts
  without reviewing their target paths and intended repository.
- `README.md`, `ROADMAP.md`, and `replit.md` state the current inventory and
  link to the single current scorecard. Treat dated audit documents as
  historical evidence, and rerun the relevant check before making a present
  release claim.
- `assets/docs/` contains historical audit and sync reports. Do not treat an
  old report as current without checking its date and rerunning the relevant
  check.
- Human VoiceOver/NVDA spoken output remains unknown. Headless Chromium and
  static checks verify DOM, keyboard, and fallback behavior only. External
  Google Fonts and GA4 availability are also outside static QA's proof.
- No owner-approved product roadmap or backend integration specification was
  found. Ask the owner before inferring one.

## 7. Keeping this guide current

Update this file when the project purpose, architecture, deployment model,
quality commands, public path list, brand contract, or known risks change.
Record dated audit results as dated evidence. Keep historical reports in
`assets/docs/` and avoid copying stale counts into current guidance.

Change a shared governance rule in the OverKill Hill P3 `AGENTS.md` first. Its
propagation rule says which other repositories to check. Confirm scope
before making cross-repository changes.

At the end of work, summarize what changed, why it changed, which checks ran,
and any unresolved questions.

## Imported Claude Cowork project instructions
