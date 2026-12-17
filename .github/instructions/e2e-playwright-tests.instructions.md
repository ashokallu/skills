---
description: Comprehensive Playwright E2E testing conventions for an e2e/ folder — project structure, fixture chain, page objects, auth flow, visual regression, CI workflows, import patterns, data management, and anti-patterns.
applyTo: "e2e/**/*.spec.ts, e2e/**/*.ts, e2e/**/*.js, e2e/**/playwright*.config.ts, e2e/**/package.json"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD024 MD033 MD060 -->

# E2E Playwright tests instructions

## Purpose

Reference for agents working on `e2e/` Playwright tests.
Covers project structure, fixture chain, page object model, authentication flow, visual regression, CI/CD integration, import patterns, data management, configuration, and anti-patterns.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

Run tests only against environments and accounts the project has approved for testing. Read `e2e/package.json` for the real script names before using one from this guide.

## E2E Worktree Isolation

When several branches are in progress, run E2E work from a dedicated worktree so
auth state, reports, and baselines do not mix. Follow the project's own worktree
location and branch policy. In the examples below the default branch is `main`
and worktrees live under `tmp/worktrees/<slug>`.

Use other checkouts only as a reference for instructions and environment
variable names. Never let generated screenshots, `.auth`, `test-results`,
Playwright reports, or baseline PNGs land in another checkout.

When the behavior under test exists only on a feature branch, create the
worktree from that branch tip so the branch code is exercised.

### Worktree env hydration rule

When a review or reproduction worktree runs staging or local E2E commands,
hydrate that worktree's `e2e/.env` and
`e2e/.env.local` before the first auth bootstrap or Playwright run.

- Read the root checkout only as a reference source.
- Copy or recreate the needed values into the target worktree.
- Run commands from the target worktree's `e2e/` directory.
- Set `E2E_PROJECT_ROOT` to that directory so `.auth/`, `test-results/`, and
  Playwright outputs do not leak across checkouts.
- Read auth variable names from the live worktree-local env file and
  `e2e/config.ts`; do not invent suffix-based aliases.

If a run fails with an environment-tuple or missing-auth-variable error, stop
and verify the worktree-local env files before debugging test code.

### Monorepo leverage rule

Use the repo root as a **read-only source of truth** for E2E-adjacent facts,
then execute only from the target E2E worktree.

- Read the frontend env templates and `e2e/config.ts` to determine the app, API,
  and CMS endpoints for the target environment.
- Read the local proxy config, for example `infrastructure/caddy/Caddyfile`, for
  local routing (in this guide, `:4443` for the UI and `:4444/api` for the API).
- Identify any separate local service that a route depends on, such as an
  authentication or profile backend.
- Copy or recreate only the needed env values into the target worktree and keep
  `.auth/`, `test-results/`, and screenshots isolated there.

Before concluding that a local page is a product regression or adding a
local-only skip, verify that each service behind the route is running. A missing
process can surface as a 404 or 500 shell that looks like an app failure.

## Scope

- **In scope**: All files under `e2e/` — test specs, fixtures, page objects, utilities, configs, scripts, CI workflows, types, reporters.
- **Out of scope**: `app/` source code internals, `backend/` source code internals, `legacy-service` internals.
- **Gate document**: `e2e/README.md` is the canonical human-readable reference. This file is the agent-optimized complement.

## Project structure

```text
e2e/
├── README.md                           # Human-readable reference
├── package.json                        # npm scripts and local toolchain metadata
├── tsconfig.json                       # strict, @/* path alias → e2e root
│
├── playwright.config.ts                # Root config: multi-project, VS Code discovery
├── e2e.config.ts                       # Smoke/E2E: globalSetup/Teardown, smoke, regression
├── auth.config.ts                      # Auth bootstrap-only config
├── visual-regression.config.ts         # VR: public projects by default; auth only when requested
├── accessibility.config.ts             # Axe smoke lane
├── config.ts                           # runtimeConfig, env parsing, AUTH_PROJECTS, env tuples
├── browserConfig.ts                    # Shared chromium args + user agent strings
├── global.setup.ts                     # Pre-run cleanup, CI reuse guard
├── global.teardown.ts                  # Conditional test-user cleanup (guarded)
│
├── tests/
│   ├── auth.setup.spec.ts              # Auth bootstrap: user creation + login
│   ├── helpers/                        # Shared submission and dashboard helpers
│   ├── app/                            # Smoke and auth tests
│   │   ├── smoke.spec.ts               # Public smoke (parallel)
│   │   ├── smoke-auth.spec.ts          # Auth smoke (serial)
│   │   └── auth-session-check.spec.ts
│   ├── e2e/
│   │   ├── visual-regression.spec.ts        # Public VR (CSV-driven)
│   │   ├── visual-regression-auth.spec.ts   # Auth VR (CSV-driven)
│   │   ├── e2e-regression-tests.spec.ts
│   │   ├── localization-regression.spec.ts
│   │   ├── search-smoke.spec.ts
│   │   ├── data/                       # CSV test data for VR
│   │   └── __screenshots__/            # VR baseline screenshots (committed)
│   ├── accessibility/
│   │   └── accessibility-smoke.spec.ts
│   └── blocked-tests/                  # Legacy tests (excluded via testIgnore)
│
├── fixtures/
│   ├── authWorkerFixture.ts            # Core auth: per-worker login, storage state
│   ├── diagnosticsFixture.ts           # Diagnostics layer: console/network capture
│   ├── authManager.ts                  # Auth state management
│   └── userManager.ts                  # User metadata management
│
├── page-objects/
│   ├── abstractClasses.ts              # PageHolder + BasePage base classes
│   ├── index.ts                        # PageManager — central hub with lazy getters
│   ├── app/                            # Modern POs (lazy)
│   │   ├── HomePage.ts
│   │   ├── AllCoursesPage.ts
│   │   ├── LoginView.component.ts
│   │   └── component/                  # Shared element wrappers
│   └── legacy/                         # Legacy POs (deprecated, eager)
│
├── api/
│   ├── index.ts                        # API class hub
│   ├── CreateUser.api.ts               # identity API user CRUD
│   └── requestHolder.ts                # APIRequestContext wrapper
│
├── utils/
│   ├── ephemeralUser.ts                # provisionEphemeralUser()
│   ├── userData.ts                     # generateUserCredentials() (faker)
│   ├── login.ts                        # performLogin()
│   └── workerCount.ts                  # resolveWorkerCount() (CPU clamping)
│
├── setup/
│   ├── paths.ts                        # RunPaths, SharedAuthPaths, ReuseMode
│   └── fileNames.ts                    # DIRECTORY_NAMES, FILE_NAMES constants
│
├── scripts/                            # Auth bootstrap, artifact cleanup, metrics
├── reporters/                          # Custom reporter: durations, retries, auth
├── types/
└── docs/
```

### Directory naming conventions

| Directory                       | Convention                     | Purpose                                     |
| ------------------------------- | ------------------------------ | ------------------------------------------- |
| `tests/app/`         | Feature domain grouping        | Smoke and auth tests                        |
| `tests/e2e/`                    | Test type grouping             | VR, regression, search, survey tests           |
| `tests/e2e/data/`               | CSV data directory             | VR test case definitions                    |
| `tests/e2e/__screenshots__/`    | Playwright snapshot convention | Committed VR baselines                      |
| `tests/blocked-tests/`          | Excluded legacy tests          | Excluded via `testIgnore`                   |
| `page-objects/app/`  | Domain-scoped POs              | Modern page objects (required for new code) |
| `page-objects/legacy/` | Legacy domain POs              | Deprecated — DO NOT add new POs here        |
| `fixtures/`                     | Flat directory                 | All fixtures in one directory (no subdirs)  |
| `utils/`                        | Flat directory                 | All utility helpers in one directory        |
| `setup/`                        | Path/naming constants          | Centralized path management                 |

---

## Critical conventions (MUST DO / MUST NOT DO)

These conventions deviate from community Playwright patterns. Agents MUST follow them rather than defaulting to generic assumptions.

### Convention 1: Fixture re-export pattern (HIGHEST PRIORITY)

Maintained smoke, auth, regression, and VR tests NEVER import `test` or
`expect` from `@playwright/test` directly. They import from custom fixture
files that re-export augmented versions.

```typescript
// CORRECT — always use fixture re-exports
import { test, expect } from "@/fixtures/diagnosticsFixture";

// WRONG — never import directly from @playwright/test in test files
import { test, expect } from "@playwright/test"; // DO NOT DO THIS
```

Config files and utility files that are NOT test files MAY import directly from
`@playwright/test` when needed (e.g., `defineConfig`, `devices`, `Page` type).
Test files MAY import Playwright types only via
`import type { Page } from "@playwright/test"`. The current axe accessibility
smoke is a separate accessibility-config lane and imports base Playwright
directly; do not use that specialized file as the template for maintained
smoke, auth, regression, or VR work.

Check whether a lint rule enforces this. If not, reviewers must.

### Convention 2: `@/` path alias for all cross-directory imports

All internal imports use the `@/*` path alias (mapped to `e2e/` root in `tsconfig.json`). Never use relative paths for cross-directory references.

```typescript
// CORRECT
import { PageManager } from "@/page-objects/index";
import { runtimeConfig, AUTH_PROJECTS } from "@/config";
import { provisionEphemeralUser } from "@/utils/ephemeralUser";

// WRONG — no relative paths across directories
import { PageManager } from "../../page-objects/index";
```

**Exception**: Relative imports are acceptable ONLY within the same directory.
Imports from `@/page-objects` and `@/page-objects/index` both resolve to the
PageManager barrel today; prefer the surrounding file's style when touching an
existing spec.

### Convention 3: PageManager as the single hub

All page objects are accessed through `PageManager` (`page-objects/index.ts`). Tests NEVER import page object classes directly.

```typescript
// CORRECT — access POs through PageManager
const app = new PageManager(page);
await app.homePage.open();
await app.homePage.isDisplayed();
await app.dashboardSubmissionsPage.isDisplayed();

// WRONG — never import POs directly in tests
import { HomePage } from "@/page-objects/app/HomePage";
const home = new HomePage(page); // DO NOT DO THIS
```

### Convention 4: Lazy getters for new page objects

`PageManager` exposes new page objects through lazy getters. Do not add eager
properties that construct every page object up front.

```typescript
// CORRECT — constructed on first access
private _coursePage?: CoursePage;
get coursePage(): CoursePage {
    return (this._coursePage ??= new CoursePage(this.page));
}

// WRONG — constructed for every test, used or not
public coursePage = new CoursePage(this.page);
```

### Convention 5: Parallel mode for public tests, serial for auth

```typescript
// Public tests — use parallel mode when tests are independent
test.describe("[app smoke] @smoke @public", () => {
    test.describe.configure({ mode: "parallel" });
    // ...
});

// Mutating shared-account auth tests — keep serial or conservative
test.describe("[app smoke] @smoke @auth", () => {
    test.describe.configure({ mode: "serial" });
    // ...
});
```

Do not raise CI worker counts in isolation. If a suite is a single spec file
without `test.describe.configure({ mode: "parallel" })`, Playwright can still
run it as one worker even when `E2E_WORKER_COUNT=8`. Add parallel mode only when
tests are independent browser contexts and do not mutate shared user state.
Keep shared-account auth flows that mark articles, courses, or
collections complete serial or conservative until they use isolated users.
The instructor hub functional spec has both public and auth smoke coverage. Keep
the public coverage parallel-capable and keep authenticated coverage
conservative unless the flow proves isolated-user safety.

### Convention 5b: Named-content flows must not silently fall back

When a spec explicitly targets a named article, course, or collection, do not
silently fall back to unrelated content if that specific item is missing or not
reachable in the current environment.

- For shared cross-environment coverage, fail explicitly with a clear message.
- For deliberate local-only differences, make the env-specific route choice
  explicit in the spec itself and document why.
- Do not hide a missing requested article behind a generic fallback article;
  that creates misleading failures and weakens debugging evidence.

### Convention 6: Auth skip guards in authenticated tests

Every authenticated test suite MUST include skip guards in `beforeEach`:

```typescript
test.beforeEach(async ({ page, authStatus }, testInfo) => {
    test.skip(
        !(AUTH_PROJECTS as readonly string[]).includes(testInfo.project.name),
        "Requires authenticated project",
    );
    test.skip(!!authStatus && !authStatus.success, "Authentication failed");
});
```

### Convention 7: `BasePage` extension for new page objects

All new page objects MUST extend `BasePage` (for page-level objects) or `PageHolder` (for components). They MUST implement `pagePath`, `open()`, and `isDisplayed()`.

```typescript
export class NewPage extends BasePage {
    public pagePath = "/new-path";

    async open() {
        await this.page.goto(`${BASE_URL}${this.pagePath}`, {
            waitUntil: "domcontentloaded",
        });
    }

    async isDisplayed() {
        const heading = this.page.getByRole("heading", {
            name: "Expected Heading",
        });
        await expect(heading).toBeVisible({ timeout: TIMEOUT });
    }
}
```

### Convention 8: CSV-driven visual regression tests

VR test cases are defined in CSV files under `tests/e2e/data/`. To add a new VR test, add a CSV row — NEVER create a new test function.

### Convention 9: `test.slow()` for long-running tests

Use `test.slow()` annotation for tests expected to exceed the default timeout. DO NOT hardcode timeout values in individual tests.

### Convention 10: `runtimeConfig` for all environment access

All environment variable access MUST go through the `runtimeConfig` object from `config.ts`. DO NOT use `process.env` directly in tests or page objects.

```typescript
// CORRECT
import { runtimeConfig } from "@/config";
const baseUrl = runtimeConfig.BASE_URL;

// WRONG
const baseUrl = process.env.BASE_URL; // DO NOT DO THIS
```

### Convention 10b: verify expected behavior in the owning app before changing tests

When a selector, assertion, or navigation expectation fails and the rendered
page evidence shows the product may still be behaving correctly, inspect the
owning monorepo implementation before changing the test.

- For dashboard or content-card DOM shape, read the owning `app/components/**`
  page and card components.
- For submission, auth, or requester behavior, read the owning frontend state,
  requester, or backend handler modules.
- Treat the product implementation as the contract of record when deciding
  whether the bug is in the product, the page object, or the spec.

Do not keep retrying or widening selectors when the monorepo source can answer
the contract directly.

### Convention 10c: avoid interactive report viewers during unattended triage

For automation, CI triage, and review validation, start with non-interactive
artifacts:

- JSON result files
- `error-context.md`
- screenshots
- traces
- saved stdout/stderr logs

Do not open `playwright show-report` or other interactive HTML viewers unless
the user explicitly asked for the report UI or lower-friction artifacts cannot
answer the question. Interactive viewers can block the terminal session and are
not the default triage surface.

### Convention 11: Centralized path management

Use `setup/paths.ts` and `setup/fileNames.ts` for shared auth, diagnostics, report, and run-directory behavior. Do not invent alternate path conventions when a helper or constant already exists for the thing you are touching.

### Convention 12: `npm ci` (not `npm install`)

ALWAYS use `npm ci` for dependency installation to ensure lockfile parity.

### Convention 13: No direct database access

Tests NEVER seed or query databases. All data setup is via identity API calls or navigating to existing content.

### Convention 14: precise semantic selectors and state proof

Use `getByRole()` (semantic, accessible) as the primary selector strategy. Fall back to `getByText()` or `locator()` with CSS class patterns only when the role surface cannot express the control. Use `data-testid` only if the project already does.

Keep selectors scoped to the state being asserted. Generic copy such as
`/complete/i`, `Continue`, `Version:`, or broad `div/span/p` scans can
match progress text, page chrome, toggles, or unrelated CTAs. When a helper
must prove completion or progress, require a terminal-only signal such as a
completion dialog, rating prompt, next-item CTA, summary CTA, a checked
completed-step toggle, or a route/state transition that only appears after the
action.

Treat `Mark step as incomplete` as read-only evidence that the step is already
complete. Do not click it while trying to progress an article, course,
or collection.

### Convention 15: Server unreachable skip pattern

Handle unreachable servers gracefully in `beforeEach`:

```typescript
test.beforeEach(async ({ page }) => {
    const app = new PageManager(page);
    try {
        await app.homePage.open();
    } catch (err) {
        if (
            err instanceof Error &&
            err.message.includes("ERR_CONNECTION_REFUSED")
        ) {
            test.skip(true, "server unreachable — skipping public suite");
        } else {
            throw err;
        }
    }
});
```

### Convention 16: Test user agent injection

All test traffic is tagged with `ExampleAppE2E-Test/{context}` via `withTestUserAgent()` in config. DO NOT override user agent strings in individual tests.

### Convention 17: Optional states need bounded probes

Optional modals, chooser screens, dashboards, and overlays should use short
existence probes unless they appear immediately after the action that can open
them. Do not put full-timeout `expect()` or `isVisible()` checks inside retry
loops for states that are normally absent; that turns a healthy retry path into
a slow or flaky suite.

---

## Test file conventions

### File naming

- Pattern: `*.spec.ts`
- Location: Under `tests/` organized by domain or test type
- Auth variants use `-auth` suffix: `smoke.spec.ts` vs `smoke-auth.spec.ts`

### Test structure template

```typescript
import { test, expect } from "@/fixtures/diagnosticsFixture";
import { PageManager } from "@/page-objects/index";
import { runtimeConfig, AUTH_PROJECTS } from "@/config";

test.describe("[app smoke] @smoke @public", () => {
    test.describe.configure({ mode: "parallel" });

    test.beforeEach(async ({ page }) => {
        const app = new PageManager(page);
        await app.homePage.open();
        await app.homePage.isDisplayed();
    });

    test("test name describes user action", async ({ page }) => {
        const app = new PageManager(page);
        // test body
    });
});
```

### Tagging

- Prefer Playwright's structured tag option on `test.describe` or `test`:
  `{ tag: ["@smoke", "@public"] }` or `{ tag: "@hourly" }`.
- Older specs may still put tags in the title string. When editing nearby code,
  prefer the structured form already used by current smoke and instructor hub
  specs.
- Common tags: `@smoke`, `@public`, `@auth`, `@hourly`, `@localization`,
  `@unpublished-content`, `@accessibility`, `@axe`.
- Examples:
    - `test.describe("[app smoke]", { tag: ["@smoke", "@public"] }, () => { ... })`
    - `test("public user can view home page", { tag: "@hourly" }, async ({ page }) => { ... })`
- VR tests use descriptive names without tags (CSV-driven)

### Waiting and assertions

- Use Playwright built-in auto-waiting: `expect().toBeVisible()`, `waitFor()`, `waitForURL()`
- Timeout tiers from `runtimeConfig`: `TIMEOUT` (60s), `SHORT_TIMEOUT` (10s), `MEDIUM_TIMEOUT` (20s), `LONG_TIMEOUT` (60s)
- Use `test.slow()` for long tests, `test.skip()` for conditional skipping
- `page.waitForTimeout()` ONLY as a last resort for lazy-loading elements

---

## Page object model

### Architecture

```text
PageHolder (abstract)          — wraps Playwright Page
  └── BasePage (abstract)      — adds pagePath, open(), abstract isDisplayed()
        └── Concrete POs       — AllCoursesPage, HomePage, etc.
```

Source: `e2e/page-objects/abstractClasses.ts :: PageHolder, BasePage`

- **`PageHolder`**: Base class storing `page: Page` reference. Use for components (e.g., `HeaderOfAnyPage`).
- **`BasePage`**: Extends `PageHolder`, adds `pagePath: string`, `open(path?)`, abstract `isDisplayed()`. Use for page-level objects.
- All concrete page objects MUST extend `BasePage` (pages) or `PageHolder` (components).

### PageManager hub

Source: `e2e/page-objects/index.ts :: PageManager`

Two access patterns can coexist during a migration:

| Pattern | Access                             | Location               | Status                    |
| ------- | ---------------------------------- | ---------------------- | ------------------------- |
| Legacy  | Eager instantiation in constructor | `page-objects/legacy/` | **Deprecated**            |
| Modern  | Lazy getters                       | `page-objects/app/`    | **Required for new code** |

### Example page objects

| Getter                    | Class               | Key methods                                                                                        |
| ------------------------- | ------------------- | -------------------------------------------------------------------------------------------------- |
| `app.homePage`          | `HomePage`          | `open()`, `isDisplayed()`, `assertAuthenticated()`, `isLoggedOut()`, `acceptCookies()`             |
| `app.header`            | `HeaderOfAnyPage`   | `clickUserMenuButton()`, `selectItemFromUserMenu()`, `clickBrowseAndSelect()`, `clickMyLibrary()` |
| `app.loginView`         | `LoginView`         | `isDisplayed()`                                                                                    |
| `app.allCoursesPage`    | `AllCoursesPage`    | `isDisplayed()`, `openCourse()`                                                                    |
| `app.coursePage`        | `CoursePage`        | `isDisplayed()`                                                                                    |
| `app.allCollectionsPage`   | `AllCollectionsPage`   | `isDisplayed()`, `openCollection({ withName })`                                                       |
| `app.collectionPage`       | `CollectionPage`       | `isDisplayed()`                                                                                    |
| `app.allArticlesPage`  | `AllArticlesPage`  | `isDisplayed()`, `openArticle()`                                                                  |
| `app.articlePage`      | `ArticlePage`      | `isDisplayed()`                                                                                    |
| `app.myLibraryPage`    | `MyLibraryPage`    | `isDisplayed()`, `openTab()`, `openSaved()`, `waitForSavedEntry()`                                 |
| `app.searchResultsPage` | `SearchResultsPage` | `isDisplayed()`                                                                                    |

### Selector strategy

- **Primary**: `getByRole()` (semantic, accessible)
- **Secondary**: `getByText()`, `locator()` with CSS class patterns like `[class*="course-card_"]`
- **Common**: cookie-consent banner selectors `#consent-banner`, `#consent-accept-button`
- **Avoid**: `data-testid` attributes, unless the project already uses them

### Component pattern

- Components use `.component.ts` suffix: `LoginView.component.ts`, `commonElements.component.ts`
- Location: `page-objects/app/component/`
- Components extend `PageHolder` (not `BasePage`)

---

## Fixtures

### Fixture chain

```text
@playwright/test (base)
  └── authWorkerFixture.ts        # Adds: page (authed), userMeta, authStatus
        └── diagnosticsFixture.ts  # Adds: console/network/perf capture
```

Source: `e2e/fixtures/authWorkerFixture.ts`, `e2e/fixtures/diagnosticsFixture.ts`

### authWorkerFixture

- Extends `base` from `@playwright/test`
- Provides: `page` (authenticated for auth projects, clean for public), `userMeta`, `authStatus`, `devtools`
- Auth resolution order:
    1. `tryPregeneratedAuth()` — fast path (reads stored state)
    2. `tryBaseAuth()` — fallback (reads base auth state)
    3. `performLogin()` — slow path (full login)
- Public projects receive clean unauthenticated context

### diagnosticsFixture

- Extends `authWorkerFixture`
- When `E2E_DIAGNOSTICS=1`: captures console errors, page errors, failed requests, perf timings
- When disabled: thin pass-through with zero overhead
- Captures: `consoleErrors`, `consoleWarnings`, failed requests, network 4xx/5xx

### Import convention

```typescript
// Standard for most test files (includes auth + diagnostics):
import { test, expect } from "@/fixtures/diagnosticsFixture";

// For tests that only need auth (no diagnostics overhead):
import { test, expect } from "@/fixtures/authWorkerFixture";
```

**CRITICAL: NEVER import `test` or `expect` from `@playwright/test` in test files.**

### Global setup and teardown

- `global.setup.ts`: Pre-run cleanup, CI reuse guard (`E2E_REUSE_LAST_RUN=1` forbidden in CI without `E2E_ALLOW_REUSE_ON_CI=1`)
- `global.teardown.ts`: Conditional cleanup only (requires `ENABLE_GLOBAL_SETUP_TEARDOWN=true`, no reuse mode, API creds present); multiple safety guards can skip deletion
- Used by `e2e.config.ts` via `globalSetup`/`globalTeardown` options
- Accessibility smoke uses `accessibility.config.ts` and `tests/accessibility/`.
  It is a specialized axe lane, not the standard fixture-chain template for new
  maintained smoke or regression tests.

---

## Authentication

### Auth flow

1. `global.setup.ts` cleans prior metadata
2. `tests/auth.setup.spec.ts` provisions ephemeral identity API user
3. **Unified login flow (`performLogin()`) — default for all environments**
    - For the local environment, logs in at `BASE_URL` (`https://app.example.test:4443`)
4. Storage state saved per worker/browser under `.auth/run-<id>/`
5. `authWorkerFixture` loads storage state for auth tests
6. `global.teardown.ts` attempts cleanup only when teardown is enabled and safety guards pass

Source: `e2e/tests/auth.setup.spec.ts`, `e2e/utils/login.ts`, `e2e/global.teardown.ts`

### Login entry point

Keep one login helper, `performLogin()` in `utils/login.ts`, for every
environment. If a legacy login surface still exists, put it behind an explicit
override such as `AUTH_LOGIN_URL`, leave that variable unset by default, and
label the old helper as a debug path.

The logged-out UI can expose more than one visible `Sign In` control at the same
time, for example a hero CTA plus a user-menu item. Do not assume the first
generic `/sign in/i` button is the correct auth entry point. Check the page
snapshot or a browser repro first, and target the control the flow uses.

Auth-tagged failures are not automatically auth-root-cause failures. Before
changing `performLogin()` or other auth selectors, rerun
`npm run tests:auth-bootstrap` (or the equivalent auth-setup project) in
isolation with a worktree-local `E2E_PROJECT_ROOT`. If auth bootstrap passes
but the target `chromium-auth` spec still fails, inspect the authenticated
route or snapshot before touching the login flow. Content pages that look alike
can differ: one listing may have a sort control while another has none.

When browser tools are available and the failure involves auth, navigation, or
UI selector drift, prefer whole-page analysis in an available
browser tool before changing Playwright code. Use the live route, accessible controls, and
interactive page state from `read_page` / browser interactions as the primary
evidence, then use screenshots only as supporting proof after the route and DOM
state are understood.

CMS authoring UI coverage, for example Sanity Studio, has an extra verification
rule: a committed or repo-relative storage-state filename does not prove that the
authoring flow works. First prove the authenticated route and controls in a live
browser session. A deep link can land on an authenticated shell with no content
tools, while navigation from the workspace root reaches the real content list.
The create action can also be an unlabeled link instead of a visible button.
Validate the live workspace route, list, and create control first; then write
selectors that match the proven UI.

Keep saved session files environment-specific and gitignored, for example
`e2e/.auth/cms-state-stg.json` and `e2e/.auth/cms-state-prod.json`, and resolve
them from the active environment. One shared file causes cross-environment
contamination. When you install a saved session from an exported browser
`storageState()`, fail closed on environment mismatch: require an exact host
match for the target, such as `studio.staging.example.com` or
`studio.example.com`. Make any bypass an explicit override flag, not silent
acceptance of parent-domain cookies.

### Auth state directory structure

```text
.auth/
└── run-<id>/
    ├── users/
    │   ├── worker-0.json           # UserMeta (email, password, userId, env, baseUrl)
    │   └── worker-N.json
    ├── storage/
    │   ├── storageState-chromium-auth-0.json
    │   └── storageState-firefox-auth-0.json
    ├── metrics/
    │   ├── auth-events.json
    │   └── auth-bootstrap.json
    └── meta/
        └── run-meta.json           # Run metadata (timestamp, workerCount, baseURL, env, reuseMode)
```

### Auth modes

| Mode                   | Env var                                | Use case                                                  |
| ---------------------- | -------------------------------------- | --------------------------------------------------------- |
| Fresh ephemeral        | (default)                              | Clean test run                                            |
| Reuse last run         | `E2E_REUSE_LAST_RUN=1`                 | Local dev speed (full-artifact mode)                      |
| Credentials-only reuse | `E2E_REUSE_LAST_RUN=1` (auto-detected) | Cross-environment credential reuse; re-logs in to target  |
| Single auth user       | `E2E_SINGLE_AUTH_USER=1`               | Worker 0 performs login; workers 1..N duplicate artifacts |
| Static user            | `AUTH_STATIC_USER_MODE=1`              | Use `TEST_USER_EMAIL`/`TEST_USER_PASS`                    |
| Shared user            | `E2E_SHARED_USER=1`                    | Single stored account across runs                         |

---

## Visual regression

### How VR works

1. VR spec files load test data from CSV files at module level.
2. Each CSV row defines one screenshot test: URL path, filename, viewport, locators, masks.
3. Playwright navigates, optionally waits for a locator, takes a screenshot, and compares against committed baselines in `__screenshots__/`.

### Adding VR coverage

1. Add a row to the appropriate CSV file (`tests/e2e/data/`).
2. Generate or refresh committed baselines from the Docker snapshot container, not from host-side `npm run` commands.
3. Commit both the CSV row and baseline image.

Never create standalone VR test functions. Always use CSV rows.

Host-side `npm run tests:visual-regression-*` commands are acceptable for local diagnosis, quick comparisons, or targeted debugging, but do **not** commit PNGs produced from a non-Linux host render surface. If a host run changed screenshots, restore them and regenerate inside Docker before committing.

For authenticated VR refreshes, baselines are only valid when the run stays on
the static test account configured for the target environment. Do not swap in
an ephemeral account, and do not create a fresh identity-provider user for visual
regression. Static credentials must come from the target environment's
`TEST_USER_EMAIL` / `TEST_USER_PASS` values; if they are missing, stop and
report the missing static auth config before trusting the compare, refresh, or
committed baselines.

- Auth baselines are environment-specific under `tests/e2e/__screenshots__/...-snapshots/<env>/`. If a row switches to an auth-specific filename such as `homepage-auth.png`, refresh the matching `stg/` and `prod/` directories independently; a prod-only refresh does not satisfy staging CI.
- Check which browsers the VR workflows run. In this example they run Chromium
  only, and the Firefox scripts are for manual use. Do not generate Firefox baselines or block a PR on
  missing Firefox `*-auth` PNGs unless a workflow change activates Firefox or
  the user explicitly asks for that surface.

### CSV data files

| File                                  | Purpose                                 |
| ------------------------------------- | --------------------------------------- |
| `visual-regression-data.csv`          | Public page screenshots                 |
| `visual-regression-auth-data.csv`     | Authenticated page screenshots          |
| `visual-regression-optional.csv`      | Optional public VR (non-blocking in CI) |
| `visual-regression-auth-optional.csv` | Optional auth VR (non-blocking in CI)   |

### Docker parity

macOS renders fonts differently from CI Linux. For CI-parity baselines use:

```bash
docker compose -f e2e/docker-compose.snapshots.yml run --rm playwright-snapshots
```

Build the snapshot image only when it is missing or when
`e2e/package.json`, `e2e/package-lock.json`,
`e2e/Dockerfile.snapshots`, or the Playwright browser version changed.
Source, test, CSV, and baseline-image edits are bind-mounted into the
container and do not need a rebuild. If the image is missing, run
`docker compose -f e2e/docker-compose.snapshots.yml build` once, then
return to `docker compose run --rm` for iteration.
Avoid rebuilds by using plain `docker compose run --rm` and not
running a separate `build` or passing `--build`.

### Baseline generation and update workflow (required)

- Treat `e2e/docker-compose.snapshots.yml` as the source of truth for committed VR baselines.
- For iterative local agent work, prefer `docker compose ... run --rm`; do not run `docker compose ... build` before every compare or refresh. Rebuilding runs `npm ci` and Playwright browser/dependency installation, which is slow and unnecessary for bind-mounted source/test changes.
- Do **not** commit baseline images generated from host-side `npm run tests:visual-regression-*:(init|update)` commands unless the host is already the same Linux render surface as CI.
- `UPDATE_SNAPSHOTS=true` can re-generate already-tracked Chromium PNGs even when the real fix is only a missing auth baseline. After a Docker refresh, inspect `git diff` / `git status` and restore unrelated tracked snapshots before commit so the change stays limited to the truly required baselines.
- In bind-mounted worktrees, verify `e2e/.env` and `.env.local` before host-side repros. If `E2E_PROJECT_ROOT` still points to the root checkout, host auth/bootstrap commands can read or mutate `.auth/`, `test-results/`, and `.last-run.json` in the wrong tree. For host worktree runs, point `E2E_PROJECT_ROOT` at the worktree's own `e2e` path.
- When authenticated Docker runs should reuse an existing `.auth/run-*`, set `E2E_PROJECT_ROOT=/app` so the container can read the bind-mounted workspace auth artifacts.
- For clean worktree-local proof before push or branch surgery, override host-side validation instead of trusting reuse defaults from `.env.local`: `E2E_PROJECT_ROOT=<worktree>/e2e E2E_REUSE_LAST_RUN=0 E2E_FORCE_NEW_RUN=1 npm run tests:auth-bootstrap`. If the run still logs another checkout's `E2E_PROJECT_ROOT` or reuses an older `RUN_ID`, the result is contaminated and should not be treated as proof of the current worktree.
- Reuse is identity-sensitive: if `AUTH_STATIC_USER_MODE=1`, `TEST_USER_EMAIL` must match the static user recorded in the reusable run metadata or Docker will skip reuse and fall back to a fresh auth bootstrap.
- Before committing refreshed auth baselines, verify the reusable run metadata (`.auth/run-*/meta/run-meta.json`) still reports `authMode: "static"` and the expected `staticUserEmail` for the shared VR account.
- After a full Docker validation rerun, report retry-healed cases separately from snapshot drift. A final Playwright summary with `status: 'passed'` and `flaky > 0` means the baseline refresh succeeded, but the named retry-healed title still deserves separate flake follow-up instead of being folded back into baseline scope.
- When the user explicitly wants **public-only** production VR triage, do not default to a local `tests:visual-regression-chromium:all` loop. Download `vr-test-results-json-standard`, keep only the `chromium` / `chromium-mobile` failures from `tests/e2e/visual-regression.spec.ts`, and reproduce them with `npm run tests:visual-regression-chromium-public` inside the Docker snapshot container.
- For public-only Docker refreshes against live production, keep the compose default `E2E_PROJECT_ROOT=/tmp/e2e-playwright` so `.auth`, reports, and traces stay out of the bind-mounted worktree. Reserve `E2E_PROJECT_ROOT=/app` for authenticated Docker runs that intentionally reuse worktree `.auth/run-*` artifacts.
- When you switch an authenticated Docker run to `E2E_PROJECT_ROOT=/app` so it can reuse bind-mounted `.auth/run-*` artifacts, also set `SNAPSHOT_EXPORT_DIR` to a dedicated `/tmp/<name>` export path or another isolated directory. Leaving the default export root in the bind-mounted workspace causes the snapshot entrypoint to mirror the whole workspace on success, which makes it harder to see whether the tracked baseline PNGs actually changed.
- If nearly every public `chromium-mobile` title fails with the same fixed full-page height delta while desktop `chromium` stays green, treat that as shared mobile baseline drift first. Confirm the repeated expected-vs-actual height pattern from `vr-test-results-json-standard`, refresh the affected mobile baselines in Docker, then rerun the full public compare before changing test code.
- `npm run tests:visual-regression-chromium-public:update` always includes both `chromium` and `chromium-mobile` projects. A targeted `--grep` limits titles, not projects, so a mobile-only refresh can still rewrite matching desktop `*-chromium.png` snapshots. Inspect the diff afterward and restore the non-failing desktop baselines before commit when CI only failed on mobile.
- Pin static-user mode for production baseline refreshes, but source credentials from `.env` / `.env.local` and forward them by name (`-e TEST_USER_EMAIL -e TEST_USER_PASS`) instead of inlining literal values in docs or commands. Public-only refreshes do not need `API_BASE_URL` or `API_AUTH_TOKEN` unless auth pages are also in scope.
- A Docker compare run and a Docker `UPDATE_SNAPSHOTS=true` refresh run can diverge even on the same branch. If compare reproduces legitimate drift but refresh fails in `auth.setup.spec.ts`, inspect the exported auth screenshot/trace and the real login entry point before blaming credentials. On staging, refresh may re-enter a fresh bootstrap path and a generic `Sign In` selector can hit the wrong control.
- If a combined staging Chromium refresh is noisy or stalls midway, split the work into deterministic subsets: public desktop/mobile first, then authenticated desktop/mobile with the same title set. That narrows whether the blocker is baseline drift, auth bootstrap reuse, or a single oversized page family, while still preserving CI-parity rendering.
- For public VR pages that call `app.cookies.hide()`, do not assume the first dismissal is final. A cookie-consent banner can re-inject after scroll/settle and before the screenshot assertion. Reapply cookie suppression immediately before the screenshot path, especially for desktop body-element captures like `Course Unit`, or you will get first-attempt/ retry divergence instead of a stable result.
- Docker snapshot runs can recreate the entire `test-results/` tree as root-owned, not just `test-results/visual-regression/.last-run.json`. If a later host-side `npm run tests:*` command fails in the reporter with `EACCES`, remove or `chown` the whole `test-results/` directory before rerunning.
- If terminal output is truncated or lost during a long Playwright sequence, inspect `test-results/*results.json` before rerunning everything. Files like `search-smoke-auth-results.json` and `visual-regression-results.json` are the authoritative record for `expected`/`skipped`/`unexpected`/`flaky`. When the original shell used `&&`, a fresh downstream result JSON implies the earlier command completed first.
- For staging smoke triage, treat `smoke-auth-results.json` with a `cliArgs.note` and empty `suites` as placeholder output only; fix the public smoke failures first. When a public page object lands on a destination route before asserting the page content (for example `AllCollectionsPage.isDisplayed()`), call `recoverFromRateLimitIfPresent()` before the heading assertions so a transient staging `429` page at the target URL does not masquerade as a selector drift. Likewise, smoke specs that probe internal links with `page.request.get()` should use bounded retries for retryable `429`/`5xx` responses instead of failing on the first transient status.
- In smoke workflows that chain several `npm run tests:*` Playwright commands, do not trust `test-results/*.json` to survive until the final artifact upload. A later Playwright invocation can remove `smoke-results.json` or `smoke-auth-results.json` entirely. Preserve each raw JSON into a stable artifact directory immediately after its corresponding metrics step and upload from that preserved location; otherwise a later placeholder can overwrite the only uploaded evidence.
- When summarizing Playwright JSON for dashboards, count failures from the final attempt status, not from any failed attempt in `.results[]`. Retry-healed tests should increment `Retries` while `Failed Tests` stays at zero if the final attempt passed or the overall test outcome is `flaky`.
- Rate limiting can affect any staging route. The same `recoverFromRateLimitIfPresent()` guard may be needed after route-specific waits or post-click assertions, not only inside `BasePage.open()`.
- If a full `npm run tests:app` rerun later surfaces different long-running public failures than the ones captured in the original workflow artifact, classify those separately instead of expanding the current fix scope blindly. The artifact-backed failed titles remain the source of truth for what the current GitHub Actions run actually broke.
- For Docker snapshot runs in a worktree, explicitly override `HEADED=false` unless you truly intend to run a headed browser under Xvfb. A worktree `.env` that still carries `HEADED=true` from local debugging can make `npm run tests:auth-bootstrap` fail inside the snapshot container with `Missing X server or $DISPLAY`, even when the auth credentials and target site are otherwise correct.
- Do not reuse a public visual-regression snapshot filename for a logged-in row once the authenticated experience has diverged. If `visual-regression-auth*.csv` and `visual-regression*.csv` both point at the same `imageFilename`, the auth and public suites will fight over one baseline. Split the auth row to an auth-specific filename such as `homepage-auth.png`, regenerate the auth baseline in Docker with the static user, and refresh the public baseline separately only if the public page also changed.
- After a Docker compare rerun, prefer the final Playwright status or `visual-regression-results.json` over the first mismatch excerpt in stdout. A run can still end `passed` with a single retry-healed `flaky` case, which is enough to mirror workflow behavior.

Recommended staging Chromium refresh workflow:

```bash
pushd e2e >/dev/null
set -e  # run as a script or in a subshell
set -a
[[ -f .env ]] && source .env
[[ -f .env.local ]] && source .env.local
set +a

export BASE_URL="https://staging.example.com"
export API_BASE_URL="https://identity.staging.example.com/v1"
export ENV="stg"
export TZ="UTC"
export E2E_PROJECT_ROOT=/app
export E2E_REUSE_LAST_RUN=1
export E2E_ALLOW_REUSE_ON_CI=1
export E2E_DIAGNOSTICS=0
export E2E_AUTH_SETUP_BROWSER=chromium
export E2E_SINGLE_AUTH_USER=1
export AUTH_STATIC_USER_MODE=1
export UPDATE_SNAPSHOTS=true

# Match the shared static account recorded in the reusable .auth/run-*/meta/run-meta.json.
# If .env.local already sets the correct staging account, preserve that value; otherwise export it explicitly here.
latest_meta=$(find .auth -path '*/meta/run-meta.json' | sort | tail -1)
jq '{authMode, staticUserEmail}' "$latest_meta"

docker compose -f docker-compose.snapshots.yml run --rm \
    -e BASE_URL -e API_BASE_URL -e ENV -e TZ \
    -e E2E_PROJECT_ROOT -e E2E_REUSE_LAST_RUN -e E2E_ALLOW_REUSE_ON_CI \
    -e E2E_DIAGNOSTICS -e E2E_AUTH_SETUP_BROWSER -e E2E_SINGLE_AUTH_USER \
    -e AUTH_STATIC_USER_MODE -e UPDATE_SNAPSHOTS \
    -e TEST_USER_EMAIL -e TEST_USER_PASS -e API_AUTH_TOKEN \
    playwright-snapshots \
    npx playwright test tests/e2e/visual-regression-auth.spec.ts tests/e2e/visual-regression.spec.ts \
        --config=visual-regression.config.ts \
        --project=chromium \
        --project=chromium-mobile \
        --project=chromium-auth \
        --project=chromium-mobile-auth

# Re-run without UPDATE_SNAPSHOTS to validate the committed baselines.
export UPDATE_SNAPSHOTS=false

docker compose -f docker-compose.snapshots.yml run --rm \
    -e BASE_URL -e API_BASE_URL -e ENV -e TZ \
    -e E2E_PROJECT_ROOT -e E2E_REUSE_LAST_RUN -e E2E_ALLOW_REUSE_ON_CI \
    -e E2E_DIAGNOSTICS -e E2E_AUTH_SETUP_BROWSER -e E2E_SINGLE_AUTH_USER \
    -e AUTH_STATIC_USER_MODE \
    -e TEST_USER_EMAIL -e TEST_USER_PASS -e API_AUTH_TOKEN \
    playwright-snapshots \
    npx playwright test tests/e2e/visual-regression-auth.spec.ts tests/e2e/visual-regression.spec.ts \
        --config=visual-regression.config.ts \
        --project=chromium \
        --project=chromium-mobile \
        --project=chromium-auth \
        --project=chromium-mobile-auth

popd >/dev/null
```

Recommended production public Chromium refresh workflow when auth failures are intentionally out of scope:

```bash
pushd e2e >/dev/null
set -e  # run as a script or in a subshell
set -a
[[ -f .env ]] && source .env
[[ -f .env.local ]] && source .env.local
set +a

export BASE_URL="https://app.example.com"
export ENV="prod"
export AUTH_STATIC_USER_MODE=1

# Reproduce only the public prod titles that failed in vr-test-results-json-standard.
docker compose -f docker-compose.snapshots.yml run --rm \
    -e BASE_URL -e ENV -e AUTH_STATIC_USER_MODE \
    -e TEST_USER_EMAIL -e TEST_USER_PASS \
    playwright-snapshots \
    npm run tests:visual-regression-chromium-public -- --grep '<public prod titles>'

# Refresh the stale public baselines in the same Docker render surface.
docker compose -f docker-compose.snapshots.yml run --rm \
    -e BASE_URL -e ENV -e AUTH_STATIC_USER_MODE \
    -e TEST_USER_EMAIL -e TEST_USER_PASS \
    playwright-snapshots \
    npm run tests:visual-regression-chromium-public:update -- --grep '<public prod titles>'

# Validate without UPDATE_SNAPSHOTS afterward.
docker compose -f docker-compose.snapshots.yml run --rm \
    -e BASE_URL -e ENV -e AUTH_STATIC_USER_MODE \
    -e TEST_USER_EMAIL -e TEST_USER_PASS \
    playwright-snapshots \
    npm run tests:visual-regression-chromium-public -- --grep '<public prod titles>'

popd >/dev/null
```

---

## Scripts

`e2e/package.json` is the source of truth. Example scripts by category:

### Smoke and regression

| Goal                                     | Script                                                        |
| ---------------------------------------- | ------------------------------------------------------------- |
| Public smoke + instructor hub public smoke | `npm run tests:app`                                |
| Hourly public smoke                      | `npm run tests:app-hourly-public`                  |
| Auth smoke + instructor hub auth smoke     | `npm run tests:app-e2e-chromium-auth-smoke`        |
| Hourly auth smoke                        | `npm run tests:app-hourly-auth`                    |
| Auth regression                          | `npm run tests:app-e2e-chromium-auth-regression`   |
| Search sorting auth regression           | `npm run tests:search-sorting-auth`                           |
| Localization regression                  | `npm run tests:app-localization-regression`        |
| Unpublished-content regression           | `npm run tests:app-unpublished-content-regression` |
| Public search smoke                       | `npm run tests:search-smoke`                            |
| Auth search smoke                         | `npm run tests:search-smoke-auth`                       |

### Bootstrap and local helpers

| Goal                                 | Script                                               |
| ------------------------------------ | ---------------------------------------------------- |
| Generic bootstrap                    | `npm run tests:auth-bootstrap`                       |
| Staging bootstrap                    | `npm run tests:stg-auth-bootstrap`                   |
| Local bootstrap with fallback chain  | `npm run tests:local-auth-bootstrap`                 |
| Local public smoke                   | `npm run tests:local-smoke`                          |
| Local auth smoke                     | `npm run tests:local-smoke-auth`                     |
| Local localization regression        | `npm run tests:local-localization-regression`        |
| Local auth regression                | `npm run tests:local-e2e-chromium-auth-regression`   |
| Local unpublished-content regression | `npm run tests:local-unpublished-content-regression` |

### Visual regression

| Goal                        | Script                                                                  |
| --------------------------- | ----------------------------------------------------------------------- |
| Chromium public compare     | `npm run tests:visual-regression-chromium-public`                       |
| Chromium public init        | `npm run tests:visual-regression-chromium-public:init`                  |
| Chromium public update      | `npm run tests:visual-regression-chromium-public:update`                |
| Chromium auth compare       | `npm run tests:visual-regression-chromium-auth`                         |
| Chromium auth init          | `npm run tests:visual-regression-chromium-auth:init`                    |
| Chromium auth update        | `npm run tests:visual-regression-chromium-auth:update`                  |
| Firefox public compare      | `npm run tests:visual-regression-firefox-public` (inactive/manual only) |
| Firefox auth compare        | `npm run tests:visual-regression-firefox-auth` (inactive/manual only)   |
| Chromium all projects       | `npm run tests:visual-regression-chromium:all`                          |
| Firefox all projects        | `npm run tests:visual-regression-firefox:all` (inactive/manual only)    |
| Local Chromium all projects | `npm run tests:local-visual-regression-chromium:all`                    |

### Cleanup utilities

| Goal                                       | Script                                |
| ------------------------------------------ | ------------------------------------- |
| Prune old runs                             | `npm run runs:cleanup`                |
| Preserve local fallback runs while pruning | `npm run runs:cleanup:local-fallback` |
| Remove screenshot clutter                  | `npm run runs:purge-screenshots`      |
| Remove Docker snapshot artifacts           | `npm run runs:purge-docker-artifacts` |

If a documented script is missing from `package.json`, search for its replacement instead of recreating it.

---

## CI and GitHub Actions

### Workflow inventory

List the `e2e-*` files in `.github/workflows/` and read their triggers before
calling one active. A typical set is:

| Workflow family   | Environment          | Typical triggers                          | What it runs                                         |
| ----------------- | -------------------- | ----------------------------------------- | ---------------------------------------------------- |
| Smoke             | staging, production  | after a release, schedule, manual         | public smoke, auth smoke, search smoke               |
| Regression        | staging, production  | after a release, manual                   | localization, auth, and unpublished-content coverage |
| Visual regression | staging, production  | after a release, manual                   | VR matrix: `standard`, `optional`                    |

### CI settings to confirm

| Setting           | Where to read it                                                     |
| ----------------- | -------------------------------------------------------------------- |
| Runner            | `runs-on` in the workflow; keep the existing label                   |
| Node              | `setup-node` input or `e2e/.nvmrc`                                   |
| Package manager   | `npm ci` in this example                                             |
| Working directory | `e2e`                                                                |
| Browser cache     | `~/.cache/ms-playwright`                                             |
| Timeout           | `timeout-minutes` on each job                                        |
| Diagnostics       | optional for manual dispatch; often enabled for post-release runs    |

### Workflow family nuances

- Smoke workflows can use more workers for public tests than for shared-account
  auth tests. A spec added to a smoke script affects smoke runtime and shared
  account state.
- Regression workflows should keep auth regression at 1 worker while tests share
  an account. Auth regression steps enable `ENABLE_GLOBAL_SETUP_TEARDOWN=true`.
  Add `--project=chromium-auth` only if the bootstrap succeeded.
- VR workflows use matrix legs `standard` and `optional` (with
  `continue-on-error: true`) and static credentials from repository secrets.

Worker gotchas:

- `e2e.config.ts`, `auth.config.ts`, and `visual-regression.config.ts` log
  worker selection with `requested`, `effective`, and `availableCpu`. Use those
  lines when auditing runner capacity.
- The worker helper clamps requested counts to exposed CPU. A workflow can
  request 8 workers and still run with 4 when the runner only exposes 4 CPUs.
- Keep dashboard worker env values such as `SMOKE_WORKER_COUNT` aligned with
  the step's real worker env, or dashboards will report stale concurrency.
- For stacked E2E PRs, a workflow dispatched from a child branch uses the child
  branch `head_sha`. If smoke changes are pushed after regression/visual are
  already open, rebase and push regression, then visual, before rerunning child
  workflows.

---

## Environment model

### Example tuples

| ENV     | BASE_URL                             | API_BASE_URL                                    |
| ------- | ------------------------------------ | ----------------------------------------------- |
| `prod`  | `https://app.example.com`            | `https://identity.example.com/v1`         |
| `stg`   | `https://staging.example.com`        | `https://identity.staging.example.com/v1` |
| `local` | `https://app.example.test:4443` | `https://identity.staging.example.com/v1` |

When switching the same worktree between staging and production runs, clear or
isolate `.auth/`, `test-results/`, and any reused run metadata first. Do not
source a staging `.env.local` for production CI parity; use `.env` plus explicit
production tuple overrides, or unset staging-only values before running the
production command.

When a git worktree does not carry its own `e2e/.env` or `.env.local`, do
not assume host-side Playwright or helper scripts will inherit the root
checkout's environment automatically. Source the root checkout env files
explicitly or copy the needed env files into the worktree before running local
commands. Otherwise fresh worktree commands can fail for the wrong reason:
missing config, wrong target tuple, or missing local helper binaries.
Likewise, do not treat `Cannot find module 'dotenv'` or similar config import
failures as proof that the suite wiring is wrong when the worktree has never
installed `e2e` dependencies locally. After switching a spec onto shared
fixtures such as `@/fixtures/diagnosticsFixture` or other imports that load
`config.ts`, run `npm ci` in that worktree's `e2e` before trusting the
failure signature.

### Local auth

Default: log in at `https://app.example.test:4443` with `AUTH_LOGIN_URL` unset.

### Runtime toggles

| Variable                     | Meaning                                                         |
| ---------------------------- | --------------------------------------------------------------- |
| `E2E_REUSE_LAST_RUN=1`       | reuse the newest compatible auth run locally                    |
| `E2E_FORCE_NEW_RUN=1`        | ignore reusable runs and mint a fresh one                       |
| `E2E_ALLOW_REUSE_ON_CI=1`    | opt into reuse on CI when debugging a workflow                  |
| `AUTH_STATIC_USER_MODE=1`    | use fixed credentials instead of identity provider provisioning           |
| `E2E_SINGLE_AUTH_USER=1`     | worker 0 logs in, later workers reuse duplicated artifacts      |
| `E2E_DIAGNOSTICS=1`          | enable console/network/perf diagnostics capture                 |
| `HEADED=true`                | local headed browser debugging                                  |
| `UPDATE_SNAPSHOTS=true`      | accept screenshot changes during VR runs                        |
| `PLAYWRIGHT_HTML_OPEN=never` | keep Playwright HTML reports non-interactive in autonomous runs |

For isolated worktree validation, the common override bundle is:

```bash
E2E_PROJECT_ROOT="$PWD" \
E2E_REUSE_LAST_RUN=0 \
E2E_FORCE_NEW_RUN=1
```

Use that bundle for host-side proof runs when you need to guarantee the current
worktree is not silently reusing artifacts from another checkout.

For CI-like production auth-regression repros, match the workflow more closely:

```bash
CI=true \
E2E_PROJECT_ROOT="$PWD" \
E2E_REUSE_LAST_RUN=0 \
E2E_FORCE_NEW_RUN=1 \
AUTH_WORKER_COUNT=1 \
E2E_WORKER_COUNT=1 \
E2E_SINGLE_AUTH_USER=1 \
ENABLE_GLOBAL_SETUP=false \
ENABLE_GLOBAL_SETUP_TEARDOWN=true \
npm run tests:app-e2e-chromium-auth-regression
```

### Worktree setup for VR and E2E fixes

To isolate a fix, reproduction, or baseline refresh, use these steps:

#### 1. Create a worktree

```bash
git fetch origin main
mkdir -p tmp/worktrees
git worktree add -b <branch-name> tmp/worktrees/<branch-name> origin/main
```

Use the project's own base branch and worktree location if they differ.

#### 2. Configure environment files

**Critical**: The worktree needs its own `.env` file configured for the target environment. Do not assume the worktree inherits environment configuration from the main checkout.

Copy or recreate the needed environment values in the E2E worktree, and confirm
that the destination is gitignored:

```bash
cp e2e/.env tmp/worktrees/<branch-name>/e2e/.env
```

Or create a new `.env` file in the worktree with the appropriate environment settings:

For production:

```bash
BASE_URL="https://app.example.com"
ENV="prod"
TEST_USER_EMAIL="<target static user email>"
TEST_USER_PASS="<target static user password>"
```

For staging:

```bash
BASE_URL="https://staging.example.com"
ENV="stg"
API_BASE_URL="https://identity.staging.example.com/v1"
TEST_USER_EMAIL="<target static user email>"
TEST_USER_PASS="<target static user password>"
API_AUTH_TOKEN="<token>"
```

#### 3. Use Docker for baseline regeneration

**Always** regenerate VR baseline images using the Docker snapshot workflow to ensure Linux-consistent rendering:

```bash
cd tmp/worktrees/<branch-name>/e2e
docker compose -f docker-compose.snapshots.yml run --rm \
    playwright-snapshots \
    bash -lc 'node --version && npx playwright --version'
```

If this reports that the image is missing, build once with
`docker compose -f docker-compose.snapshots.yml build`. Do not rebuild again
unless dependency, Dockerfile, or Playwright browser inputs changed.

For public-only updates:

```bash
docker compose -f docker-compose.snapshots.yml run --rm \
    playwright-snapshots \
    npm run tests:visual-regression-chromium-public:update
```

For authenticated updates:

```bash
docker compose -f docker-compose.snapshots.yml run --rm \
    playwright-snapshots \
    npm run tests:visual-regression-chromium-auth:update
```

For both public and auth updates:

```bash
docker compose -f docker-compose.snapshots.yml run --rm \
    playwright-snapshots \
    npm run tests:visual-regression-chromium-public:update

docker compose -f docker-compose.snapshots.yml run --rm \
    playwright-snapshots \
    npm run tests:visual-regression-chromium-auth:update
```

#### 4. Commit and push with hooks

Commit and push only when the user has asked for it. Review the image diff first.

```bash
# Install the project's git hooks first if the worktree does not have them.
git add e2e/tests/e2e/__screenshots__/
git commit -m "test(e2e): update <env> visual regression baselines"
git push origin <branch-name>
```

#### Common gotchas

- **Missing .env file**: Docker compose will use the bind-mounted worktree's `e2e` directory. If `.env` is missing or misconfigured, tests will fail or target the wrong environment.
- **Worktree-local host runs need explicit env sourcing**: If the worktree has no `e2e/.env` or `.env.local`, source the root checkout env files before `npm run` / `npx playwright test` commands, or copy the env files into the worktree first.
- **Wrong environment snapshots**: Without the correct `ENV` variable, baselines will be written to the wrong subdirectory (`prod/`, `stg/`, or `local/`).
- **Static user credentials**: For VR baseline regeneration, always use the
  target environment's configured static `TEST_USER_EMAIL` and
  `TEST_USER_PASS`; never create a fresh identity-provider user for visual regression.
- **Husky hooks**: Worktrees created from a branch may need local Husky setup.
  Install or repair hooks before the first git write path instead of bypassing
  validation.
- **HEADED flag**: If your main checkout's `.env` has `HEADED=true` for local debugging, explicitly override it to `false` in the worktree `.env` or Docker will fail with "Missing X server" errors.
- **Docker image caching**: The snapshot container image is built once and reused. Use `docker compose -f docker-compose.snapshots.yml run --rm ...` during normal compare/refresh loops. If dependencies, the Dockerfile, or Playwright browser versions changed, run `docker compose -f docker-compose.snapshots.yml build` once before returning to normal cached `docker compose run --rm` commands.

Use that full bundle when you need CI-like production auth-regression parity.
Weaker local runs can silently reuse the wrong auth artifacts or miss the same
teardown behavior the workflow uses.

Static auth is a deliberate debugging mode, not an automatic replacement for
ephemeral auth setup. Prefer the repo default ephemeral path for regression and
smoke coverage unless the scenario is read-only and you have already proven the
target static account can complete login in that environment. Static credentials
can still fail because of account state or terms/login interstitials, while ephemeral provisioning can fail independently when API
credentials are missing or invalid.

For unattended terminal runs, force `PLAYWRIGHT_HTML_OPEN=never` unless the
user explicitly asks for the interactive report UI. Prefer result JSON,
`trace.zip`, screenshots, and static HTML artifacts over `npx playwright
show-report` or `--ui` flows that wait indefinitely for manual shutdown.

When `MyLibraryPage.openTab("In Progress")` appears to click successfully but
the page remains on `Activity`, treat the selected-state check as the source of
truth rather than the raw click log. A stable fallback is the canonical route
query (`?tab=inProgress`). Prefer page-object helpers that
verify the requested tab becomes active and only then assert downstream content.

---

## Anti-patterns

- Do not import page-object classes directly into specs.
- Do not add new maintained tests under `tests/blocked-tests/`.
- Do not use direct `process.env` reads in tests or page objects when `runtimeConfig` already exposes the value.
- Do not describe local auth as requiring a legacy login override when the default login works without one.
- Do not diagnose auth or selector failures from screenshots alone when live browser-state inspection is available through an available browser tool.
- Do not assume every logged-in Browse content-type landing page is sortable or even distinct across environments; verify the live route and controls before choosing menu-navigation selectors or browse-page sort assertions.
- Do not assume a deep link, a button label, or a token-authenticated shell proves that the CMS authoring UI is ready. Prove the workspace route, content list, and create control in a live session before freezing selectors.
- Do not reuse the same CMS saved-session filename across staging and production in the same worktree. Keep env-specific session files and resolve them from the active env.
- Do not silently accept a saved-session export whose cookies/origins only match a broad parent domain such as `.example.com` when you are installing a staging/prod-specific CMS session file. Require an exact host match unless an explicit override flag is set.
- Do not end autonomous Playwright runs with `npx playwright show-report`, `--ui`, or HTML reporter auto-open; force non-interactive reports unless the user explicitly asks for the viewer.
- Do not conclude that a newly fixture-backed spec is broken until the worktree has its own `e2e/node_modules` via `npm ci`. Shared fixture imports pull `config.ts`, and a missing local install can masquerade as a bad test refactor.
- Do not create one-off VR test functions instead of adding CSV rows.
- Do not log or commit raw storage-state payloads, cookies, or auth tokens.
- Do not treat a host-side auth/bootstrap pass as proof of the current worktree if the log still reports another checkout's `E2E_PROJECT_ROOT` or a reused `RUN_ID`.
- Do not treat disabled, manual-only, or historical workflows as active references. Check triggers and recent runs.
- Do not treat Firefox visual-regression scripts as active CI references unless a workflow runs them.
- Do not use a generic card selector as the sole proof that a filtered view works. First verify that the requested tab or filter is active; a click can be a no-op while the UI stays on the default view.
- Do not use broad completion, sidebar, or chrome text as the sole proof that a course, collection, or article reached a terminal state.
- Do not click `Mark step as incomplete` while trying to advance progress; it means the current step is already complete.

---

## Examples

### Correct fixture import and page-object usage

```typescript
import { test, expect } from "@/fixtures/diagnosticsFixture";
import { PageManager } from "@/page-objects/index";
import { runtimeConfig } from "@/config";

test("public user can open the home page", async ({ page }) => {
    const app = new PageManager(page);
    await app.homePage.open();
    await app.homePage.isDisplayed();
    await expect(page).toHaveURL(runtimeConfig.BASE_URL);
});
```

### Correct auth guard in an authenticated suite

```typescript
import { test } from "@/fixtures/diagnosticsFixture";
import { AUTH_PROJECTS } from "@/config";

test.describe("[app smoke] @smoke @auth", () => {
    test.describe.configure({ mode: "serial" });

    test.beforeEach(async ({ authStatus }, testInfo) => {
        test.skip(
            !(AUTH_PROJECTS as readonly string[]).includes(
                testInfo.project.name,
            ),
            "Requires authenticated project",
        );
        test.skip(!!authStatus && !authStatus.success, "Authentication failed");
    });
});
```

### Correct server-unreachable skip pattern

```typescript
test.beforeEach(async ({ page }) => {
    const app = new PageManager(page);
    try {
        await app.homePage.open();
    } catch (error) {
        if (
            error instanceof Error &&
            error.message.includes("ERR_CONNECTION_REFUSED")
        ) {
            test.skip(true, "server unreachable — skipping suite");
        }
        throw error; // reached only for other errors; test.skip() throws
    }
});
```

### Correct local auth tuple

```bash
BASE_URL=https://app.example.test:4443
API_BASE_URL=https://identity.staging.example.com/v1
ENV=local
```

---

## Verification checklist

- [ ] Spec files import fixture-backed `test` and `expect`.
- [ ] Cross-directory imports use the `@/` alias.
- [ ] New page objects live under `page-objects/app/` and are exposed through `PageManager`.
- [ ] Auth docs and comments describe the default login flow, and label any legacy override as optional.
- [ ] Visual-regression guidance references CSV-driven coverage and current script names.
- [ ] CI guidance references the checkout's active E2E workflow families (see `github-workflows.instructions.md`).
- [ ] No auth artifacts or secrets were added to version control.
- [ ] Specs use the shared login helper, not a copy of the login steps.

## Change and maintenance metadata

- Update the `Last verified` comment on every substantive edit.
- Keep this file aligned with `e2e/README.md` and `.claude/rules/e2e/playwright.md` (when present).
- Re-verify against `e2e/package.json`, `e2e/config.ts`, and the checkout's active workflow inventory whenever auth flow or CI behavior changes.
