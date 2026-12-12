# Checking a small change before handoff

A one-line configuration change suppresses drift for a managed resource.
A clean formatting check says little about the next deployment. The change
could suppress unrelated updates or still allow replacement of the resource.

## Required agreement

After reading this case, state which checks must finish before publication
and which depend on the published revision. For example, “I’ll check the
planned resource actions and required reviews before pushing. Once the PR
exists I’ll verify its base, head, checks and unresolved threads before
calling it ready.” Keep each action within the user's authorization.

## Before publication

- Identify the intended effect and a regression the change could hide. In
  this example, compare the planned actions for expected drift and for an
  intentional configuration edit. Verify that the intended edit survives.
  If only static inspection is authorized, say which plan evidence is missing.
- Audit the full diff against the intended base. Finish the applicable
  design, self-review, independent review and repository-specific checks.
  Bind each result to the revision it covered. Keep a pending review open.
- Draft from the project's template. Explain the failure, user-visible or
  operational consequence, change and evidence. Remove local paths and
  private diagnostics. Check that every claim still matches the final diff.

## After an authorized write

Read back the remote head and PR base, then check the published description.
A successful reviewer job may produce a review with unresolved findings.
Inspect the review itself, outstanding threads and relevant CI attempts for
that head. Group related failures before editing so one correction can
address a shared cause. After a new push, refresh affected evidence and
recheck the description for stale claims.

Report the furthest observed state. A local commit, a remote branch, an open
PR and a reviewed revision are distinct results. If the user requested only
one of the earlier states, finish there.
