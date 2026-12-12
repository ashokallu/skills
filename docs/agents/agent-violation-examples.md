# Self-audit by failure pattern

Scan the index, then read each matching example
through its end. Read this whole document through EOF only for a workflow
audit, correction or a task whose scope cannot be narrowed.

## Index

- [Plan scope, preservation and deletion](#treating-file-scope-as-plan-conformance)
- [Authoring and independent review](#using-review-as-the-first-test)
- [Toolchain and CI parity](#testing-a-different-revision)
- [Long jobs and recovery](#monitoring-the-wrong-operation)
- [Publication, comments and CI](#claiming-readiness-from-an-intermediate-result)
- [Data repair and operator handoff](#producing-an-unusable-result)

## Treating File Scope As Plan Conformance

An approved edit touches exactly the named files but removes a fallback
the plan required preserving. Map each obligation to a diff or a check,
then map every behavior change back to an obligation. Inspect deletions,
defaults and error paths explicitly. Resolve any unapproved behavior change
before proceeding. A path allowlist alone cannot detect it.

## Using Review As The First Test

An author selects the right guides but leaves the edge cases to a reviewer.
Use the [lane discipline example](lane-discipline-case-study.md) to derive
one failing input and its expected outcome. Run the applicable checks first.
For a fresh independent review, supply the target, scope and evidence
without prescribing findings. Keep required reviews active until their
results arrive or a confirmed blocker prevents completion.

## Testing A Different Revision

A local build passes using a toolchain from another branch. Compare the
tested revision, dependency lock, tool versions, working directory and
command with the failing job. Identify the first divergence and reproduce
that step with the project's supported setup. If setup fails before the
test starts, report the setup failure separately from the product verdict.

## Monitoring The Wrong Operation

A wrapper exits successfully after it queues a job. Record the returned job
ID, environment and attempt. Check the actual job's terminal state and its
output. A silent log stream or failed watcher leaves the job state unknown.
Recover by ID before retrying so the same mutation cannot run twice.

## Claiming Readiness From An Intermediate Result

A review request succeeds while CI is still running. Follow the
[publication example](publication-gate-case-study.md). Match checks and
feedback to the current head, account for unresolved threads and verify
the final public text. If a reviewer requests a fix, check the underlying
behavior again before replying. Keep transient diagnostics out of the reply.

## Producing An Unusable Result

A dry run reports success but its staged rows expire before repair.
Work backwards from the next command's required inputs, retention window,
space for intermediate rows, mutation limits and recovery checkpoint.
Verify each against the same run. If an input is missing, identify the
smallest preflight that can establish it before proposing another full run.
