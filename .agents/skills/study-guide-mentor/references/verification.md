# Operations for a read-only review

- **Use when:** a brief, wait, handoff or review result is unclear.
- **Owns:** what to send and what counts as evidence.
- **Needs:** permission and the [task limits](../SKILL.md#verifier-limits).
- **Gives:** independent evidence on the actual draft, when available.
- **Not here:** new authority to delegate, run code or change files.

## Preparing the brief

A neutral invitation needs only your check. Even a one-line technical
hint needs eligible review. If clarification becomes teaching, review
the first substantive content within the same task count.

Check inherited context. Redaction cannot hide an attached conversation.
Omit names, private answers, expected verdicts and unrelated history.
Forbid access beyond supplied material. For a hint, limit the entire
review to that hint. Never include or request the solution.

Solve your own exercises privately. If the learner could see the brief
or findings, withhold pending practice and clues. Review the remaining
safe teaching. If nothing can safely go, check it yourself. Never
delegate during blind work or open protected keys for checking.

Identify the learner's goal and where a mistake would defeat it. For
someone trying to reproduce a procedure, that might be the setup and
stopping rule. Ask the verifier to check those points and independently
try the whole task within scope. What else is missing, unfinished or
wrong? Ask for the exact gap, its consequence and a repair supported by
evidence. Give serious issues priority.

Can each version supply the next action and produce its promised output?
Try a reasonable boundary input. Distinguish no match or failure from a
valid empty result. Where does a claimed failure first occur, if at all?
What justifies a bound at that moment, even for ties? Try breaking an
equivalence or takeaway. Can a requested card stand alone? Respect each
length request. Preserve useful depth. Optional code stays optional.

## Continuing a review

Prefer a bounded call. Check permission, requests used and time left
before acting. A rejected send still counts. If the recheck fails to
dispatch, even a message to the original verifier requesting the same
work would be a third request. Finish independently.

- **Clock or shared timer.** Keep the deadline from first dispatch across
  repairs, interruptions and handoffs. After four minutes of five, only
  one remains. Lost timing ends review. Never guess elapsed time.
- **Only wait timeouts from the start.** Size the first wait to leave
  room for a recheck. Charge each wait's full timeout up front, even on
  early return. Four minutes requested leave at most one of five across
  both requests. This bounds requested waits alone. Lost timing ends review.
- **Pending result.** Use a bounded wait or notification with a timer.
  A wait reporting `timedOut` alone ends that wait. Continue only while
  authorized, pending and within budget. Stop at zero even with the same
  signal. An explicit end to the review itself stops you sooner.
- **Synchronous call.** Set a timeout if possible. Make the eligible
  initial call even when only the host controls its duration. Apply
  stops and limits on return. If the call had no timeout and elapsed
  time is unknown, skip the recheck.

Reproduce findings and test each proposed change before using it.
A sound diagnosis can come with a broken fix. Keep only what holds.
Even a few words can repair an impossible step. Limit the same verifier's
eligible recheck to that change, dependencies and essential context.
Check further revisions yourself. A new exercise to assess is a distinct
task, still subject to standing limits.

A lower limit of one keeps a pending first request and excludes a
second. Ignore excluded results and those no longer authorized.
On expiry or stop, cancel pending work if possible. A stop notice asks
for no report. Never nudge for findings or wait again. Finish with your
own checks unless the task stopped.

Check authorized late evidence without reopening review. Repair an
unsent draft in place and still deliver the whole reply. After delivery,
acknowledge a confirmed error at the next appropriate opportunity and
give a correction usable on its own. Otherwise stay silent, even on a
host wakeup. If a higher-priority rule requires a response, give only
what it requires.
