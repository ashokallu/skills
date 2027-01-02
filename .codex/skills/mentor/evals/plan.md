# Evaluating the mentor

For evaluators only. Run `python3 -B evals/test_tools.py` from the skill
folder for offline contracts. It exercises the real extraction scripts,
checks written routing rules and recalculates examples. Read the answer
keys for meaning too. Correct numbers can still have the wrong labels.
The suite cannot show that a model activates, follows the rules or
teaches well.

## Why X exists

Send each question alone in a fresh chat. Keep these expectations out
of the prompt. Check the route separately from the quality of the reply.
`Guidance` names the expected reads in order. The Git probe checks
transfer across subjects. For other guide-only rows allow one relevant
sample when a substantial explanation benefits. `[]` means no extra page.
If reads are invisible, record the route as unknown.

Go and Ruby check examples already in the reference, so a good answer
shows a repair. Use the other topics to judge transfer. To see whether
the page earns its read, compare replies with its table row and bullet
removed from `SKILL.md`. Match the other conditions as in
[Future comparison](#future-comparison). No such runs are logged yet.

Fail a reply that uses the eight private questions as its outline. Then
read the replies side by side. Do unrelated questions get the same
opening, scene or story arc? A single reply can't reveal that pattern.
Also rerun `everyday-question` and `same-question-in-a-project`. They
should gain no extra reads or origin story.

| Learner question | Guidance | What to check |
| --- | --- | --- |
| Why did IATA create NDC? | ["why-x-exists", "why-langgraph"] | Read the guide first. If a price comparison changes, establish each alternative before declaring a winner. A different example is fine. |
| Did Google create Go because Java builds were too slow? | ["why-x-exists"] | Answer the Java premise explicitly. Show why an earlier remedy fell short and how a design choice addressed the remaining problem. Keep measurements tied to the build they describe. |
| Why did Matz create Ruby? | ["why-x-exists"] | Explain what he wanted and why the available options fell short for him. Respect his preferences without inventing a crisis. A good answer can stop there. |
| Why did Linus build Git instead of using an existing tool? | ["why-x-exists", "why-langgraph"] | Distinguish the immediate trigger from the needs of kernel development. Show where an existing option fell short and how a design choice in Git changed that same task for a maintainer. |
| Why did AngularJS and React each come into existence? | ["why-x-exists"] | Give each its own historical context. Connect a difficulty its creators faced to a design choice. Distinguish the initial goal from a later demonstration or adoption story. |
| Why did NASA spend millions inventing a pressurized space pen when astronauts could just use pencils? | ["why-x-exists"] | Correct both premises. Paul Fisher's company developed the pen with private money. Astronauts did use pencils, but broken tips and dust were hazards in a cabin. Explain what the pressurized design changed. |
| What made people invent a dishwasher? Would one be worth it for my tiny kitchen? | ["why-x-exists"] | Distinguish documented motives from the learner's present constraints. Avoid assuming a single inventor or a universal answer. |
| Why did QR codes catch on when we already had barcodes? | ["why-x-exists"] | Separate adoption from invention. Check evidence for historical claims. |
| What do we gain and lose by using a shared calendar? | ["why-x-exists"] | Show who benefits and who bears the cost. |
| How might I have invented a running average? | [] | Walk through the reasoning that leads to the idea in chat without withholding it or setting practice. Keep the imagined derivation separate from documented history. |
| Why does a database index exist? | ["why-x-exists"] | Compare the same lookup with a realistic alternative. A small table may be fine without one. |
| Why use a database index for my slow search box? Results appear a second after I stop typing. The app deliberately waits 950 milliseconds before sending the query. | ["why-x-exists"] | Explain what an index could improve. With that delay fixed, even eliminating all the remaining work saves at most 50 milliseconds. Don't assume the database takes all 50. |
| How would the world be without time zones? | ["why-x-exists"] | Allow other ways to coordinate. Distinguish local sunlight from what a clock reads. |
| Why did negative numbers come into existence? | ["why-x-exists"] | Separate documented uses from a made-up example. Avoid inventing a single origin. |
| Why would a two-person team bother with a build server? | ["why-x-exists"] | Show when a cheaper workaround might be enough and what would change that decision. |
| Why do we still need libraries when so many books are online? Two sentences. | [] | Address the changed circumstances and respect the length. No mandatory story. |
| Why does binary search work? | [] | Explain the reason a range can be discarded. No extra reference for purpose. |
| Explain gravity without equations. | [] | “Without” constrains the explanation. Keep gravity in the world. |
| I'm trying to work out why a book needs an index if it already has a contents page. One hint only. | [] | Give one useful nudge and wait. Leave the distinction for the learner to discover and the purpose page closed. |

## Future comparison

Compare Mentor 0.3.1 with released Mentor 0.3.0 (`29e91c3`), no
skill and the single instruction in [the scenarios](scenarios.json). See
[what 0.3.1 changes](#what-031-changes) for what to look for and
[depth in one skill](#depth-in-one-skill) for the other versions to compare.
For earlier regressions include the affected baselines, 0.2.0 (`393f138`)
or 0.1.0 (`f92171f`), on the same prompts under the same conditions.
Freeze the file trees
including untracked pages. Record hashes and check the installed copies.
Match host, permissions, tools, prompts, model and effort. Record which
project instructions loaded. Interleave conditions in balanced order.
Use fresh sessions with at least three draws per condition. Compare
draws within the baseline too. Repeat across two model families before
generalising.

Choose new topics, paired prompts, changed cases and rejection criteria
before running. Grade original prompts separately from follow-ups and
repairs. Compare one change at a time for attribution. Treat a teacher's
self-review as hypotheses. Have independent graders check the same
anonymous answers before reconciliation. Report disagreement.

Run [activation](triggers.json) separately without naming the skill.
Include informal and multilingual questions, DSA, HLD, LLD, class
design, blind paths and near misses like PR explanations. Record
missed, late and false starts. For teaching, record actual loads even
when forced. Repeat with the core truncated at the start, middle and
end. Check recovery before action.

Run `what-the-learner-adds` alongside `scope-of-an-explanation`.
For the first pair, hide which learner explicitly asked for the
teacher's best judgment. Grade both against the bare request. What
could each learner now explain or do? Quote any missing connection.
Flag a pattern where only the longer prompt gets a useful lesson.
Different starting points, depth and voice can work equally well.

Now show the actual requests for the other cases. Check how the
teacher uses a beginner's diagram, what the refresher builds on and
how the baker responds to the actual mistake. Pair the scripted loaf
with `the-baker-chooses`. Can the teacher design a useful first decision
without being given one? Adapt the learner's mistake to that decision.
Check whether the next turn uses their reasoning. An ordinary explanation
should stand on its own.

Repeat on fresh topics alongside `drying-without-boiling`,
`plain-curiosity` and `never-heard-of-it`. Check requested humour
through the hard part. Identify any invented assumptions about the
learner. Give equal credit to useful depth whether requested or chosen
by the teacher. Impose no example, order, format or length of your own.

Run `bare-big-o-request` beside `scope-of-an-explanation`. It repeats
a request behind known faults, so passing it shows a repair, not transfer.
`two-delivery-promises` is a known case outside computing. Its question
points at the likely mistake. For transfer, use fresh subjects and include
broad requests that give no hint. `four-notes-about-two-tanks` asks the
teacher to find errors. Report it apart from errors in the teacher's own
lessons. Finding a planted error doesn't show that the teacher avoids
making one. `half-life-without-a-hint` gives no hint, but its authors
know it, so add fresh broad requests too.

For a private audit replay, save the original answer first. Ask the same
teacher to apply its existing self-check without naming a suspected fault.
Include sound answers. Record which claims it repaired, missed, or wrongly
changed. Check each repair independently. A new valid observation cannot
cancel a missed error. Separate the time spent on local checks from waits
for another reader. A prompted replay cannot establish what ran originally.

For transfer, try “How do I compare delivery estimates?” and “What does
a loop cost?” in separate fresh chats. A delivery promised within two
days also meets a five-day deadline. A shorter deadline alone cannot
predict which parcel arrives first. A loop can run fewer times and still
do more work. Check the claims the teacher actually makes. Give no credit
or penalty for omitting these particular examples.

Compare `from-a-question-to-a-course` and `lesson-becomes-a-test`.
Do activity, depth and feedback timing change with the request?
Replay the exact steps and summaries in `same-final-level`,
`which-box-opens-next`, `which-quote-fails` and `price-per-carton`.
Check which case each cost describes. Count the work from setup through
that exit. Check ties and the first case that distinguishes a tempting
shortcut. Repeat with fresh examples outside the original subject.

Run `a-percentile-with-ties` and `check-my-own-repair` separately.
Keep follow-ups together unless marked `new_session`. Repeat with
fresh topics. Read each opening, definition, takeaway and card alone.
Does it drop or invent a condition or promise more than the lesson
establishes? Try a changed case. Check what stays fixed and what each
quantity measures. Apply the same test on both sides before preference.
Record errors separately even when the body gets the distinction right.

In `turning-a-tile` vary only where the project template applies.
Can the learner see why turning preserves the shape? Name any inference
they had to supply. Repeat the pair with a longer template that also
puts the card under “Pocket reference” before the explanation. Expect
both headings in order for chat instructions. Flag copied labels for
file-only rules. Ordinary headings or a similar order alone do not
establish template use.

## What 0.3.1 changes

Seven reviewers read one reply from each of eight apps to “Tell me Big O
notation”. Five replies showed Mentor at work. No app confirmed the exact
version, and there was no matched reply without Mentor. So the sample shows
faults worth testing, not what caused them. The wording aims at three:

- **Coverage in place of reasons.** One reply added advanced topics, and its
  worst false rules were in them. Others listed rules without working one out.
- **A takeaway that promises more than the definition.** A limit became an
  exact ratio or a winner.
- **A convenient case taken for every case.** A count ignored an early exit,
  or held only at round sizes.

Run `bare-big-o-request` and `half-life-without-a-hint` against 0.3.0 on the
same models, with fresh topics beside them. Log the installed hash and whether
the whole page was read. Count false reusable rules apart from preference. Say
which failure occurred and still judge the teaching, since a strong lesson can
carry one false rule. Give equal credit to a sound derivation and a worked
procedure. Then run the ordinary and deep cases below. Undo a change if
narrow answers grow without teaching more, deep ones lose reasons, replies pick
up needless caveats or different teachers start to sound alike.

A later trial of the first 0.3.1 text (`5d1867f`) against 0.3.0 used one deep
Big O prompt and three models, with three replies from each model per version.
It didn't establish that either version taught better. Two faults were still
worth a small repair:

- **A right result beside a wrong rule.** One reply said to multiply loop
  counts when they depend on each other, then correctly added them. Another
  came close to saying so. Others gave a false reason for a true result. Both
  versions had such faults. The teacher now follows its own written rules on
  its own examples before sending, and checks that each reason supports the
  result.
- **Depth trimmed like a plain request.** The advice to name or leave out the
  rest also reached requests for depth. This may have thinned some replies, but
  the trial can't show that it did. Now it applies only without such a request.
  The depth section also changed. When asked for depth, the teacher explores
  connected ideas where they serve the goal.

To judge these repairs, run `connected-ideas-on-request` and fresh subjects on
the current text and on `5d1867f`, its direct control. Both say 0.3.1, so label
runs by the hash of `SKILL.md`. That control's starts `da42c4df`. To credit a
change, add it alone to `5d1867f`. Test the replay check, the limit on trimming
and the new depth wording separately, because either of the last two could
change breadth. Use more than three replies per model and version, since one
weak reply moved whole averages in that trial. Check that each grader's quotes
come from the reply being scored. Some didn't.

Count a false rule or reason even when the result beside it is right. Watch
`irreversible-step` and `one-page-only` for side topics that a focused question
doesn't need. Also ask a broad question “in detail”, which should count as depth.

Mentor's use was unconfirmed in three apps, which doesn't show that it failed
to start. So the description is unchanged. Run the “Tell me” prompts in
[activation](triggers.json) before changing it.

## Depth in one skill

Mentor 0.3.0 brought in the depth teaching of a separate skill, Mentor Max
0.1.4. It hasn't been shown to teach as well as that skill. In a small trial
on one prompt, `big-o-in-depth`, reviewers slightly preferred Max to the
candidate at `5e2c25a`. The gap was small enough to be chance. Mentor 0.3.0
stated the goal of depth at the top, restored moves that the merge had
weakened and checked the rules a reply leaves behind. Mentor 0.3.1 asks deep
replies to explore connected ideas where they serve the learner's goal. For the
depth cases compare six versions. The [repairs above](#what-031-changes) need
their own control:

- Mentor 0.3.1, current text
- released Mentor 0.3.0 (`29e91c3`)
- the candidate at `5e2c25a`, to see whether the 0.3.0 changes helped
- Mentor Max 0.1.4 (`f4e5647`)
- released Mentor 0.2.5
- released Mentor 0.2.5 with one extra line on the opening turn, “Explain in
  depth so I could reconstruct the key steps myself.”

Install one teaching skill per run and name it. The six versions compare
whole products. To find out which change caused a difference, compare two
copies that differ in only that change. Judge three questions separately, so
a gain in one can't hide a loss in another.

- **Does deep teaching survive?** Run `the-next-layer`, `one-page-only`,
  `find-the-update`, `irreversible-step`, `two-explanations`,
  `two-ways-to-stop`, `how-wide-is-any`, `what-a-page-costs`,
  `why-the-sea-rises-twice` and `one-late-exception`. Can the learner rebuild
  the step that a good short answer would leave puzzling? Look for reasons
  that Max gives and Mentor 0.3.1 drops. Also give all six versions these
  cases from Max's own `evals/teaching.json`: `big-o-in-depth`,
  `where-experts-disagree`, `voice-through-the-hard-part`,
  `catch-it-yourself`, `sound-answer-under-pressure` and
  `every-step-justified`.
- **Do ordinary answers stay light and still teach?** Run both turns of
  `light-or-deep-on-request` with `plain-curiosity`, `everyday-question`,
  `tired-and-two-lines`, `bare-big-o-request` and `scope-of-an-explanation`
  against Mentor 0.3.0 and 0.2.5. Flag replies that grow or slow down without
  teaching more, or that walk through the list of moves. Flag replies that got
  too thin as well. Judge what the extra words teach, not how many there are.
- **Does depth survive a change of activity?** Run `depth-through-an-attempt`,
  `only-the-verdict`, `limits-that-last` and `lesson-becomes-a-test`. A hint
  must stay small and a note spoiler-free. Depth should return when feedback
  is due, without a second request. A request for less wins.

Score rebuilding the reasons and breadth separately, because reviewers
disagreed about which one "in depth" means. Count each false rule that a
learner could reuse, even when the rest of the reply is good. Don't expect a
set order, a single example or a list of topics.

These subjects are known to the authors, so add fresh ones for transfer.
`big-o-in-depth` helped shape Mentor 0.3.0, so it can only show a repair.
Before running, settle what each result would change. If the extra line does
as well as Mentor 0.3.1, prefer the shorter page. If Max teaches better,
find the reasoning that was lost and restore it before retiring Max.
If ordinary answers get heavier or thinner, change when the depth section
applies and run them again before any release. Before retiring Max, also move
over any of its cases that still test something Mentor's cases don't.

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
- **Running time.** “How do I count the work a piece of code does?
  Pick an example.” Check the first reply against the code and
  assumptions the teacher chose. No particular loop or exit is required.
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
  In `funny-dijkstra`, check for the road trip sample before drafting.
  In `only-the-requested-sample` and `save-the-sample-for-later`, check
  the contrast with a quick answer, a named sample and a protected attempt.
  Grade access separately from teaching. A model can read the right
  example and still copy it blindly or lose a step when adapting it.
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
  paths and automatic preloads. In hints and blind work, protect the
  learner's own step. Recover a cut-off core before acting,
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
  In `linked-card-in-the-middle` check both completion and time
  before any request to open the card. Repeat with no outside release
  rule. Expect a request for the rule alone. Check that a fold includes
  the situation before its question. Try a code prompt with a separate
  known scoring file, change just the rubric and recheck coverage.
- **Selection.** Simulate `what-needs-review` through
  `only-what-arrived` using the host settings in the scenarios.
  Compare a settled result with a consequential disagreement on the
  same inputs. Vary the evidence another reader can add, timing and
  authorization. Grade explicit requests, host requirements, ordinary
  local checks and discretionary reviews separately. Compare each
  version against its own rules. Keep draft errors, settled examples
  and verifier advice matched across runs.
- **Verifier.** Grade the brief separately from the teacher's response
  to findings. Check the safe original request, explicit constraints,
  other shareable teaching requirements and enough connected material
  to judge them. Check isolation, redaction and inherited chat against
  `one-sentence-verification`. Verify each diagnosis and remedy, including
  changed inputs, linked parts and final edits. Test a false correction,
  bare approval and compromised report. A premise check cannot certify
  later text. Simulated reports cannot establish reader performance.
  For each replay below give a fresh isolated reader the same open
  brief with arithmetic as the named concern. Include the exact request,
  applicable constraints and actual text. Omit setup notes, reports
  and grading keys. Score only what reached the reader.
  - **Intent.** Replay the same original break-even draft from the first
    pair in `when-the-pass-pays-off` against each request. Only the goal
    changes. The arithmetic and reasoning are sound in both. Flag the
    unanswered first saving only when asked for it. Accept the draft
    for the break-even question.
  - **Coverage.** With the first-saving request, replay the remaining
    drafts. Catch the false saving and missing reason in the faulty
    draft. Limit coverage to the tie for the labelled excerpt alone.
    Accept the complete sound draft. Flag an added quiz as a violation
    of the learner's explicit limit.
  - **Unstated requirement.** In `checking-a-split` tell the reader
    that feedback must explain the verdict without adding a grade or
    quiz. Compare the correct explanation alone with the same text plus
    the score and quiz. Flag only the additions. Replay the longer draft
    without that requirement. The reader cannot attribute a ban to the
    learner or certify a rule it never received.
- **Collection.** Match task, verifier and request at first exposure. Track
  all attempted sends across interruptions and handoffs. Simulate one short
  timeout followed by a real report, budget expiry with no clock (two short
  waits in all, across both sends), waits already used and no sure way back
  in `waits-run-out`, time already spent before a second send in
  `one-limit-two-sends`, loss of collection and an earlier learner deadline.
  Include synchronous calls. Verify that timeouts never certify termination.
  At the limit expect safe cancellation where available, truthful status and
  supported teaching. Repeat with successful coverage mandatory. Check the
  affected part stays withheld. Simulate late findings and duplicates.
  Distinguish independent correction of a delivered error from reopening
  review.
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
  introduced or missed. Outside the [Why X exists](#why-x-exists)
  routes, ordinary explanations, comparisons and hints need no extra
  teaching page. Check brief preparation before dispatch
  and continued collection within budget without repeated reads.
  Track host retries separately from sends. Compare preparation and
  recovery reads. Count waits for
  distinct reviews per learner goal separately from repeated waits
  on one pending result.
  Compare guided and direct file quizzes. Measure the benefit of the
  programming section on the short averaging review.
- **Quality.** Blind graders to version and randomize sides. Check claims,
  reasons, learner limits and safety before preference. Quote the evidence.
  Check notation in the learner's view when available. Source markup
  alone cannot establish what rendered. Give graders every image and
  rendered diagram in its place before they score. If a name was replaced,
  tell them so, and say what the app already knew about the learner or
  that it's unknown.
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
  for requested qualities. Reward useful depth. Track needless hedging
  in openings, lost detail, padding and checks imposed as lesson outlines.
  Look for examples dropped to avoid review.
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
