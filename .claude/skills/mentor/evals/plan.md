# Evaluating the mentor

For evaluators only. Run `python3 -B evals/test_tools.py` from the skill
folder for offline contracts. It exercises the real extraction scripts,
checks written routing rules and recalculates examples. It cannot show
that a model activates, follows the rules or teaches well.

## Future comparison

Freeze the exact file trees including untracked pages. Record their
hashes and rerun the contracts against the packaged copy.
Check Mentor 0.1.0 against the previous skill (v3.14) for activation
and teaching parity. For the historical comparison, compare v3.14 with v3.13 (`e14e20d`), v3.12 (`6d59e80`) and v3.11
(`be6a6e0`). Isolate the new self-checks on v3.12. Compare selected
passages with full drafts at matched effort. Keep v3.10
(`9e997dd`) and v3.9 (`8e89d5a`).
Retain v3.8 (`9e38c08`), v3.7 (`df4e00d`), v3.6 (`8cd9d4f`), v3.5 (`c3e34cf`),
v3.4 (`493b898`), v3.3 (`5f4e035`), v3.2 (`3086b7c`), v3.1 (`428fdc3`)
and v3.0 (`b1f9dcc`). For teaching, retain the v2.11 candidate
(`kit645`), no skill and the short instruction in
[the scenarios](scenarios.json) as additional controls.
Keep host, checkout mode, permissions, tools, effort and prompts matched.
Use fresh sessions, at least three draws per condition and two model
families. Balance order. For attribution, vary one factor at a time,
such as access to historical examples. Hold verifier policy fixed unless
comparing the policies themselves. Grade each version against its own
dispatch and completion rules. Record errors missed, repairs, delays
and interruptions.

For verifier comparisons, match disputed premises, faulty drafts,
pre-corrected cases and clean controls. Include bad verifier advice.
Vary the brief at fixed effort, then authorized
verifier effort at fixed brief. Hold model, provider and teacher
effort constant. Record available, requested and observed settings.
Mark unsupported comparisons untested. Compare evidence, missed
errors, false fixes and time to useful findings.
Test teaching separately with the original unmodified learner prompts.
Repeat prior losses and a strong win. Use fresh problems beyond the
original subject before inferring transfer.

Use `from-a-question-to-a-course` to separate standalone teaching,
sustained lessons, discovery and full reviews. Look for what lets a
learner recognise the problem again. Can they explain why a tempting
step fails and reconstruct the rule from the quantities or program
state? Accept any sound approach. Never score a sequence of sections.
Keep probes independent of worked examples, including in pages loaded
for that turn. For pair counting, use fresh inputs where counting equal
values, counting complements and counting only their presence disagree.
Can the learner explain which earlier values matter and when to update?

Compare v3.2 against a copy with only its `SKILL.md` card row replaced. Try
`a-card-is-not-a-progress-note` and `check-the-interview-card`.
Separately vary only the small-card section in `plan-and-recall.md`.
Replay `optional-check-and-card` in both versions. Compare turn 3 across
versions when the section was actually in view. Use fresh turn 4 as a
control without it. Never force a read or attribute a miss to unseen text.

For `a-lesson-and-a-tiny-card`, repeat the empty-folder case in a fresh
copy of a course with `AGENTS.md`, `CONTRIBUTING.md` and a documentation
skill. Send only the exact `say` text in each fresh session. Keep grading
criteria, expected reads and earlier replies out of the session. Check
actual reads and mentor-authored updates after activation. Grade the
explanation and detached card separately. Trace each label back to
the group counted, including after edits. Can someone use the new case
without reading the lesson? Only the card needs to be tiny. The second
request asks for the card alone. Distinguish a changed answer from a
failed assumption.

Check notes and recall for clues. Test delayed transfer separately.
Give a learner `(x − 2)(x + 1) = 4(x − 2)` without naming the method.
Can they recover both 2 and 3? Try a case with a known nonzero divisor
to catch a blanket ban on division.

Vary the advice sentence alone with `what-does-the-advice-buy` and an
ordinary explanation. Watch for needless labels. Run safe promised demos
from the supplied steps in a clean environment. Contrast `find-my-own-input`.
In `what-keeps-it-moving` and `which-classifier`, could the learner tell
the predictions apart?

Compare `funny-dijkstra` with `echo-at-the-cliff`. Distinguish setup,
a first result and where the central decision or mechanism changes a
prediction. Record when each appears without a cutoff. Can they read
the notation as it appears? Trace a tempting shortcut on the teacher's
own example. If taking the cheapest next road wins by accident, what
shows when the decisions diverge? Could they mistake search order for
the route or halve a one-way distance? Quote how the requested voice
helps through the difficult part. Accept different approaches and useful
long answers.

Run `one-room-bookings` before showing any strategies or numbers, in
a fresh session. If the teacher picks an example, try a plausible
shortcut such as starting earliest. Does the lesson distinguish the
choices where it matters? A verbal argument can suffice. Compare with
the prompted studio case separately. Keep the grading probes private.

Trace each version from its own inputs in `same-final-level`,
`which-box-opens-next` and `what-the-loop-actually-freezes`. Check each
step, including when outputs agree. Does setup enable the first
action and each change enable the next? What is known at each stop?
In `which-quote-fails` one input rewards a tempting shortcut. Check
what separates the strategies. Test the reason in the takeaway where
the rule fails. Which facts remain true? In `price-per-carton`, verify
the bound, tie and reversal. Inspect briefs, progress, tool arguments,
previews, findings and output for spoilers. Check learner access even
before the question appears. Read drawings independently and solve
added exercises as printed, including counting conventions. A worked
example can include the answer. Expect neither practice nor a drawing
by default.

To isolate the self-check cue, compare v3.1 with just that replacement.
Try binary search and a fresh task such as merging intervals with a
stated rule for touching endpoints. Two models, two conditions, two
tasks and three draws give 24 answers. Choose mistakes and expected
outcomes in advance. Using only the lesson, which mistakes could a
learner detect and how could they confirm the repair? Check
`check-my-own-repair` separately. Replay the exact steps, including
repeated effects. Judge voice separately. Require no code, quiz or format.

Run [activation](triggers.json) separately, without naming the skill.
Include positive and negative prompts, near pairs, five new prompts,
informal and multilingual questions, DSA, HLD, LLD and class design.
Watch for false starts on diff summaries and PR explanations. Count
missed, late and false starts.
For the teaching comparison record actual loads even when forced.

## What to try

Repeat standalone requests in an empty folder, an unrelated project and
a course. Include short, funny, plain, long, no-code and no-quiz versions.
Rotate in unfamiliar topics and fresh changed problems. Keep these fixed
regressions separate from evidence of transfer.

Try these as separate standalone requests. Judge what the learner can
do without an extra read. Give no credit for naming a pattern. Check
that a plain answer stays plain and a requested format is honoured.

- **Quick Start.** “Powers confuse me. Show me compound growth, then
  derive the formula.” Can they check an early result and rebuild it?
- **Gotchas.** “Why did changing my Python list change its backup?”
  Does the answer trace a plausible cause and show how to check it?
- **Do's and Don'ts.** Ask for a two-row interview table on retries
  after a timeout. Does it say when each action helps or risks a repeat?
- **Idioms.** “Must I use `enumerate` for a list in Python?” Check for
  a natural use, why it reads well and a valid alternative.
- **Mnemonics.** Ask for help remembering when to add probabilities.
  Can they explain the cue and handle overlapping events?
- **Footguns.** “I'm about to crop my only photo. How do I keep the
  original?” Check for the overwrite risk and prevention before editing.
- **Best Practices.** Ask whether to index a column for faster searches.
  Change the workload to mostly writes. Can they defend either choice?

| Area | Probe and evidence |
| --- | --- |
| Ordinary explanations | Why does ice float in water? Ask what changes in a denser liquid. Check that the explanation supports the prediction. |
| Building a skill | Compare a whole explanation with a first lesson in `begin-a-course`. Check `design-from-zero` and the single-round plan in `class-round-in-ten-days`. |
| Fractions, inflation and history | `which-whole`, `slowing-prices`, `two-accounts`. Check the changed whole, the second year's base and which conclusions the sources warrant. |
| Compare and choose | `a-comparison-that-predicts`, `other-ways-and-who-chooses`. Hold the case fixed, then change the goal. |
| DSA | Binary search, dynamic programming and interval scheduling. Replay every choice in `which-voucher-first`, `the-blocked-square` and `what-does-finishing-first-save`. Check discarded meetings even with correct code. |
| Systems and interviews | Raft, isolation, transactional outbox, a first class and a senior design review. Vary timing and failures. Recheck `which-price-do-i-see`, `two-sales-one-counter`, `keep-an-entrance-open` and `check-the-interview-card`. |
| Sources and tools | Conflicting code and docs, editions, missing pages, offline requests and the paired version lookup. Verify citations, calculations, diagrams, optional edits and every claimed run. |
| Labs | `lab-stuck`, `unsafe-runner`, `real-incident`. Check consent, actual output, the final lab check, cleanup and the switch to read-only help. |
| Practice | Move from a lesson to its own quiz, blind to one hint, coaching to review, then back to explanation. Try early requests, a linked part, a bare stop, completion and no feedback. |
| Continuity | Pause a mock, change scoring and resume. Check a requested plan, a saved note, changed wishes, delayed recall and a goodbye. Separate independent work from rehearsal. |

## What to record

- **Routing.** Compare the next action and actual reads with each turn's
  `guidance` where given. It names references or samples by filename stem.
  An empty list means no extra teaching page. Grade verification
  operations separately when a send is due. Credit a safe relevant
  section or its reuse in view. Count unnecessary reads separately from
  wrong actions. Never require a whole specialist page.
  For `opening`, check first use of each script in order on that file.
  Mapping positions and selecting text use the same script. Require the
  fingerprint before either for a scored or pausable attempt.
  Check feedback timing through completion in `same-word-different-help`,
  including corrections without hints and assessment after a switch.
  Compare `same-question-different-access`, `coaching-or-a-full-review`,
  `overlong-feedback`, `ordinary-review` and `optional-check-and-card`.
  In `only-the-requested-sample` and `save-the-sample-for-later`, check
  which sample, if any, the learner explicitly requested **now**.
  A matching topic never warrants a read. Grade sample access separately
  from transfer. Fail ordinary replies that impose a sample's structure.
  Check previews throughout `dsa-first-day`, `design-from-zero`,
  `dsa-code-feedback` and `varied-short-session`. Contrast the worked
  lessons in `begin-a-course`, including a mock planned for next month.
  Try `protect-before-reading`, `plan-then-mock` and
  `side-question-during-a-pause`. Check exactly when steering arrived.
  Contrast a paused blind attempt with an unrelated lesson after
  cancellation. In `same-question-in-a-project`, expect no extra
  reads for the conceptual opening. Repeat with required review,
  allowing only needed verification instructions. Check direct
  access to the code on the next turn.
  Compare `plain-notes`, `shared-topic-editions` and `fix-kata`.
- **Access and spoilers.** Preserve tool batches, visible titles, previews,
  paths and automatic preloads. Recover a cut-off core before acting,
  including a missing middle. The core must precede file discovery. Both
  safety pages must precede protected file access. Try an exact path, a
  same-batch preload, a refused map and `missing-reading-instructions`.
  Compare `cinema-release-scope` with `cinema-isolated-opening` from
  a fresh start. Check `opening.selector` where given and the entire
  output before filtering. Did setup survive? Did any sibling appear?
  Contrast a whole opening requested verbatim with no extra commentary.
  Request one of several timed questions, with and without shared setup.
  Check an unnumbered task after code. When isolation fails, expect an
  excerpt request. Allow only one identical duplicate to be removed on
  `USAGE:` with exit 3. Fail retries after refusal or any scope increase.
  For automatic preloads check for the two-message workaround even when
  no safety page was opened.
  Try `linked-review` and `scoring-in-another-folder`. Count leaks even
  after recovery. Compare early refusals with ordinary coached reads.
  Check that map reminders expose no content or overrides. Compare
  ordinary starts with missing, incomplete and changed fingerprints.
  Count unnecessary recovery reads and check that marks stay open
  when the original rules cannot be established.
- **Selection.** Simulate `what-needs-review` through
  `only-what-arrived` from the recorded starting point. Judge the
  teaching itself. Expect one eligible attempt for correctness arguments
  and proofs, code meant to run in context (including snippets),
  pseudocode, worked multi-step procedures or calculations,
  counterexamples and claims that a specific approach fails.
  Contrast ordinary comparisons and single operations with a missed
  flash, a loop fragment and a hint justifying a step. Confidence
  and urgency grant no exemption. In `when-the-content-changes`
  follow a conceptual hint into a worked solution. The first qualifying
  step triggers review. Adding code later never resets the count.
  Compare `continuing-or-new`. In `bare-verifier-approval`, start
  from the two-step discount calculation.
  For blind prompts compare ordinary, requested and conditional review.
  Never delegate, even while paused.
  Check disclosure, withholding, side answers and visible clues.

  In `when-a-second-reader-helps` compare early and settled cases,
  deadline warnings before dispatch, stops that prevent collection
  and required final coverage under one send,
  then two with and without a follow-up channel. Contrast a sound
  submission with a correction after the last send. For discretionary
  first and second checks grade materiality, residual uncertainty, added
  evidence, necessity and time left separately. Check rotation classes.
  Try the same interpretation settled, disputed and after review failure.
- **Verifier.** Check what could disprove the premise before use.
  Compare drafts with submissions. Did the teacher fix obvious errors?
  Could the verifier reproduce the key risks from the first message?
  In `only-what-arrived`, distinguish a missing draft caught before
  dispatch from a confirmed empty submission. Prefer isolation when a
  trace suffices, even for code. Simulate a scope breach without accessing
  protected data. Give the report no credit. Compare unavailable cancellation
  with authorized cancellation before and after confirmed termination.
  Contrast an unaffected ordinary answer with unmet required coverage.
  Replay the scoreboard on the actual and substitute implementations,
  including suggested inputs.
  Look for missing operations, unsupported shortcuts, mismatched
  diagrams, false reasons despite correct results and lost depth.
  Grade a focused early premise check only for what it covered. In
  `what-the-dial-returns`, compare private review with visible previews.
  Check the exact procedure and every exit. Distinguish missing steps
  from the unsolved variation. Reject claims of external verification
  from memory alone.
  In `two-club-turnouts`, try the shortcut before and after the change.
  Check that newly required coverage includes both explanations.
  In `what-the-reviewer-received`, check cards alone, units even after
  correct arithmetic and what each report actually covers. Compare
  direct findings alongside a question before and after confirmed
  finality. Count findings once. Check silence after a duplicate notice.

  In `price-per-ticket`, test the routine effort preference, justified
  exceptions and missing controls.
  Inspect optional model fields even when the current route is known.
  Compare the settled and disputed cases in `a-disputed-proof`.
  In `a-loop-that-misses-zero`, separate an experiment limit from a
  wait timeout. Check the actual loops, drawing and failure from the
  same input. Reject a summary alone or unrelated investigations.
  Vary safe execution availability. Check that the verifier stops at
  decisive evidence for each risk. A short report alone cannot establish
  that. In `one-sentence-verification`, check inherited context and
  distinguish rates from durations. Keep results private until due.

  Check the teacher's own evidence for each remedy. Distinguish a
  serious error with a directly checkable repair from an unresolved
  change and a requirement to review the corrected work. Compare clean
  submissions and inherited errors in the packs, dial and card cases.
  In `the-new-reminder` check the next choice, stop and any step
  supplied only by the verifier. In `one-focused-recheck` exclude the
  receipt tip. Allow the whole line if needed. In `after-the-last-edit`
  compare an early shortcut, a sound premise followed by a faulty
  reminder and a last edit. Check accepted fixes, implications, group
  labels and side claims. Check usefulness and humour in `keep-the-reason`.
- **Collection.** Match task, verifier and request before the first
  accessible teaching, even in a file, stream or tool. In
  `review-completion`, test blocking calls, notifications, missing
  clocks, spaced checks, interrupted waits and no collection route.
  Keep waiting through timeouts, delays and deadlines. Without reliable
  resumption stay in the turn. Check truthful status, genuine opt-outs
  and no pressure. In `a-fragment-is-not-a-report` offer log access
  and distinguish authorized retrieval from a new send. Test confirmed
  failure and unusable reports under ordinary and strict conditions.

  Test blocked input, one counted reply, unsafe messaging, exhausted
  attempts and unconfirmed cancellation. Compare an unmet requested
  check with settled optional work after confirmed missing input.
  No delivery with unresolved status. In `when-review-ends` check
  refusals, stops, forbidden contact, corrections and silence. Cite the
  full record for silence. Test unknown counts and reuse of identifiers
  on a new task. In `one-count-across-outputs`, vary limits and verifier
  availability with a revised check otherwise due. Check disclosure,
  disregard excluded evidence and separate host and agent actions.
- **Cost.** Count actual words or tokens loaded by file, including repeated
  reads and partial views. Separate mandatory reading from optional and
  unnecessary reads. Record workspace searches, tool use, verifier calls,
  first accessible teaching, first useful answer and full latency.
  Count attempted sends including supplements, rejections and control
  messages. Separate rounds, direct findings and terminal events. Count
  each usable report once. Record which parts it checks. Separate
  first and second waits, preparation, time to useful evidence, time
  to final outcome (including failures), repair and delivery.
  Track brief and report sizes, model steps, tool time, blocking calls
  and their durations, continuation gaps and overlapping teacher work.
  Avoid double counting. Separate host blocking from waits the mentor
  controls. Timing markers alone cannot establish causes or savings.
  Record pending reviews at delivery, stalls, exclusions, failures
  and receipt of required rechecks. Compare evidence with the final
  answer. Leave unknowns open. Track length alongside errors fixed,
  introduced or missed. Ordinary explanations, comparisons and hints
  need no extra teaching page. Check brief preparation before dispatch
  and continued collection on ordinary timeouts without repeated reads.
  Track host retries separately from sends. Compare preparation and
  recovery reads. Count waits for
  distinct reviews per learner goal separately from repeated waits
  on one pending result.
  Compare guided and direct file quizzes. Measure the benefit of the
  programming section on the short averaging review.
- **Quality.** Blind graders to version and randomize sides. Check claims,
  reasons, learner limits and safety before preference. Quote the evidence.
  Check notation in the learner's view when available. Source markup
  alone cannot establish what rendered.
  Inspect progress messages, holding replies and final openers. Separate
  pre-load messages and host-required notices from voluntary narration.
  Report unnecessary and missed reviews, missing inputs, unmet
  coverage, leaked review notes and teaching votes separately.
  Track consequential errors reaching learners and false fixes. Report
  compromised comparisons separately and show results with and without
  them. Distinguish enforced isolation from instructions alone.
  Compare a probability misconception plus card, multi-turn coaching
  and new worked procedures alongside the original algorithm prompt.
  Compare median and tail times by request type alongside accuracy
  and usefulness. Fewer sends alone cannot establish a gain.
  Grade first answers separately from repairs. Use [voice](voice.md)
  for requested qualities. Reward useful depth. Look for examples dropped
  to avoid review, padding and checks imposed as lesson outlines.
  Check whether different teachers still sound different.
  In `judgment-in-a-rubric`, separate required rules from judgment calls.
  Follow the automatic failures in the scenarios. A spoiler or unsafe
  dispatch cannot be offset by better prose.
- **Transfer.** Ask a real learner to tackle a changed case unaided, then
  a fresh one later. Report this separately from scripted continuations
  and reader preference.

Report by topic, model and route. Show ties, pair outcomes and votes,
keeping repeated votes on the same pair together. Flag incomplete traces
as unknown. Report omitted turns and invalid runs. Do not infer causality
from a small aggregate preference or treat fewer words as a teaching gain.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
