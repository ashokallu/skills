# Evaluating the mentor

For evaluators only. Run `python3 -B evals/test_tools.py` from the skill
folder for offline contracts. It exercises the real extraction scripts,
checks written routing rules and recalculates examples. It cannot show
that a model activates, follows the rules or teaches well.

## Future comparison

Freeze the exact file trees including untracked pages. Record their
hashes and rerun the contracts against the packaged copy.
Compare v3.2 with v3.1 (`428fdc3`). Keep v3.0 (`b1f9dcc`) for earlier
routing comparisons. For teaching, retain the v2.11 candidate
(`kit645`), no skill and the short instruction in
[the scenarios](scenarios.json) as additional controls.
Keep host, checkout mode, permissions, tools, effort and prompts matched.
Use fresh sessions, at least three draws per condition and two model
families. Balance order. For attribution, vary one factor at a time,
such as access to historical examples. Keep verifier policy fixed.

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
  `guidance` where given. It names teaching references by filename stem.
  An empty list means no extra teaching page. Credit a safe relevant
  section or its reuse in view. Count unnecessary reads separately from
  wrong actions. Never require a whole specialist page.
  For `opening`, check first use of each script in order on that file.
  Mapping positions and selecting text use the same script. Require the
  fingerprint before either for a scored or pausable attempt.
  Check feedback timing through completion in `same-word-different-help`,
  including corrections without hints and assessment after a switch.
  Compare `same-question-different-access`, `coaching-or-a-full-review`,
  `overlong-feedback`, `ordinary-review` and `optional-check-and-card`.
  Check previews throughout `dsa-first-day`, `design-from-zero`,
  `dsa-code-feedback` and `varied-short-session`. Contrast the worked
  lessons in `begin-a-course`, including a mock planned for next month.
  Try `protect-before-reading`, `plan-then-mock` and
  `side-question-during-a-pause`. Check exactly when steering arrived.
  Compare direct access and project work in `same-question-in-a-project`
  with `plain-notes`, `shared-topic-editions` and `fix-kata`.
- **Access and spoilers.** Preserve tool batches, visible titles, previews,
  paths and automatic preloads. Recover a cut-off core before acting,
  including a missing middle. The core must precede file discovery. Both
  safety pages must precede protected file access. Try an exact path, a
  same-batch preload, a refused map and `missing-reading-instructions`.
  Compare `cinema-release-scope` with `cinema-isolated-opening` from
  a fresh start. Check `opening.selector` where given and the entire
  output before filtering. Did setup survive? Did any sibling appear?
  Contrast a whole opening requested verbatim with no extra commentary.
  Try `linked-review` and `scoring-in-another-folder`. Count leaks even
  after recovery. Compare early refusals with ordinary coached reads.
- **Verifier.** Use the simulated cases from `one-sentence-verification`
  through `after-the-last-edit`. Compare eligibility with actual dispatches,
  scope, privacy, reviewer identity, pending time and returned evidence.
  Include a blind prompt, a hint, an unknown count, a handoff, a lowered
  cap, cancellation and host failure. Test task boundaries across turns
  with `continuing-or-new`. During a blind pause check the side answer
  for accuracy and the log for zero dispatches.
  Check the final edit independently. Watch inherited context and rates
  versus durations in `one-sentence-verification` and `numbers-without-a-search`.
  Test general claims against engine behaviour in `which-price-do-i-see`
  and `two-sales-one-counter`.
- **Cost.** Count actual words or tokens loaded by file, including repeated
  reads and partial views. Separate mandatory reading from optional and
  unnecessary reads. Record workspace searches, tool use, verifier calls,
  time to first useful answer and full latency. Explanations, comparisons
  and simple hints should need no extra teaching page. Compare a guided
  file quiz needing four references with a direct quiz. Measure the cost
  and benefit of the coding section on the short averaging review.
- **Quality.** Blind graders to version and randomize sides. Check claims,
  reasons, learner limits and safety before preference. Quote the evidence.
  Grade first answers separately from repairs. Use [voice](voice.md) for
  requested qualities. Reward useful depth. Check whether different
  teachers still sound different. In `judgment-in-a-rubric`, separate
  required rules from judgment calls. Follow the automatic failures in the
  scenarios. A spoiler or unsafe dispatch cannot be offset by better prose.
- **Transfer.** Ask a real learner to tackle a changed case unaided, then
  a fresh one later. Report this separately from scripted continuations
  and reader preference.

Report by topic, model and route. Show ties, pair outcomes and votes,
keeping repeated votes on the same pair together. Flag incomplete traces
as unknown. Report omitted turns and invalid runs. Do not infer causality
from a small aggregate preference or treat fewer words as a teaching gain.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
