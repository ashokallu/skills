# Challenge a technical guide

A customer pays. The request times out. A lookup finds no payment. The
lesson says to reuse the original request key, but its answer table tells
the reader to generate a new one. If the first payment is still running,
both requests can charge the card. A reader who memorizes the table has
learned the opposite of the rule.

Use this guide for a technical audit or a repair. Keep the scope and
[execution limits](verification.md) of the assignment. For a focused fix,
use just the relevant checks.

## Discover, compare and verify

1. **Discover independently.** For a fresh audit, pin the revision and any
   working changes. Before consulting old findings, follow the learner's
   route. State the promise in your own words. Try to break it with the
   smallest change in inputs, timing or ownership. Save the findings.
   When several reviewers divide the pages, include the assumptions each
   page makes about the next one.
2. **Compare.** Now open earlier reports and apply the relevant checks below.
   For a supplied repair list, start here. Look for the same mistake under
   different names. Keep the evidence for each occurrence. If measuring
   what the checklist added, separate new findings from confirmations.
   Count distinct defects separately from raw reports and affected pages.
3. **Verify and consolidate.** Inspect the exact lines and surrounding
   conditions before accepting a claim. Trace each example across its
   diagram, schema, code, worked answer, drill, summary and course map.
   Resolve conflicting accounts against the source. Separate the impact
   of being wrong from the strength of the evidence.

For example, `SET status = $3` takes a parameter. To claim that a job always
fails, show which callers supply the failure value and which guard admits
the update. If the caller is missing, say what remains unknown.

## Regression checks

Choose by the mechanism the page teaches. Each check asks for a failure
the example could actually produce.

1. **Runtime fidelity.** Run the printed version with its stated engine,
   version and settings where permitted. SQLite can check arithmetic.
   It cannot establish PostgreSQL row locking. A fake clock can test a
   refill formula. Check the real Redis script for timestamp precision,
   expiry and a clock that moves backwards. Identify any harness changes.
2. **Concurrent transactions.** Name the isolation level. Interleave two
   sessions and inspect what each sees after waiting. If a parent row
   protects a count of child rows, can the second transaction still see
   an old snapshot? Show which operation serializes the decision, when
   the snapshot is taken and what the losing transaction does.
3. **Executable contracts.** Match required columns, defaults, returned
   fields and result codes to their consumers. Exercise an unknown result,
   cancellation and expiry between doing work and saving it. For numeric
   decisions try zero, missing and non-finite values where representable.
   Test the business invariant under contention. A race detector can
   miss two individually synchronized steps that must be atomic together.
4. **Retries and uncertain outcomes.** Lose the reply after success. Try
   a delayed lookup, an expired key, a changed payload and a definitive
   refusal. Identify where intent and outcome survive rollback or a crash.
   An empty lookup alone cannot authorize a fresh charge. Check the same
   recipient and operation before treating a conflict as prior success.
5. **Rolling changes.** Walk old and new readers and writers through each
   deployment, backfill and rollback. Before dropping a column, show when
   the last writer stops using it, how old processes drain and which
   constraints still apply. Check the short interview answer too.
6. **Operational signals.** Ask which records count as overdue. Distinguish
   ready work from delayed retries, parked work and manual review. Track
   customer delay separately where it matters. Stop the producer while
   the evaluator runs. A constant heartbeat can stay green on stale data.
7. **Identity and ownership.** Try two channels for the same recipient,
   two meters for one account or two versions of one rule. Check which
   rows should coexist. Pause a worker until a successor takes over.
   Show what rejects a late write and what protects any external effect.
8. **Snapshots and replay.** Insert, update and delete during a rebuild.
   Locate the boundary between the snapshot and each log partition.
   Show why no write falls in a gap, repeated events are harmless and a
   delayed copy cannot resurrect a deletion. Check the return path too.
9. **Language and numbers.** Explain a mechanism in plain words, then name
   the standard term beside it. Distinguish a missing label from missing
   instruction. Recompute totals with units, time windows, rounding and
   limiting assumptions. Compare the spoken answer with the calculation.
10. **Blind practice.** Attempt the task from the actual entry point.
    Check titles, visible summaries, adjacent cells and earlier drills for
    leaks. A short narrative prediction can lead into the next paragraph.
    A scored attempt needs the inputs without the answer. Check the
    [timed route](verification.md#timed-practice) again after revisions.

## Close a finding

Add the following evidence to the [audit record](../SKILL.md#revise-or-audit-an-existing-page).
Keep teaching judgments such as pacing separate from correctness defects.

- **Reproduced failure.** Record the smallest input, environment, order
  of events, expected result and observed result.
- **Verified contradiction.** Cite both passages or the governing source.
  Quote the decisive expression exactly. State the conflicting outcomes.
- **Reasoned concern.** Give a concrete counterexample, its assumptions
  and the test that could disprove it. Label any untested behavior.

After a repair, rerun the original failure and an ordinary success on the
final text. Add one nearby case that could break the fix. For the payment
example, test a delayed first success and a confirmed decline separately.
Check that only the latter permits a new attempt under the stated contract.
Reopen the related drill and answer key. Update the verification notes when
the tested code changes. Keep skipped checks visible in the handoff.
