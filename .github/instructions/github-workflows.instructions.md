---
description: GitHub workflow conventions for .github/workflows — naming, trigger patterns, reusable workflow usage, runner and tooling rules, and E2E workflow families.
applyTo: ".github/workflows/**/*.yml, .github/workflows/**/*.yaml"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD060 -->

# GitHub workflows instructions

## Purpose

This file guides changes to `.github/workflows/`. It covers workflow families, reusable deploy workflows, runner and toolchain expectations, and the distinction between maintained, manual, inactive, and historical workflow surfaces.

Workflow file names, package scripts, directories, versions, and worker counts below are examples. Confirm each one in the current checkout before using it.

## Scope

- Applies to all files in `.github/workflows/`.
- Build the maintained workflow inventory from the checkout before editing:
  - validation and release entrypoints, such as `backend-validate.yml`, `frontend-validate.yml`, and `manual-release.yml`
  - active E2E workflow families
  - reusable deploy workflows, identified by `on: workflow_call`
- For E2E-specific behavior, use this file alongside the project's E2E CI documentation and `.github/instructions/e2e-playwright-tests.instructions.md`.

## Quick start

Run these read-only checks from the repository root:

```bash
ls .github/workflows
rg -n "workflow_call|workflow_run|schedule:|workflow_dispatch" .github/workflows
rg -n "runs-on|node-version|working-directory|timeout-minutes" .github/workflows
gh workflow list
```

`gh workflow list` shows whether a workflow is enabled, not whether the team still relies on it. Check recent runs and project documentation before calling a workflow active.

## Required conventions

### Naming and file rules

- Use `.yml` for new workflow files unless the repository has standardized on `.yaml`.
- Use kebab-case names.
- Keep environment-specific E2E workflows as separate files when their triggers, secrets, or coverage differ.

### Action and tooling rules

- Follow the repository's existing action-pinning policy. Do not convert tags to commit SHAs, or the reverse, as a side effect of another change. Raise unpinned third-party actions as a separate security decision.
- Read the Node version from the project's version file or the maintained workflows, and use one source across related jobs.
- Use the lockfile install command for the package manager in that directory, such as `npm ci`.
- Cache Playwright browsers at `~/.cache/ms-playwright` and include the Playwright version in the cache key.

### Runner and reusable workflow rules

- Keep the runner label used by the maintained workflow family. Moving between GitHub-hosted and self-hosted runners changes CPU count, installed tools, network access, and trust boundaries.
- Register self-hosted labels in `.github/actionlint.yaml`.
- Route deployments through the reusable workflows instead of duplicating deploy steps.
- Pass only the secrets a reusable workflow needs. If the repository uses `secrets: inherit`, preserve it on existing callers unless the task is to narrow access.
- Never run untrusted pull request code on a privileged or persistent self-hosted runner.

### E2E inventory rules

- Do not document the E2E inventory with exact counts that will go stale.
- Do not infer active use from file presence or workflow metadata alone.
- Do not use manual, specialized, or historical workflow files as templates for new active work.
- Accessibility workflows often use separate configuration. Do not copy their runner, install, or import assumptions into smoke, regression, or visual-regression work without checking.

## Example workflow families

| Family | Example file | Typical triggers | Role |
| --- | --- | --- | --- |
| Staging smoke | `e2e-smoke-stg.yml` | `schedule`, `workflow_run` after release, `workflow_dispatch` | public and authenticated smoke, search smoke |
| Staging regression | `e2e-regression-stg.yml` | `workflow_run` after release, `workflow_dispatch` | localization, authenticated, and unpublished-content regression |
| Staging visual regression | `e2e-visual-regression-test-stg.yml` | `workflow_run` after release, `workflow_dispatch` | visual regression matrix |
| Production smoke | `e2e-smoke-prod.yml` | `workflow_run` after release, `workflow_dispatch` | public and authenticated smoke |
| Production regression | `e2e-regression-prod.yml` | `workflow_run` after release, `workflow_dispatch` | non-destructive regression coverage |
| Production hourly smoke | `e2e-hourly-smoke-prod.yml` | `schedule`, `workflow_dispatch` | availability signal |
| Build and deploy | `build-and-deploy.yml` | `workflow_call` | build and deploy a service or job |
| Promote and deploy | `copy-and-deploy.yml` | `workflow_call` | promote a tested image and deploy it |

## Trigger patterns

A typical E2E workflow runs after a release workflow and supports manual dispatch:

```yaml
on:
  workflow_run:
    workflows: ["Manual Release"]
    types:
      - completed
  workflow_dispatch:
    inputs:
      diagnostics:
        description: "Enable devtools diagnostics instrumentation (E2E_DIAGNOSTICS=1)"
        required: false
        default: false
        type: boolean
```

- The `workflows` value must match the upstream workflow's `name`, not its file name.
- `completed` also fires after a failed upstream run. Gate jobs on `github.event.workflow_run.conclusion == 'success'` when the test needs a successful release.
- `workflow_run` uses the workflow file from the default branch. Check out the intended SHA explicitly when the test must match the released revision.

## Workflow-family specifics that matter

### Smoke workflows

- Run public smoke before authenticated smoke so that an auth failure does not hide a public outage.
- Set an explicit job timeout, for example `timeout-minutes: 60`.
- Use more workers for independent public tests than for tests that share an account. For example, use `E2E_WORKER_COUNT=8` for public smoke and `E2E_WORKER_COUNT=2` with `AUTH_WORKER_COUNT=2` for authenticated smoke.
- When a package script runs more than one spec, preserve that coverage when changing the script or the workflow command.
- A single spec only benefits from extra workers when it opts into Playwright parallel mode.
- Make shared-account auth strategy explicit (for example `E2E_SINGLE_AUTH_USER=1`) when authenticated smoke tests reuse one account.
- Enable diagnostics automatically on `workflow_run` and keep manual dispatch diagnostics opt-in via a `type: boolean` `workflow_dispatch` input (not string choice lists).

### Regression workflows

- Set explicit `permissions: contents: read`.
- Bootstrap auth with one worker, and make dependent authenticated steps conditional on its success.
- Keep authenticated regression at one worker while tests mutate shared user state. Raise it only after those flows use isolated users or prove parallel safety.
- Enable global setup and teardown only in the steps that need it, for example with `ENABLE_GLOBAL_SETUP_TEARDOWN=true`.

### Visual regression workflows

- A `standard` and `optional` matrix with `fail-fast: false` keeps one leg's failure from hiding the other.
- Use `continue-on-error: true` only on a leg the team has agreed is non-blocking.
- Read static test credentials from environment-specific secrets. Never print them.
- Keep baseline updates in a separate, reviewed path from comparison runs.

## Worker-count rules for E2E workflows

- Check both the workflow environment and the Playwright spec before changing worker counts. A higher value only helps when Playwright can schedule enough independent tests.
- If the E2E configuration logs requested workers, effective workers, and available CPU, use those values before guessing runner capacity.
- If a worker resolver clamps requests to available CPU, do not raise the request merely because a larger runner is visible in a log.
- Use `test.describe.configure({ mode: "parallel" })` for independent public, search, localization, and unpublished-content tests. Keep shared-account tests that mutate state serial.
- Keep metrics and dashboard worker variables in sync with the worker count used in that step.

## Artifact expectations for E2E

Upload the evidence a reviewer needs to classify a failure, including after a failed step:

- HTML reports and raw JSON results
- traces, screenshots, and visual diffs
- sanitized auth events
- metrics JSON and Markdown dashboards
- diagnostics bundles when enabled

Exclude saved auth state, cookies, and tokens. Traces and network logs can contain them, so set a short retention period and limit access. When debugging CI, pull these artifacts before guessing at root cause.

## Release and deploy rules

- Use reusable workflows instead of duplicating deploy logic.
- Check whether build-time variables are embedded in the frontend image. If they are, rebuild it for production rather than promoting the staging image.
- Backend images can usually be promoted unchanged when configuration is supplied at runtime.
- Verify whether a deployment shifts all traffic immediately, and document the rollback command.

## Current-state gotchas

- A workflow directory can contain snapshot, accessibility, one-off, and superseded workflows. Document which ones are maintained in the project's own CI guide.
- A legacy `.yaml` file in a `.yml` repository is not a reason to add more.
- If an inactive workflow becomes active again, update its setup before relying on it.

## Stack-specific examples

### E2E workflow skeleton

Replace the runner, versions, paths, and script with values from the checkout.

```yaml
name: E2E Smoke Tests (Production)

on:
  workflow_run:
    workflows: ["Manual Release"]
    types:
      - completed
  workflow_dispatch:

permissions:
  contents: read

defaults:
  run:
    working-directory: e2e

jobs:
  smoke-tests:
    if: github.event_name != 'workflow_run' || github.event.workflow_run.conclusion == 'success'
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version-file: e2e/.nvmrc
          cache: npm
          cache-dependency-path: e2e/package-lock.json
      - run: npm ci
      - uses: actions/cache@v4
        with:
          path: ~/.cache/ms-playwright
          key: ${{ runner.os }}-playwright-${{ hashFiles('e2e/package-lock.json') }}
      - run: npx playwright install --with-deps chromium
      - run: npm run tests:app
```

### Reusable workflow call

```yaml
jobs:
  deploy:
    uses: ./.github/workflows/build-and-deploy.yml
    with:
      ENVIRONMENT: staging
      CLOUD_RUN_NAME: app-backend
      CLOUD_RUN_TYPE: service
      CONTEXT_PATH: ./backend
      TAG: ${{ github.sha }}
    secrets: inherit
```

## Verification checklist

- [ ] Workflow file uses the repository's extension and kebab-case naming.
- [ ] Referenced workflows, scripts, directories, and version files exist in the checkout.
- [ ] Runner labels match the maintained family, and self-hosted labels are registered with actionlint.
- [ ] Jobs set explicit permissions and timeouts.
- [ ] `workflow_run` jobs handle unsuccessful upstream runs deliberately.
- [ ] Reusable workflow callers pass the required inputs and secrets.
- [ ] New work does not copy from inactive workflows.
- [ ] Action pinning follows the repository's policy.
- [ ] Manual diagnostics inputs use boolean `workflow_dispatch` inputs, not string choice lists.
- [ ] `actionlint` passes when it is available.

## Change and maintenance metadata

- Update the `Last verified` comment on every substantive edit.
- Re-verify the active workflow inventory when workflows are added, disabled, or renamed.
- Keep this file aligned with the project's E2E CI documentation when CI behavior changes.
