---
description: GitHub workflow conventions — inventory discovery, naming, triggers, permissions, reusable workflows, runners, E2E lanes, worker counts, and artifacts.
paths: [".github/workflows/**/*.yml", ".github/workflows/**/*.yaml"]
---

<!-- markdownlint-disable MD013 MD060 -->

# GitHub workflows instructions

## Purpose and scope

These rules apply to `.github/workflows/`. They cover conventions that hold
across repositories. Discover workflow names, runner labels, tool versions, and
the maintained inventory from the current checkout before editing.

For E2E behavior, read this with [playwright.md](../e2e/playwright.md) and the
repository's own CI documentation.

## Discover the active surface

```bash
git ls-files .github/workflows .github/actions
git grep -nE '^name:|^  (push|pull_request|workflow_run|workflow_call|workflow_dispatch|schedule):' -- .github/workflows
git grep -nE 'runs-on:|uses:|permissions:|working-directory:' -- .github/workflows
```

Classify each relevant file before using it as a template:

| Class | Evidence |
| --- | --- |
| Active | Named by current docs, required checks, or recent authorized run history |
| Reusable | `workflow_call`, with callers in the checkout |
| Manual or specialized | `workflow_dispatch` only, with a narrow documented purpose |
| Historical | Superseded, disabled, or using an obsolete toolchain |

A file's presence or metadata does not prove active use. Prefer an active
sibling as the pattern source, and do not record exact workflow counts in
documentation because they go stale.

## Required conventions

### Naming and files

- Follow the existing extension; prefer `.yml` and kebab-case for new files.
- Give workflows and jobs stable names. Required checks refer to them, so
  renaming one can block merges.
- Keep staging and production entrypoints separate when their credentials,
  approvals, or triggers differ. Share the body through a reusable workflow.

### Actions and tools

- Follow the repository's pinning policy. Full commit SHAs give the strongest
  supply-chain guarantee, especially for third-party actions. Do not mix a
  repository-wide pinning migration into unrelated work.
- Take Node, Go, and package-manager versions from the repository's version
  files or current workflows instead of copying a literal from an example.
- Use the lockfile-preserving install command, such as `npm ci`,
  `yarn install --immutable`, or `go mod download`.

### Permissions and untrusted input

- Declare least-privilege `permissions`, starting from `contents: read`.
- Never interpolate untrusted event data such as titles, branch names, or
  comment bodies into `run`. Pass it through `env` and quote it.

  ```yaml
  - env:
      PR_TITLE: ${{ github.event.pull_request.title }}
    run: printf '%s\n' "$PR_TITLE"
  ```

- Do not check out and execute pull request code from `pull_request_target` or a
  privileged `workflow_run`.
- Request `id-token: write` only in jobs that exchange an OIDC token.
- Do not print secrets or derived values; masking covers only known exact values.

### Runners and reusable workflows

- Preserve the runner label used by the maintained workflow family. Moving jobs
  between self-hosted and hosted runners changes network access, CPU count,
  caches, and installed tools.
- Route deployment through the existing reusable workflow rather than copying
  its steps.
- Pass named secrets where practical. Use `secrets: inherit` when that is the
  repository's established contract and the called workflow is trusted.
- When changing a reusable workflow's inputs or outputs, update every caller.

## Trigger patterns

```yaml
on:
  workflow_run:
    workflows: ["Release"]
    types: [completed]
  workflow_dispatch:
    inputs:
      diagnostics:
        description: "Capture additional browser diagnostics"
        required: false
        default: false
        type: boolean
```

- `workflow_run` with `completed` also fires after failure. Gate on
  `github.event.workflow_run.conclusion == 'success'` when success matters.
- A `workflow_run` job uses the workflow file from the default branch. Check out
  the intended revision explicitly and record which one was tested.
- Use boolean dispatch inputs for toggles, not string choice lists.
- `schedule` uses UTC, can be delayed, and runs only from the default branch.
- Path filters can leave a required check unreported. Confirm how branch
  protection treats skipped workflows before adding one.
- Set `concurrency` deliberately: cancel superseded validation, but do not
  cancel an in-progress deployment by default.

## E2E workflow families

| Family | Typical traits |
| --- | --- |
| Smoke | Public checks first, then authenticated; short and parallel |
| Regression | Broader flows; serial where tests mutate shared accounts |
| Visual regression | Required and optional matrix legs, `fail-fast: false`, pinned render environment |
| Scheduled health | Small subset against a deployed environment with alerting |

Preserve coverage when moving commands between package scripts and workflow
steps. An optional leg with `continue-on-error: true` can be red without failing
the workflow, so report its result separately.

### Worker counts

- Check both the workflow environment and the specs before changing a count. A
  higher count helps only when Playwright can schedule enough independent tests.
- Log the requested count, effective count, and available CPU. Use those values
  instead of guessing runner size.
- Use `test.describe.configure({ mode: "parallel" })` only for independent tests.
- Keep shared-account tests that mutate state at one worker until each worker
  has an isolated user.
- Keep dashboard concurrency metadata aligned with the actual step.

### Skeleton

```yaml
name: E2E Smoke Tests (Staging)

on:
  workflow_run:
    workflows: ["Release"]
    types: [completed]
  workflow_dispatch:

permissions:
  contents: read

defaults:
  run:
    working-directory: <e2e-directory>

jobs:
  smoke-tests:
    if: github.event_name == 'workflow_dispatch' || github.event.workflow_run.conclusion == 'success'
    runs-on: <configured-runner>
    timeout-minutes: 60
    steps:
      - uses: actions/checkout@<pinned-ref>
        with:
          ref: ${{ github.event.workflow_run.head_sha || github.sha }}
          persist-credentials: false
      - uses: actions/setup-node@<pinned-ref>
        with:
          node-version-file: <version-file>
          cache: npm
          cache-dependency-path: <e2e-directory>/package-lock.json
      - run: npm ci
      - run: npx playwright install --with-deps chromium
      - run: npm run <smoke-script>
      - if: ${{ !cancelled() }}
        uses: actions/upload-artifact@<pinned-ref>
        with:
          name: smoke-results
          path: <result-directory>
          retention-days: 7
```

Confirm that the upstream workflow runs only trusted revisions before checking
out its `head_sha` in a job that has secrets.

## Artifacts

Useful E2E artifacts include raw JSON results, HTML reports, traces,
screenshots, sanitized auth events, metrics, and optional diagnostics.

- Copy each raw result to a unique path immediately after its step. A later
  Playwright command can clear or overwrite the shared output directory.
- Calculate failures from the final attempt. Report a retry-healed test as
  flaky, not failed or cleanly passed.
- Never upload storage state, cookies, or tokens. Traces can contain request
  headers and entered text, so limit access and retention.
- Inspect artifacts before guessing at a root cause.

## Release and deployment

```yaml
jobs:
  deploy:
    uses: ./.github/workflows/<reusable-deploy>.yml
    with:
      environment: staging
      service: app-api
      context: ./<service-directory>
      image-tag: ${{ github.sha }}
    secrets: inherit
```

- Use immutable image references and record the deployed revision.
- Preserve environment protection and approval gates.
- Do not assume a frontend image can be promoted unchanged; public values may be
  baked in at build time.
- Verify the deployed revision and health. A successful job is not by itself
  proof of live behavior.

## Verification checklist

- [ ] The file and job names match repository conventions and required checks.
- [ ] The pattern came from an active workflow.
- [ ] Permissions are minimal and untrusted input is not interpolated in shell.
- [ ] Runner, tool versions, install command, and working directory match sources.
- [ ] Every reusable-workflow caller matches its inputs and secrets.
- [ ] Triggers, path filters, concurrency, and failed upstream runs are handled.
- [ ] Artifacts survive later steps and contain no authentication state.
- [ ] `actionlint`, when available, and the repository's workflow checks pass.
