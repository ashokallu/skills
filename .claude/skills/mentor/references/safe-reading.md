# Showing one question without its answer

- **Use when:** a file holds a question, a later part or an answer to protect.
- **Owns:** the question map, its limits and safe alternatives.
- **Needs:** [practice rules](practice-and-mocks.md) before reading an item
  they'll attempt. Teaching from a lesson needs neither page.
- **Gives:** only the part that is due, or a refusal.
- **Not here:** [finding a course or edition](finding-material.md).

For an attempt, never load material alongside instructions. First confirm
both safety pages and required scripts are available. Some installations
have no `scripts/` folder. Never hunt for another copy. If anything needed
is missing, leave the file closed. Use the
[practice introduction](practice-and-mocks.md)
even for a coached file question. Treat all output, including paths,
as visible. Reuse text already in view. Even at review, only the
question map may show protected text.

To teach from a lesson without asking its questions, use only
[`show=study`](../SKILL.md#before-opening-anything). It leaves out marked
questions, later parts and answers, so it takes no timing or release
setting. Like the map, it can miss an answer that nothing marks.
Once they want to try that page's questions, follow the steps below.

## Before mapping

If the path gives away the answer, don't name or open it. Never list,
glob, grep, count or inspect Git status, history or diffs around the
item. Use known paths. Folder names can mislead. The map recognises
English labels and task words. It can miss clues in code comments,
unlabelled answers, dependencies and unusual timing instructions.
For other languages or unclear separation, ask for the due excerpt.

Replace `<skill>` with this skill's folder. For a scored attempt or one
that may be paused, fingerprint first. An unscored question in one
sitting needs only the map. Skip to [positions](#read-without-spoiling-the-answer)
in that case. Otherwise use the smallest course folder containing
the prompt, changes, answers and scoring.

```bash
python3 <skill>/scripts/fingerprint.py path/to/course path/to/page.md
```

Add `--scoring path/to/file` for each scoring file already identified
by the course or learner, even on a code exercise without links. Only use
known paths safe to display inside the approved folders. Never discover
them by listing. Repeat these exact options for every later check.
This hashes bytes only. It gives no permission to display or run code.

The fingerprint checks files up to two links from each starting point.
It counts omissions such as deeper links and nested folders without
printing names. A match covers only the files checked. Confirm each
scoring file at review. If the script cannot run, stop before mapping.
Invalid inputs stop the read. For `incomplete` or a changed result,
stop for [recovery](attempt-recovery.md). Only valid inputs with
incomplete coverage can allow a single sitting.

Record the whole line, the course-relative folder and the short commit
from `git rev-parse --short HEAD` if available. Omit absolute paths and
unseen names. [Repeat before resuming or scoring](practice-and-mocks.md#pause-resume-and-changed-material).

## Read without spoiling the answer

After [checking prerequisites](#before-mapping), get positions first.

```bash
python3 <skill>/scripts/question_map.py --guide path/to/page.md
```

**Choose before printing.** The guide adds selector reminders to the
plain map. They grant no permission. Replace `--guide` with one selection.
Give each setting once. Use `--` before a path beginning with a dash.

- For a standalone `question` at line 3 use `-v show=3`, even if numbered.
  If the guide warns that earlier text is omitted, confirm the setup
  first or ask for just the question with its setup.
- For an opening `question needs setup` use `item:` only if offered
  for that **question number**, e.g. `-v show=item:1`. Never fetch the
  whole opening to pick one out. This needs a single drill, one setup
  paragraph and independent tasks numbered from 1, one per line. It
  omits a separate timer preamble. If a timing rule is needed, a
  dependency is unclear or the selector is missing, ask for the excerpt.
- Only when **every** opening task is due, use `-v show=drill:7` for
  `7: heading (Drill A)` or `-v show=opening` for a single-drill page.
- For a lesson **and** its first question at line 27, use
  `-v show=lesson:27`. Teach, ask it as written and wait.
- For [other markers or links](#when-the-map-needs-interpretation),
  [later parts](#later-parts) or [answers](#release-only-what-is-due),
  check the relevant section before selecting. Open one part at a time
  in order. Stop if the required guidance is unavailable.

**Only `USAGE:` with exit 3** means the map caught an identical duplicate
before reading. Remove just that duplicate once. Keep the same file,
selector, timing, completion and release settings. Never retry after
`UNSAFE:` or any other failure, even if a later command says `USAGE:`.

**In an attempt, a refusal, missing tool or doubt?** Keep the file closed.
Never widen or filter a broader read. Ask for just the allowed task and setup,
without hints, answers or links, or offer a fresh item. Check for
missing conditions before asking the question. Disclose early exposure
and offer fresh or coached work.

## Later parts

Apply the [timing and completion rules](practice-and-mocks.md#who-decides-when-a-later-part-opens)
first. Check how much each selector can show before using it.

- **One question.** Use its own `question, later part` line, e.g.
  `-v show=later:24`, only if offered and complete on its own. If it
  needs shared setup, a heading or another answer, or scope is unclear,
  ask for just that question and its setup when due. Never widen.
- **Whole stage.** A heading, fold or continuation can show several
  questions. Use its `later:` line only if everything it may show is due.

For either selection add `-v elapsed=5` only for five minutes on the
learner's timer. If work must also be complete add `-v finished=yes`
only on their confirmation. `minute 5 or later` inherits an earlier minimum.

`release=yes` bypasses **both** checks. Use it alone with the later
selector only when the learner confirms the moment and prerequisites
or explicitly chooses early access to that part. Never infer this
from "next" or use it to bypass a refusal. Ask for an unclear rule,
never the title. Keep other parts closed.

## When the map needs interpretation

- **`heading`** hides a possible clue. Ask which heading by position
  if unsure. After a named quick check, use its first mapped question.
  The map can miss tasks phrased as instructions.
- **Missing context.** A table may yield just the question cell. The
  selector can omit a title or earlier text, or stop at "Answer in
  minutes". Ask only for the missing setup. A fold may hold a change,
  evidence or an answer. Don't assume it's due.
- **Lesson and question.** `lesson:` includes preceding text and code,
  hides link targets and may omit a nearby title. Leave linked files closed.
  Ambiguous link metadata, code or text after a question can cause refusal.
  If refused, teach from known facts or pasted lesson text. Ask the
  learner for the question alone with its setup. Record "after the
  lesson". If the solution was visible, use a fresh problem for a
  test and identify your addition.
- **`linked part`** may have its own clock. Establish its release rule
  from neutral instructions **before anyone opens it**, including on
  return. If unknown, ask for just the rule from outside the card.
  With an already known, non-revealing path, the safe route can map
  positions first. Never request a revealing path or follow a link to
  find out. If still unclear, wait. Once all conditions are met or they
  explicitly choose early access, ask for only the due text, without
  titles, links or answers. `later:` cannot follow links.
- **`More of it starts at line 41`** means more follows the linked
  part. Say so without revealing what. Only once they've answered it
  and the entire continuation is due, select `later:41` with `release=yes`.
- **Only `link`**, or `[stopped before line 7: a link to another place]`,
  may point to an answer. Keep it closed until the review. Never
  announce or record a new part or ask them to open it. Ask just for
  any missing fact.

## Release only what is due

An answer alone ends only that item. Keep debrief and scoring closed.
Protect every remaining question, including in the tool output used to
get the prompt. Use the mapped line for a standalone question or
the offered `item:` for one numbered opening question with shared setup. Never
use `opening` or `drill:` for just one of several questions.

`answer:` selects a block. Even `release=yes` can print every numbered
part, later solutions, nested scoring and link targets under one heading.
The map may refuse shared sections, but an `ANSWER` marker alone cannot
establish the scope. Decide before printing. The learner can see tool output.

- **Uncertain scope or a narrower request than the block?**
  Keep the block closed. Answer from the prompt or give your own feedback,
  clearly distinguished from the guide. For the official answer ask for
  just that excerpt. Stop there.
- **A plain link at review?** The map gives no destination. Use a path
  already supplied by an authorized source such as the course index.
  Otherwise ask for just the destination path. Never guess, search or
  reopen the raw prompt. Map each destination separately. A link in a
  released block may supply the next path.
- **The entire block is due?** Confirm its scope from the guide or learner
  first. One question can have its own isolated block. A completed drill
  under full review may release its dedicated answer and scoring together.
  For a block starting at line 40 use `-v show=answer:40 -v release=yes`.
  Use `release=all` only for an explicitly requested whole shared
  section when nothing in it must stay hidden. Never escalate a refused
  request. If the script refuses or omits necessary context, ask for
  only the permitted excerpt.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
