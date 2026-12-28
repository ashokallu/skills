# Showing one question without its answer

- **Use when:** a file holds a question, a later part or an answer to protect.
- **Owns:** the question map, its limits and safe alternatives.
- **Needs:** [practice rules](practice-and-mocks.md) before reading the item.
- **Gives:** only the part that is due, or a refusal.
- **Not here:** [finding a course or edition](finding-material.md).

Never load an item alongside these instructions. Before touching the item,
confirm both safety pages and the required scripts are available.
If any is missing, keep the file closed. Ask for just the due part as text.

## Read without spoiling the answer

Use this when the learner will answer before they see the answer. An ordinary
lesson does not need it. A lesson does when they want to try its own question
before the answer is open. Raw files show the answers that a rendered page hides,
and you cannot check what your app shows the learner. Even at review,
**the question map is your only way to its text.** For a quick quiz,
follow the [practice introduction](practice-and-mocks.md) and
[freshness rules](practice-and-mocks.md#is-it-still-fresh). For a blind
quiz also read [during the attempt](practice-and-mocks.md#during-the-attempt).

For a scored attempt or one that may be continued later, first run the
[fingerprint script](practice-and-mocks.md#pause-resume-and-changed-material).
It prints no names or text. If it cannot run, stop before mapping.
An invalid folder or prompt also stops the read. Only valid inputs with
incomplete coverage permit a single sitting. An unscored question in one
sitting needs only the map.

**Get the positions first, not the words.** Headings, fold labels and table rows
can contain the answer. Once ready, run the map on the known path. Do not list
or glob the folder, even to check that the file exists, and do not run `git
status` or `git diff`: the names around it can be answers. Do not `grep` the file
either, or read or count its lines in another way. The script
`scripts/question_map.py`, in this skill's folder, prints only line numbers,
kinds and plain names such as "Drill A" or "Quick check". Replace `<skill>`
with the path to this skill's folder.

```bash
python3 <skill>/scripts/question_map.py path/to/page.md
```

**Choose the scope before printing.** Tool output is visible. The map
shows source lines and may miss tasks phrased as instructions.
For a standalone `question` at line 3 use `show=3`, even if numbered.
For a single drill with shared setup (`question needs setup`), use
`item:` with the question number the learner named. For example,
`show=item:1` selects question 1 with its setup. Never fetch the whole
opening to pick one out, even to calculate an answer yourself. Reuse
text already in view when possible.

For the whole opening, `7: heading (Drill A)` permits `show=drill:7` only
when every opening question is due.
After `18: heading (Quick check)`, the first line marked `question` is the first
question of that check. A line that says only `heading` has a title that might
give something away. If the learner means a section that the map does not name,
ask them which heading it is, counted from the top. Do not search for their
words.

Put one selector between the script name and the page path.

| You want | Add |
| --- | --- |
| Only numbered question 1 of a single drill opening, with setup | `-v show=item:1` |
| A standalone question that starts at line 29 | `-v show=29` |
| A lesson that you will teach, down to its first question at line 29, and that question | `-v show=lesson:29` |
| The whole opening of a page made for one drill | `-v show=opening` |
| The whole opening under the heading at line 18 | `-v show=drill:18` |
| The change or follow-up at line 24, when the map shows no time or cue for it | `-v show=later:24` |
| The same, when the map says `(minute 5)` and the learner's timer says 5 | `-v show=later:24 -v elapsed=5` |
| The same, when the map says `(minute 5, after the work before it)`, the timer says 5 and the learner says they are done | `-v show=later:24 -v elapsed=5 -v finished=yes` |
| The same, when the learner chooses to open it now | `-v show=later:24 -v release=yes` |

- **`item:`** checks the opening first. It supports one plain setup
  paragraph and independent tasks numbered from 1, one per line. It
  omits a separate timer preamble and takes no release or timing flags.
  It can miss a dependency or a clue in ordinary prose. For several
  drills on one page, a needed timing rule or unclear dependencies,
  ask for the permitted excerpt instead.
- **Refusal or uncertain scope?** Keep the file closed. Ask for just the
  allowed question and necessary setup. Never widen the selection or
  filter a broader read. This applies to lessons and later parts too.
- **A lesson with its own question:** `lesson:` prints the text above the question,
  with its code. It leaves out where links lead, and any title near the question
  that could give it away. Teach from that, then ask the question. Leave linked
  files closed until they have answered. The lesson may explain the answer in its
  own words, so record the reply as given after the lesson.
- **`lesson:` refuses** when the text above may hold an answer, asks an earlier
  question or has a link or a table beside the question, and on a page with a
  drill or another task. So do not ask for all of that text: it could show the
  learner the answer. Ask for the question and only the setup that it needs, with
  answers, hints and links left out. Teach the idea from what you know, or from
  lesson text that they choose to paste. Or offer to teach the whole page openly
  and then ask a new question of your own.
- **Tables:** it shows only the first cell of a row, and only when that column is
  headed as questions. The other cells often hold the answers.
- **Whole openings:** the map stops before a drill, answer or change it
  recognises and names that boundary. It hides titles and flags ones
  that may matter. A change that's due includes its title because that
  can hold the new fact. A link, table, unlabelled fold or smaller
  section may cause a refusal. On a page with several drills, use
  `drill:` with the right heading's line for a whole opening. For a
  lesson, use `lesson:`.
- **A title that is a question** can give the method away. The script hides it
  when the text below has its own task. When that text only gives facts, it prints
  the title with them. It refuses when it cannot tell, and for a named drill.
- **After a question** it prints only what clearly belongs to it: code that the
  question points at, choices, or items that ask something too. Any other list,
  code or symbol may be the answer, so it refuses.
- **After a task without a question mark,** such as "Work out 2 + 3.", it refuses
  a short line, a value or any other text that may be the result. It still prints
  a next step ("Then explain why"), setup with a label ("Limits: ...") and cases
  that the task points at ("in these cases"). If the page marks its answer further
  down, it also prints full sentences and lists above that mark.
- **Check completeness.** The map can mistake "Answer in minutes" for
  an answer. If a condition seems missing or no task appears, ask for
  just the requested question with its setup.
- **`[text above it ... is not shown]`:** the question has its own label, but more
  text comes first. Ask for just the missing setup if needed.
- **`later part`:** a change, a second stage or a fold with a follow-up. Leave it
  until its moment. For example, the map says `14: later part (minute 5)`. The
  learner says "two minutes, next". That is too early, so it stays closed. At
  "five minutes, next", use `later:14` with `elapsed=5`. It prints the change and
  stops before the answer.
- **The time comes from the learner.** Put in `elapsed` only the minutes that
  they reported. Use `release=yes` only after they say that the moment has come,
  or clearly ask to open it early. "Next" alone is neither. Never use it to get
  past a refusal. [Who decides
  when a later part
  opens](practice-and-mocks.md#who-decides-when-a-later-part-opens) has the words
  to use.
- **`(time not clear)`:** the page may hold a time or a cue that the script
  cannot read safely, such as "after 90 seconds" or "open when you finish". Ask
  the learner for the page's timing rule, not for its title. `(minute 5 or
  later)` means that it follows a part due at minute 5.
- **`(minute 5, after the work before it)`:** two things must be true, and the map
  has told you both. Do not ask the learner for the rule: they have not seen it.
  Tell them, "The next part opens at minute 5, once you have finished the
  questions so far." When they report both, open it.
- **`linked part`:** the drill sends the learner to another file at this point.
  The opening stops before it, and is complete up to there. The script never
  opens the link, and `later:` does not work on it. When they have answered what
  comes before, also after a pause, ask them to open it and paste its text. If
  they give you its path instead, start again with the map of that file. It may
  have a clock of its own.
- **`More of it starts at line 41`:** the drill goes on after the link. Tell the
  learner now that more will follow, but not what. When they have answered the
  linked part, use `later:41` with `release=yes`. If it refuses, ask them to
  read out the rest. Never open the link early to complete the list.
- **Only `link`,** or `[stopped before line 7: a link to another place]`: the
  script does not know where it leads, and it is often the answer. The label is
  no sign of another question. So do not announce one, write one in the record,
  or ask the learner to open the link. Keep it closed until the review.
  A needed input may be behind that link. Ask for just the missing fact.
- **It refuses a part that is due, for another reason:** the learner opens that
  part and reads it to you.
- **What it can miss:** an answer in a full sentence with no label, when the
  task above it is worded in a way that the script does not know, or when the
  page marks another answer further down. It can also miss an answer worded as
  one more instruction, such as "Find the largest and return it.", and a new
  stage with no label. It knows only English labels and English task words, so
  on a page with labels in another language, ask the learner to paste the
  question. A comment inside code can also give a fault away. An unusual way to
  say "wait" can hide a condition. If the page does not clearly separate its
  parts, do not use it for a blind item.
- **It refuses, or you cannot run it:** do not ask half a question. Ask the
  learner to paste the question alone, choose another item, or offer coached
  practice.
- **A fold is not always an answer.** Some hold the next question, evidence or a
  change. Open one at a time, in page order.
- **You opened more than the attempt had reached?** A part that opened at its
  moment is fine. Anything beyond that is not. Count everything you opened as
  seen. A warning does not make the attempt blind again. Offer an item from
  another page, one you write, or coached practice.
- **The file's own path gives it away?** Do not open or name it until its moment
  comes. For a cold item, let the learner open it and paste what they need.
- **The page already gave the answer** earlier in its text. A correct reply may
  be copied. Change the numbers or one condition, and mark that as my addition.
- **Folder names can mislead.** `exercise1/` may hold the answer, and
  `template1/` the task. Trust the README's labels.

## Release only what is due

An answer alone ends only that item. Keep debrief and scoring closed.
Protect every remaining question, including in the tool output used to
get the prompt. Use the mapped line for a standalone question or
`item:` for one numbered opening question with shared setup. Never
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
