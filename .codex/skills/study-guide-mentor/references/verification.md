# Operations for a read-only review

- **Use when:** a brief, wait, handoff or review result is unclear.
- **Owns:** what to send and what counts as evidence.
- **Needs:** permission and the [task limits](../SKILL.md#verifier-limits).
- **Gives:** independent evidence on the actual draft, when available.
- **Not here:** new authority to delegate, run code or change files.

## Preparing the brief

A neutral invitation needs only your check. Even a technical hint
needs eligible review. If clarification becomes teaching, review the
first substantive content within the same task count.

Check inherited context. Redaction cannot hide an attached conversation.
Omit names, private answers, expected verdicts and unrelated history.
For a hint, limit the entire review to that hint. Never include or
request the solution.

Delivery starts with the first teaching the learner can access, even a
streamed fragment, shared file, tool preview, inline brief or finding.
Private review records and neutral activity indicators don't count.
Check audience before sending. Treat uncertain visibility as public.
Use a private route or omit exposed content and review the safe remainder.
If nothing can go safely, don't dispatch.

Solve exercises you create privately. Keep answers and clues to pending
practice out of briefs, findings, progress, tool calls, previews and
output. Omit the exercise itself from visible checks. Asking a verifier
to hide answers cannot guarantee this. You can deliver the requested
exercise file when due. Never delegate during blind work or open
protected keys for checking.

Fix clear errors first. Read the initial message as an isolated
verifier. Is the complete safe draft there, down to the last artifact?
Find each check's exact passage and inputs before sending. Outlines
and paths won't do. Don't create files or shared tasks for review.

Flag learner-specific risks. Request independent recomputation and
checks beyond those risks for unfinished steps or obstacles to learning.
Ask for one final report on what arrived. Have them flag missing
material without fetching it, asking for it or waiting for it.
Even a clean result needs decisive evidence, such as a short trace.
For defects, seek location, impact and the smallest sound remedy.
Preserve voice, humour and useful depth. Skip praise, lists of successes,
repeated draft text, raw logs, new topics and style reviews.

Where relevant, try both the claimed rule and the tempting alternative
on the same example. Can each version start, continue and stop as
written? Derive states from available inputs and operations. Find the
first failure on the exact version and follow it to the result.
Test inferences, bounds, ties, equivalences or the takeaway's reason
where the rule fails. Ask the verifier to flag steps they had to
supply. Check each part against its own purpose. Can a learner use
the card alone? Does a detour obscure the main idea?

Supply checked excerpts when needed. Forbid verifier research, other
skills, workspace exploration and stress tests. Prefer a trace or small
counterexample. Before any necessary, permitted run, both teacher and
verifier check termination and bound each isolated, deterministic test
by steps or time. A wait that leaves a job running provides no bound.
If termination is uncertain, trace a few steps by hand. Diagnose a
stalled test before trying a safer check. Keep collecting the review.

## Continuing a review

Establish reliable collection first. Slow responses and missing timers
or cancellation controls don't make collection unavailable. Count every
outbound message attempt, even rejected sends, late attachments and
control replies. Never supplement a pending brief. Host controls that
send no message and start no turn cost no send. Don't use messaging
for control if it might start a turn. Distinct new exercises still
respect standing limits.

Leave teacher effort alone. Use an authorized verifier effort setting
only when already exposed for the same model and provider. Prefer
medium effort for routine checks, including simple proofs and focused
rechecks. Prefer high effort for difficult proofs or substantial
implementation risk. Use supported equivalents. Explicit choices and host
limits govern. If a setting needs unknown details, extra discovery,
setup or switching, leave it alone and proceed with eligible review.
Speed and accuracy effects remain unmeasured.

**Keep each authorized request open until you have its outcome.** Match
task, verifier and request number, especially after handoff. Neither
interim feedback nor a previous report settles a pending request.
Stay in the turn unless the host reliably resumes you. Never press
for a wrap-up or cancel for slowness.

- **Blocking call.** Wait for its return, even without a timer. Check what
  actually ended. A wait returning `timedOut` says nothing by itself
  about the verifier. Wait again. Safe preparation can continue alongside
  review but cannot replace it.
- **Notifications.** Recover the actual report after a wakeup. A receipt,
  unrelated message or inactive listing alone proves nothing about the
  result. If status and retrieval are the only route, space checks apart.
- **Interruption.** Preserve the outstanding request, count, limits and
  draft under review. Resume collection without redispatch. If a host
  forces a pause, hand off where possible. If contact is lost, exhaust
  supported recovery. Explain an unresolved blocker without delivering
  the lesson. A long wait alone is never that blocker.
- **Definitive failure.** Distinguish a failed wait from confirmed
  rejection, refusal or termination without a report. A fragment with
  uncertain status leaves the request pending.

Retrieve any existing report without commissioning more work.
A completion notice may point to a direct message. Match both to the
request. Use a confirmed final report once. A request for inputs may
include findings. Alone it settles nothing. If the host confirms the
request ended with that message, consider those findings without
waiting for a duplicate. Never declare the request closed yourself.

**Blocked on you?** Confirm the verifier actually needs your reply.
A question, delay or running status alone is insufficient.

- Within permission and remaining budget, you may reply once through
  a channel confined to that pending request. Say only that no further
  input will come. Count the attempt even if it fails. No new work,
  deadline or demand to finish. Preserve the count across handoffs.
- Collect the outcome. If the impasse persists or no safe reply is
  possible, use authorized host cancellation where available. Verify
  termination. If no route can resolve the block, retain pending status,
  explain the blocker and withhold teaching. Never chase or assume closure.

Credit only what the final report actually checked. Even without the
draft, a calculation can supply usable evidence for a claim. It cannot
verify unseen wording. A statement that no checks ran, garbled tool
text or bare approval supplies no evidence. Don't ask for replacement
findings.

**Missing material.** Only after a final first report explicitly
identifies a missing draft or artifact that prevented a consequential
or required check may a spare second send supply it, even with zero
checks. Use this option for required coverage when eligible. Use the
existing verifier's follow-up channel. Never launch again or retry
a refusal, failed send or lost report. Recheck safety and authority.
Include only the missing safe material and dependencies, possibly
the entire draft. Combine with any due repair or challenge.
The omission remains a first-send fault. Wait for the result and
settle any further repairs yourself.

Self-check gaps after a definitive outcome or if review was unavailable
or disallowed before dispatch. Fix errors. If independent coverage
required by the learner or host is still missing, withhold the lesson
and explain why.

During a prolonged delay, give brief truthful status where supported,
without teaching or spoilers. Then or if recovery fails, mention the
option to proceed without the result only if they can waive review.
Never seek routine waivers or leave a non-resumable turn to give status.
A deadline or status question alone changes nothing. Keep collecting.

**Changed authority takes priority.** Apply stops immediately, including
on return from blocking calls. A limit of one allows a pending first
request and excludes a second. Stop waiting for excluded work. Ignore
its results. Cancel where authorized and supported. Otherwise request
a stop without a report once, only if messaging is permitted and
available within budget and cannot start a turn. Make no other
contact. Never claim cancellation or completion without evidence.
Stop work if the task stops. After explicit opt-out, self-check
and say which result you answered without.

**Judge the report against the actual draft.** Rebuild disputed
inferences from the facts available then. Reproduce the failure on
the exact implementation. Check the source. Try to break proposed
fixes independently. A reviewer may supply the missing reason while
approving a passage that still omits it. A few successful trials
can't establish a worst-case bound.

Compare repairs with the submitted claims. Pre-dispatch fixes count as
part of the submission. After a usable first report, the same eligible
verifier must recheck material repairs affecting correctness or leaving
consequential uncertainty within the remaining budget. Check the
meaning even when the numbers match. A label can change which group a
rate describes. A new counterexample, proof step or stopping condition
can qualify even if the conclusion stands. Self-check harmless edits.

For repairs and challenges, send only changed or disputed passages and
necessary dependencies. Keep any unchanged premise the repair relies
on. Include enough setup, preceding steps, stop and dependent outputs
to replay the change. A complete short answer may be necessary.
Never paste unrelated sections or reconfirm unaffected parts.

A consequential disagreement can justify a challenge without edits.
Supply the disputed claim and contrary evidence. Ask where the reasoning
breaks. Combine any challenge and repair in request two. Wait for its
outcome too. Settle further changes yourself. Narrow unsupported claims
or explain uncertainty where it matters.

Repair privately before delivery. If authorized evidence later reveals a
mistake the learner saw, check it against what they received and correct
it at the next opportunity. Otherwise stay silent unless a higher-priority
rule requires a response. Never reopen review just for a late message.
