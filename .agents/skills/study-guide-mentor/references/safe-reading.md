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
A working script reporting incomplete coverage still permits a single
sitting. An unscored question in one sitting needs only the map.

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

For example, `7: heading (Drill A)` means that `show=drill:7` prints its opening.
After `18: heading (Quick check)`, the first line marked `question` is the first
question of that check. A line that says only `heading` has a title that might
give something away. If the learner means a section that the map does not name,
ask them which heading it is, counted from the top. Do not search for their
words.

Then let the same script print the text of **the one item that you will ask now**.
Fetch no second question as a spare. It prints a whole part or nothing. It
refuses when an answer, a later stage or missing setup may be involved.
Put the options between the script name and the page path.

| You want | Add |
| --- | --- |
| The question that starts at line 29 | `-v show=29` |
| A lesson that you will teach, down to its first question at line 29, and that question | `-v show=lesson:29` |
| The opening of a page made for one drill | `-v show=opening` |
| The opening of the drill under the heading at line 18 | `-v show=drill:18` |
| The change or follow-up at line 24, when the map shows no time or cue for it | `-v show=later:24` |
| The same, when the map says `(minute 5)` and the learner's timer says 5 | `-v show=later:24 -v elapsed=5` |
| The same, when the map says `(minute 5, after the work before it)`, the timer says 5 and the learner says they are done | `-v show=later:24 -v elapsed=5 -v finished=yes` |
| The same, when the learner chooses to open it now | `-v show=later:24 -v release=yes` |

- **Do not read around it.** `UNSAFE` means that a question and an answer may
  share those lines. Do not open them another way.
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
- **Openings:** it stops before the next drill, answer or change, and names the
  kind of line it stopped at. It prints no title, and says so if a title inside
  may matter. A change that is due does show its title, because that can hold
  the new fact. It refuses when a task needs a link, or when a table, an
  unlabelled fold or a smaller section may belong to the drill. Use it only on a
  drill. For a lesson, use `lesson:`. On a page with several
  drills, use `drill:` with the right heading's line.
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
- **Read what it printed before you send it.** If nothing in it asks for
  anything, or if it refused, ask the learner to paste the task.
- **`question needs setup`:** the question depends on text, code or a table above
  it. Use `drill:` with the line of the heading above it, which prints both.
- **`[text above it ... is not shown]`:** the question has its own label, but more
  text comes first. If that may be needed, ask the learner to read from the
  heading down to the question.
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
  or ask the learner to open the link. Keep it closed until the review. If the
  question itself needs the link, the script refuses instead of stopping.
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
Protect every remaining question.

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
