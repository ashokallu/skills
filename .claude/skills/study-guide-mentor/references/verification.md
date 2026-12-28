# Operations for a read-only review

- **Use when:** a brief, wait, handoff or review result is unclear.
- **Owns:** what to send and what counts as evidence.
- **Needs:** permission and the [task limits](../SKILL.md#verifier-limits).
- **Gives:** independent evidence on the actual draft, when available.
- **Not here:** new authority to delegate, run code or change files.

## Preparing the brief

A neutral invitation needs only your own check. Even a one-line hint
about how an operation behaves needs review when eligible. If clarification
becomes teaching, review the first substantive content within the same
task count. Brevity alone doesn't lower the limit.

Check what the verifier inherits. Redacting the brief cannot hide an
attached conversation. In each brief, rule out even read-only access
beyond the supplied material. For a hint, omit any solution. Use only
checks you already have. Leave out names and unrelated history.

Omit private answers and expected verdicts. Ask the verifier to derive
results from the exact question and give evidence. Can each version
produce its stated result unaided? Which input and operation justify
each change? Where does the claimed failure first appear, if at all?
What could the learner get right for the wrong reason? Test comparisons
and summary reasoning against counterexamples. Optional code stays optional.

Compare lesson and card. Can the learner recover the idea at a glance
from the card alone? Honour each length request. Fix faulty passages,
cut detours or supply missing reasons. Keep useful depth.

## Continuing a review

Prefer a call you can bound. When available, use the host's clock or
shared timer from first dispatch. Repairs and interruptions count.
If four minutes pass, at most one of the five remains. Carry the deadline
through handoffs. If timing is lost, stop review. Never guess elapsed
time or start a fresh budget.

- **Pending result.** Use a bounded wait or notification with a timer.
  A short wait interval expiring leaves the request pending. Wait again
  within the budget. Never enter an indefinite wait, poll or resend.
- **Only per-call timeouts from the start.** Reserve part of the budget
  for a possible recheck. Charge each wait's full timeout up front, even
  on early return. This caps requested waits alone. Wall time is unknown.
  Stop review if continuity is lost.
- **Synchronous call.** Set a timeout if possible. Even without that
  control, make the eligible initial call. The host decides when it returns.
  Apply stops and limits on return. Check still-authorized evidence even
  if late. If the call had no timeout and elapsed time is unknown,
  skip the recheck.

A lower limit of one keeps a pending first request and excludes a
pending second. Stop review on exclusion, lost permission, host failure,
review timeout, exhausted budget or no way to bound a separate wait.
Cancel pending work if possible. Finish with your own checks unless the
task stopped. Never count silence as evidence. If authorized evidence
arrives after the reply, verify it yourself. Briefly correct a real
error at the next appropriate opportunity without reopening review.

Even a few words can repair an impossible step. If still eligible,
send the same verifier the corrected step, any affected examples or
card text and only the context needed to check them. Leave unrelated
sections out. Check further revisions yourself. A new exercise to
assess is a distinct task. Apply any standing limits to it too.
