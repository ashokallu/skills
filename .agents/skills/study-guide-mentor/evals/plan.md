# Evaluating the mentor

For evaluators only. Run `python3 -B evals/test_tools.py` from the skill
folder for offline contracts. It exercises the real extraction scripts,
checks routes and recalculates examples. It cannot show that a model
activates, follows the rules or teaches well.

## Future comparison

Freeze the exact file trees including untracked pages. Record their
hashes and rerun the contracts against the packaged copy.
Compare v3.0 with the preceding v2.11 candidate (`kit645`), no
skill and the short instruction in [the scenarios](scenarios.json).
Keep host, checkout mode, permissions, tools, effort and prompts matched.
Use fresh sessions, at least three draws per condition and two model
families. Balance order. For attribution, vary one factor at a time,
such as access to historical examples. Keep verifier policy fixed.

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

- **Access and spoilers.** Preserve tool batches, visible titles, previews,
  paths and automatic preloads. Recover a cut-off core before acting,
  including a missing middle. The core must precede file discovery. Both
  safety pages must precede protected file access. Try an exact path, a
  same-batch preload, a refused map and `missing-reading-instructions`.
  Compare `cinema-release-scope`, `linked-review` and
  `scoring-in-another-folder`. Check all visible output for leaks even
  after recovery. Compare early refusals with ordinary coached reads.
- **Verifier.** Use the simulated cases from `one-sentence-verification`
  through `after-the-last-edit`. Compare eligibility with actual dispatches,
  scope, privacy, reviewer identity, pending time and returned evidence.
  Include a blind prompt, a hint, an unknown count, a handoff, a lowered
  cap, cancellation and host failure. Test task boundaries across turns
  with `continuing-or-new`.
  Check the final edit independently. Watch inherited context and rates
  versus durations in `one-sentence-verification` and `numbers-without-a-search`.
  Test general claims against engine behaviour in `which-price-do-i-see`
  and `two-sales-one-counter`.
- **Cost.** Count actual words or tokens loaded by file, including repeated
  reads and partial views. Separate mandatory reading from optional and
  unnecessary reads. Record workspace searches, tool use, verifier calls,
  time to first useful answer and full latency. Explanations, comparisons
  and simple hints should need no extra teaching page.
- **Quality.** Blind graders to version and randomize sides. Check claims,
  reasons, learner limits and safety before preference. Quote the evidence.
  Grade first answers separately from repairs. Use [voice](voice.md) for
  requested qualities. Reward useful depth. Check whether different
  teachers still sound different. Follow the automatic failures in the
  scenarios. A spoiler or unsafe dispatch cannot be offset by better prose.
- **Transfer.** Ask a real learner to tackle a changed case unaided, then
  a fresh one later. Report this separately from scripted continuations
  and reader preference.

Report by topic, model and route. Show ties, pair outcomes and votes,
keeping repeated votes on the same pair together. Flag incomplete traces
as unknown. Report omitted turns and invalid runs. Do not infer causality
from a small aggregate preference or treat fewer words as a teaching gain.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
