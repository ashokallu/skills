# Dispatch-Only E2E Triage Reference

Use this only after confirming the failing workflow is triggered by
`workflow_dispatch` or `workflow_run`, not `pull_request`.

If the user shares a GitHub Actions job URL for `.github/workflows/e2e-*.yml`,
pull live job metadata/logs with `github-workflow` `references/gh-auth-session.md`, classify the failure with
`browser-e2e` `references/flakiness-triage.md` when that optional skill is bundled, then reproduce the
exact `npm run tests:*` sequence from the workflow file in the target worktree.
If the optional skill is unavailable, mark the flake classification
`Pending Verification` instead of inventing a replacement workflow.

Read the step sequence and working directory from the workflow file. A smoke
workflow often runs public smoke, auth bootstrap, then authenticated smoke:

```bash
: "${E2E_DIR:?set to the directory containing the Playwright config}"
cd "$E2E_DIR"
npm run <public-smoke-script>
npm run <auth-bootstrap-script>
npm run <authenticated-smoke-script>
```

A common shape is `tests:smoke`, `tests:auth-bootstrap`, and
`tests:smoke-auth`; use the exact scripts the workflow file calls.

If the public smoke command fails first, later auth-result artifacts may still
exist as placeholders. Do not treat a tiny JSON artifact with empty `suites` as
proof that the later Playwright step actually ran.

A visual-regression workflow commonly bootstraps auth, then runs the full
comparison:

```bash
npm run <auth-bootstrap-script>
npm run <visual-regression-script>
```

A common shape is `tests:auth-bootstrap` then
`tests:visual-regression-chromium:all`.

Check which browsers the workflow runs. Do not generate baselines or block a PR
on missing snapshots for a browser that CI does not activate, unless the user
asks for that lane.

Check the matrix for legs that override CSV inputs or other data files, and
reproduce the failing leg with the same overrides.

For visual-regression workflows, use host-side `npm run` or
`npx playwright test ... --grep` only for diagnosis. If the fix is a baseline
refresh, set `SNAPSHOT_COMPOSE_FILE` to the snapshot compose file and `E2E_DIR`
to the Playwright root, regenerate committed PNGs from `$E2E_DIR`, and finish
with Docker validation using `UPDATE_SNAPSHOTS=false`:

```bash
: "${SNAPSHOT_COMPOSE_FILE:?set to the snapshot compose file}"
docker compose -f "$SNAPSHOT_COMPOSE_FILE" run --rm ...   # run from $E2E_DIR
```

Before assuming a staging VR branch is missing merged images, diff
the committed screenshot directory between the branch under test and the branch
receiving the merge. If committed PNG trees match, debug execution mode instead
of baseline history.

When reproducing from a worktree, inspect the E2E root's `.env` and `.env.local`.
If `E2E_PROJECT_ROOT` points at the root checkout, host runs can mutate or
reuse `.auth/` and `test-results/` from the wrong tree. Point host-side runs at
the worktree's own E2E root; keep `E2E_PROJECT_ROOT=/app` for Docker reuse of
bind-mounted worktree auth artifacts.

The E2E variable names in this reference are examples. Use them only when the
current config or scripts read them.

Before switching the same worktree between staging and production, clean or
isolate `.auth/`, `test-results/`, and run metadata. For production CI parity,
do not source a staging `.env.local`; use `.env` plus the explicit production
tuple, or unset staging-only values.

If a Docker auth subset interrupts with `TargetClosedError`, rerun only the
interrupted auth titles with `VR_WORKERS=1`, `AUTH_WORKER_COUNT=1`, and
`E2E_REUSE_LAST_RUN=0` before concluding branch contents are bad. A passing
serial rerun means the earlier failure was local concurrency or reuse noise.

If Docker compare reproduces a real snapshot mismatch but
`UPDATE_SNAPSHOTS=true` fails inside `auth.setup.spec.ts`, do not assume the
account is bad. Inspect the exported auth screenshot/trace or validate the
login path in the VS Code integrated browser before changing selectors. On
staging pages there can be more than one visible `Sign In` control.

After a targeted refresh, still rerun the full Docker
visual-regression command. The first failure
summary can miss additional auth drift.
