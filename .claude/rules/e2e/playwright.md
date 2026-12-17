---
description: Playwright E2E conventions — project discovery, worktree isolation, fixtures, page objects, auth, visual regression, CI triage, data management, and anti-patterns.
paths:
    - "**/e2e/**/*.ts"
    - "**/e2e/**/*.js"
    - "**/e2e/**/package.json"
    - "**/*.spec.ts"
    - "**/playwright*.config.ts"
---

<!-- markdownlint-disable MD013 MD024 MD033 MD060 -->

# E2E Playwright tests instructions

## Purpose

Guidance for writing, running, and diagnosing Playwright tests. Existing project
fixtures, page objects, scripts, and environment rules take precedence over the
generic examples here. Names such as `PageManager`, `diagnosticsFixture`, and
`E2E_PROJECT_ROOT` illustrate common abstractions; confirm that an equivalent
exists before using it.

## Discover the project first

```bash
git ls-files | grep -E '(^|/)playwright[^/]*\.config\.(ts|js|mjs)$|\.spec\.(ts|js)$' | head -50
git grep -nE '"(test|tests|e2e)[^"]*":' -- '*package.json'
git grep -nE 'extend(<|\()|globalSetup|globalTeardown|storageState|snapshotPathTemplate' -- '*.ts' '*.js'
```

Establish these facts before editing:

1. Test root, package manager, lockfile, and supported scripts.
2. Playwright projects, browser targets, and which config each script selects.
3. Which module exports the project's `test` and `expect`.
4. Page-object entrypoint and locator convention.
5. Environment loader, target URLs, and allowed environments.
6. Auth method, account ownership, and cleanup behavior.
7. Snapshot renderer and baseline directory.
8. Active CI workflows, separated from manual or historical ones.

## Worktree isolation

Run E2E fixes, validation, and baseline refreshes in a dedicated worktree based
on the intended target branch. Generated screenshots, auth state, reports, and
results must not land in an unrelated checkout.

- For a fix, branch from the target branch's current remote tip.
- To test behavior that exists only on another branch, create a scratch worktree
  from that branch tip.
- Treat the root checkout as a read-only reference. Copy only the ignored
  environment values that the task is authorized to use.
- If the project supports an artifact-root override, point it to the active
  worktree. A run that logs another checkout's root or reuses its run ID is not
  evidence for the current worktree.
- Read variable names from the live config; do not invent suffixed aliases.

If a run fails with an environment mismatch or missing auth variable, check the
worktree-local environment before debugging test code. Missing sibling services
can also look like 404 or 500 application failures; verify those dependencies
before adding a skip or reporting a regression.

## Recommended structure

```text
<e2e-directory>/
├── playwright.config.ts
├── config.ts                 # Typed, validated environment access
├── tests/
│   ├── auth.setup.spec.ts
│   ├── smoke/
│   ├── regression/
│   └── visual/
├── fixtures/
│   ├── auth.ts               # Per-worker identity and storage state
│   └── diagnostics.ts        # Console, network, and page errors
├── page-objects/
│   ├── base.ts
│   ├── index.ts              # Central access, if the project uses one
│   └── components/
├── api/                      # Supported setup and cleanup APIs
└── utils/
```

Follow the existing layout instead of reorganizing it during a test change.

---

## Core conventions

### Use project fixtures

When the project augments Playwright, import its exports:

```typescript
// Correct when the project provides this fixture.
import { test, expect } from "@/fixtures/diagnostics";
import type { Page } from "@playwright/test";

// This bypasses project auth, diagnostics, and cleanup.
// import { test, expect } from "@playwright/test";
```

Config and fixture files can import directly from `@playwright/test`. A
specialized lane that does so is not necessarily a template for other specs.

### Use the established path alias and page-object hub

```typescript
import { PageManager } from "@/page-objects";
import { runtimeConfig } from "@/config";

const app = new PageManager(page);
await app.homePage.open();
await app.homePage.isDisplayed();
```

- If tests access page objects through one hub, expose new ones there.
- Lazy getters avoid constructing every page object for each test.
- Do not extend a deprecated page-object family for new coverage.

### Extend the existing base class

```typescript
export class CatalogPage extends BasePage {
    readonly pagePath = "/catalog";

    async open() {
        await this.page.goto(this.pagePath, {
            waitUntil: "domcontentloaded",
        });
    }

    async isDisplayed() {
        await expect(
            this.page.getByRole("heading", { name: "Catalog", level: 1 }),
        ).toBeVisible();
    }
}
```

```typescript
private _catalogPage?: CatalogPage;

get catalogPage(): CatalogPage {
    return (this._catalogPage ??= new CatalogPage(this.page));
}
```

Use page objects for reusable interactions. Keep test-specific assertions in
the test so its claim is visible.

### Choose parallelism from state ownership

```typescript
test.describe("catalog", { tag: ["@smoke", "@public"] }, () => {
    test.describe.configure({ mode: "parallel" });
});

test.describe("account changes", { tag: ["@smoke", "@auth"] }, () => {
    test.describe.configure({ mode: "serial" });
});
```

A single spec may occupy one worker even when CI requests eight. Parallelize
only independent tests. Keep mutations of a shared account serial, or allocate
one account per worker.

### Never hide missing named content

If a test targets a named record, fail clearly when it is missing. Do not open
the first unrelated result. Document deliberate environment-specific choices in
the spec or its data.

### Guard authenticated projects

```typescript
test.beforeEach(async ({ authStatus }, testInfo) => {
    test.skip(
        !AUTH_PROJECTS.includes(testInfo.project.name),
        "Requires an authenticated project",
    );
    expect(authStatus.success, "Authentication bootstrap failed").toBe(true);
});
```

Skipping an incompatible project is reasonable. Skipping after failed auth can
turn a broken login into a green run; follow the project's contract and make any
such skip visible in the result.

### Handle an unavailable local server explicitly

```typescript
try {
    await app.homePage.open();
} catch (error) {
    if (
        runtimeConfig.allowOfflineSkip &&
        error instanceof Error &&
        error.message.includes("ERR_CONNECTION_REFUSED")
    ) {
        test.skip(true, "Local server is unavailable");
    }
    throw error;
}
```

Never use this exception in CI or for deployed environments. An unreachable
deployment is a failure.

### Centralize configuration and paths

Read environment values through the typed config object rather than scattering
`process.env` through tests. Reuse existing path helpers for auth, reports, and
diagnostics. Keep timeouts configurable and prefer `test.slow()` over unexplained
per-test literals.
- Tag automated browser traffic consistently through shared configuration, and do
  not override the marker in individual tests.

### Prefer supported setup APIs

Create test data through supported APIs or fixtures. Avoid direct database
writes because they bypass application rules and couple tests to storage. Every
setup mutation needs an owner, a unique identifier, and bounded cleanup.

---

## Locators, waiting, and state proof

Prefer locators in this order, unless the project documents another policy:

1. `getByRole()` with an accessible name.
2. `getByLabel()` or another user-facing attribute.
3. Scoped `getByText()` for unique content.
4. An existing explicit test ID.
5. A narrow CSS fallback with a reason.

Scope the locator to the state being tested. Broad patterns such as
`/complete/i` or `Continue` can match progress text, navigation, or another card.

To prove a transition, assert a terminal signal that appears only after the
action: a confirmation dialog, checked state, resulting route, next-item action,
or persisted server response. For example, a control labelled **Mark as
incomplete** usually means an item is already complete. Clicking it moves the
state backward.

- Use web-first assertions, `waitForURL()`, or a specific response predicate.
- Avoid `waitForTimeout()`. Wait for the state that makes the next step valid.
- Use short, bounded probes for optional dialogs. Do not place a full timeout
  inside a retry loop for a state that is usually absent.
- Do not add `force: true` to bypass an overlay before finding its cause.
- Avoid `networkidle` as a general readiness signal; polling and analytics can
  prevent it from settling.

### Structure and tags

```typescript
test.describe("catalog", { tag: ["@smoke", "@public"] }, () => {
    test("visitor filters the catalog by topic", async ({ page }) => {
        const app = new PageManager(page);
        await app.catalogPage.open();
        await app.catalogPage.selectTopic("Example topic");
        await expect(page).toHaveURL(/topic=example-topic/);
        await expect(
            page.getByRole("link", { name: "Example item" }),
        ).toBeVisible();
    });
});
```

Name a test after user-observable behavior. Prefer structured tags over tags
embedded in titles.

---

## Fixtures and authentication

A typical chain is:

```text
@playwright/test -> auth fixture -> diagnostics fixture -> spec
```

The auth fixture should provide an unauthenticated context to public projects
and a verified, isolated state to authenticated ones. The diagnostics fixture
should capture console errors, page errors, failed requests, and response status
without recording secret headers or bodies.

### Auth modes

| Mode | Good fit | Main risk |
| --- | --- | --- |
| Fresh ephemeral user | Mutating regression tests | Provisioning and cleanup |
| Compatible reused state | Fast local iteration | Expiry or wrong environment |
| One login shared by workers | Read-mostly checks | Cross-test mutations |
| Static test account | Stable visual baselines | Shared state and account policy |

Use only an authorized account for the target environment. Static credentials
are not an automatic replacement for failed ephemeral setup.

### Auth artifacts

Keep storage state and metadata in an ignored per-run directory:

```text
.auth/run-<id>/
├── storage/<project>-<worker>.json
└── meta/run.json            # Environment, project, time, and auth mode
```

Validate environment, base URL, identity, age, and project before reuse. Never
log, upload, or commit storage state, cookies, tokens, or passwords.

### Diagnose auth failures

1. Run the auth setup project alone with a worktree-local artifact root.
2. If it passes while the target test fails, inspect the authenticated route
   before changing login selectors. An auth-tagged failure can be a route or
   product failure.
3. If it fails, inspect the live accessible page and redirect chain. A page can
   show several **Sign in** controls; choose the one used by the intended flow.
4. Check for consent, terms, rate-limit, or account-state interstitials.
5. Fix the shared login helper, not each affected spec.

Use browser state and accessible controls as primary evidence. Screenshots are
supporting proof.

---

## Visual regression

### Add coverage through existing data

If cases are driven by CSV or another table, add a row with the URL, unique image
name, viewport, readiness locator, and masks. Do not create a one-off test
function. Use different baseline names for public and authenticated states when
their content differs.

### Use the CI renderer

Fonts, browsers, and operating systems affect pixels. Generate committed
baselines with the same renderer as CI, usually a pinned container:

```bash
docker compose -f <snapshot-compose-file> run --rm <snapshot-service> \
    npm run <visual-compare-script> -- --grep '<exact title>'
```

Host runs are useful for diagnosis but usually not for committed baselines. With
bind-mounted source, rebuild the image only when the Dockerfile, dependencies,
lockfile, or browser version changes.

### Refresh workflow

1. Download the failed run's expected, actual, and diff images.
2. Decide whether the cause is a product regression, content drift, unstable
   rendering, environment failure, or intentional change.
3. Reproduce the exact titles in the CI renderer.
4. If the change is intentional, refresh only affected titles and projects.
5. Inspect Git changes and restore unrelated snapshots created by your command.
6. Compare again with updating disabled.
7. Review the images themselves before committing.

### Gotchas

- `--grep` filters titles, not projects. Add `--project` to avoid rewriting
  desktop images during a mobile-only refresh.
- Baselines can be environment-specific. Refreshing production does not refresh
  staging.
- The same height difference on nearly every mobile page suggests shared layout
  or baseline drift, not many unrelated failures.
- Consent banners can reappear after scrolling. Dismiss or suppress them just
  before capture.
- Set `HEADED=false`, or the project's equivalent, in a container without a
  display server.
- Container runs can create root-owned results. Check ownership before a later
  host run and repair only generated files you own.
- An update can fail while a compare works because it starts a fresh auth path.
  Inspect the auth trace before blaming credentials.
- Split a noisy refresh into public desktop, public mobile, and authenticated
  groups with the same title set.
- If a container reuses bind-mounted auth, export snapshots to an isolated
  directory so the resulting baseline diff stays clear.

---

## Environments and commands

Read target URLs and scripts from the project. Treat the environment as one
tuple: name, application URL, API URL, identity, and data policy. Overriding only
one value can send staging credentials to production or validate mixed systems.

```bash
BASE_URL="https://app.staging.example.com" \
API_BASE_URL="https://api.staging.example.com/v1" \
ENV="staging" \
PLAYWRIGHT_HTML_OPEN=never \
npm run <smoke-script> -- --project=<project>
```

Before switching environments, isolate or clear only your own auth state and
results. For a clean proof run, use the project's supported options to disable
reuse and create a new run.

Common iteration commands:

```bash
npm ci
npx playwright test <spec> --config=<config> --project=<project> --list
npx playwright test <spec> --config=<config> --project=<project> --grep '<title>'
npx playwright test <spec> --config=<config> --project=<project> --repeat-each=5 --retries=0
```

For unattended runs, avoid `--ui`, `show-report`, and auto-opening HTML reports
because they can wait for manual shutdown. Read JSON, traces, and screenshots
instead.

---

## CI triage

1. Record the workflow run, attempt, head revision, job, and failed command.
2. Download artifacts before rerunning. Logs alone can truncate failures.
3. Use final test outcome from JSON. `flaky` means a retry passed; report it
   separately from an unexpected failure.
4. Compare the first relevant error with trace, network, and screenshot evidence.
5. Reproduce the exact title, project, worker count, and environment.
6. Classify it as product regression, test defect, flake, infrastructure, auth,
   environment, content, or baseline drift.
7. Fix the demonstrated cause and rerun the exact failed lane.

Additional checks:

- An empty placeholder result after an earlier failed command does not prove that
  the downstream suite ran.
- Preserve raw JSON between chained commands; a later run may delete it.
- Treat `429` and transient `5xx` responses as infrastructure evidence. Use
  bounded retries only where the contract permits them, and keep them visible.
- A later rerun can expose unrelated failures. Keep them separate from the
  original run's failure set.
- For stacked branches, confirm that the workflow tested the updated parent and
  child revisions.

See [github-workflows.md](../infrastructure/github-workflows.md) for workflow
structure, permissions, and worker-count guidance.

---

## Anti-patterns

- Bypassing augmented fixtures in maintained specs.
- Adding tests to an ignored or blocked directory and reporting coverage.
- Reading environment variables directly when a typed config exists.
- Increasing retries or timeouts without evidence about the cause.
- Parallelizing tests that mutate one account.
- Accepting broad page text as proof of completion.
- Updating every baseline to make one visual comparison pass.
- Diagnosing selectors from a screenshot when the live DOM is available.
- Treating a pass from another worktree or environment as current evidence.
- Logging or committing authentication state.

## Verification checklist

- [ ] The test uses the project's fixtures, alias, page objects, and config.
- [ ] It fails for the intended regression and asserts user-visible behavior.
- [ ] Setup data is isolated and cleaned up without direct database writes.
- [ ] Parallelism matches account and data ownership.
- [ ] The exact spec, project, and relevant failure path ran.
- [ ] Visual changes were reviewed in the CI renderer and reran without updates.
- [ ] Final, flaky, skipped, and infrastructure outcomes are reported separately.
- [ ] Git contains no auth state, credentials, reports, or unrelated snapshots.
