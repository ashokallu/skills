---
name: browser-e2e
description: Use for E2E, Playwright, browser, local UI or auth, visual-regression, screenshot, trace, selector, locator, snapshot, red or retry-healed GitHub Actions Playwright runs, E2E artifact classification, Playwright test authoring, playwright-cli app-local exploration, and Claude Code Playwright MCP or Chrome DevTools MCP browser workflows. Prefer local-browser-workflow instead for non-test live UI/auth diagnosis that is not Playwright test authoring.
---

<!-- markdownlint-disable MD013 -->
<!-- Last verified: 2026-06-28 (added branch-tip scratch worktrees, monorepo leverage, and local route dependency guidance) -->

# Browser E2E

Use this skill as the single first-class Claude Code entry point for
project browser automation, E2E failures, Playwright test work, local
UI/auth verification, and visual-regression evidence. Choose the lane below,
then load the appropriate reference file.

Load the lane-specific detailed workflows from `references/`.

## Route First

| Request shape                                                                                                                                                                                             | Reference to load                                                                                                  | Why                                                                                                                          |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| GitHub Actions E2E run is red/flaky, retry-healed, or needs classification before a fix                                                                                                                   | `references/flakiness-triage.md`                                                                                   | Read-only evidence gathering and failure-family classification should happen before changing specs or product code.          |
| Write/update Playwright specs, inspect selectors, generate test code, use `playwright-cli`, or work in `e2e/`                                                                                          | `references/playwright-cli-overlay.md` plus `.claude/skills/playwright-cli/SKILL.md` when command syntax is needed | Full project routing/auth/TLS and browser automation guidance; the base skill owns generic `playwright-cli` commands. |
| Claude Code Playwright MCP, Chrome DevTools MCP, or equivalent native browser tools are active and the task needs local login, authenticated UI proof, MCP screenshots, snapshots, or browser interaction | `references/playwright-mcp.md`                                                                                     | MCP browser workflows have different auth and secret-handling constraints from `playwright-cli`.                             |
| Unknown root cause spans browser/E2E plus non-browser systems                                                                                                                                             | `work-orchestration` diagnose lane first, then return here for the browser/E2E lane                          | The diagnose lane owns general root-cause loops; this skill owns browser/E2E mechanics.                                      |

If the task mixes lanes, invoke the narrowest set that covers the work. For
example, a CI visual-regression failure that needs local selector inspection
usually needs `references/flakiness-triage.md` first, then
`references/playwright-cli-overlay.md` only after the failing titles and
artifacts are known.

## Shared Rules

- For read-only triage, use the supplied run, artifacts and source. Record the
  first failing step and whether a retry used the same revision, environment
  and fixture. Keep reruns, baseline updates and code changes separate.
- For execution, identify the revision and any uncommitted changes under test.
  Use the project's isolation rules. A clean worktree at the branch tip misses
  uncommitted fixes. Verify the intended diff is present before claiming proof.
- Read the runner config, package scripts and CI job to find the working
  directory, project, setup dependencies and artifact paths. The reference
  layouts are examples. Confirm the effective origin after environment and
  command-line overrides, before signing in or sending credentials. Stop on a
  target mismatch. Never copy an entire environment file as a setup shortcut.
- Reuse saved authentication only when origin, role, tenant, expiry and fixture
  state match. Use the approved bootstrap for fresh state if authorized.
  Keep cookies, storage state and sensitive traces out of shared artifacts.
- For a blank page or unexpected redirect, trace the first failing request
  through the proxy, session endpoint and page service. A running container
  can lack a listening process. Compare a known working route with the failing
  route before adding a skip, extending a timeout or changing selectors.
- If the scenario requires a named record, verify its identity. A fallback to
  the first available record can pass while the intended route is broken.
- Run the smallest matching test. Record the final URL without sensitive
  parameters and the visible assertion that proves the requested behavior.
  For model-driven CI, confirm the configured provider, cost and turn limits,
  and validate the returned evidence against the expected schema.

## Base Tool Reference

Do not edit `.claude/skills/playwright-cli/SKILL.md` as part of project
workflow tuning. It is the base command manual.
`references/playwright-cli-overlay.md` provides the project overlay.

## Closeout

Report the selected lane, reference loaded, evidence inspected, commands run
with working directory, and remaining `Pending Verification`. If the task was
read-only triage, hand off the smallest actionable next owner rather than
silently switching into edits.
