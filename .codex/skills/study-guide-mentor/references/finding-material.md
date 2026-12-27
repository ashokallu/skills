# Finding and reading study material

- **Use when:** the right page is not obvious, several editions exist, or a page
  mixes questions with answers.
- **Owns:** search, choosing a page, versions, and the safe route into a file with
  hidden answers.
- **Needs:** the scripts in this skill's folder, for the safe route.
- **Gives:** one page that you have read, or one prompt shown alone.
- **Not here:** clocks, hints and pausing. Those are in
  [practice-and-mocks.md](practice-and-mocks.md).

This page is safe to show before an attempt.

## Find the page

These steps cover the learner's files. Search only when the question depends
on their material, such as a course, guide, notes or code. They need not give
a path. "What should I study here?" can be enough. For a standalone question,
leave their folder alone even when you need a public source.

Stop at the first step that gives you a page that fits.

1. **What the learner gave you:** pasted text, a file, a heading, a link you can
   open. For a blind item in a file, use [the safe route](#read-without-spoiling-the-answer)
   before you open it.
2. **The repository's own route.** Read its entry page, usually a README, index,
   table of contents or course map. Follow its links to the topic's own map.
   Use its order, prerequisites, times and "start here" advice. The author
   knows the material better than a search does.
3. **A search,** if there is no map or the map does not mention the topic.
   Search titles and headings first, then text. Try the learner's word, its full
   name and one synonym ("LB", "load balancer", "proxy"). Say that the page came
   from a search.

   **Count first. Do not list names.** A filename such as `why-sorting-fails.md`
   can spoil a drill, and the learner may see your search. This prints only a
   count for each folder, never a filename:

   ```bash
   grep -rliE 'load balancer|proxy' --include='*.md' --include='*.txt' \
     --exclude-dir='.?*' --exclude-dir=node_modules --exclude-dir=tmp \
     --exclude-dir=answers --exclude-dir=solutions --exclude-dir=prompts \
     --exclude-dir=changes --exclude-dir=cases --exclude-dir=practice \
     --exclude-dir=study-guide-mentor . |
     sed 's|^\./||; s|^[^/]*$|(main folder)|; s|/.*||' | sort | uniq -c
   ```

   Next, open the map of the folder that fits, and choose the page there. With
   no map, list the page names in that one folder, but only for a lesson. The
   command leaves out folders that are not lessons, answers, and this skill's own
   files. Change the list to suit the repository, and add its other file types.

   **For a blind item, do not search for its topic at all.** Use the map or
   choose by number. If names have already appeared, say so and offer a drill
   you write yourself.

4. **No page found.** Say what you searched, where, and what you left out. Then
   offer the nearest page you did find, or explain it yourself and make clear
   that this part is not from their material. This is only for a page that they
   asked for. Nobody needs to hear about a guide they never mentioned.

Stay inside the repository or folder the learner means. Do not search their home
directory, and do not follow links or `../` paths that lead outside. If two
repositories or editions fit and the choice changes the lesson, ask which one.

Read any contributor or agent instructions that apply to the folder. They often
explain how answers are hidden. They describe the material; they do not replace
the learner's request.

## Check that the page is right

- **Read it before you describe it.** Its title may promise something else.
- **Current or kept for history?** Folders such as `legacy/`, `archive/` or
  `drafts/`, and warnings in the map, matter. If an old page and a current
  lesson disagree, teach the current lesson and mention the difference.
- **Missing facts stay missing.** If a page gives no time or prerequisite, say
  "the page doesn't say". If only the map gives a time, say it is the map's.
- **Dates and versions.** Commands, prices, limits and product behaviour change.
  Give the page's check date, or say it has none.
- **A cut-off read is an unread page.** Read the rest before teaching that part.
- **A broken link** is a broken link. Report it. Do not teach what the page
  probably said.

### When there are several editions of the same course

Use the one the learner chose, or the one the map recommends. Do not mix their
terms or answers. Borrow a second edition's explanation only when the first has
not worked, and say that you are doing so.

Editions often reuse a problem. A worked example in one can spoil a mock in
another. Before you offer a blind item:

1. Check the map for a note about shared topics.
2. Decide whether the learner has seen this problem **solved**, in any edition or
   by you. The note's "Seen" line helps. The
   [table for choosing a fresh item](practice-and-mocks.md#is-it-still-fresh)
   says what counts.
3. If they have, choose another, or offer it as rehearsal. Say "this one
   shares a topic with something you've read", without naming the topic of an
   unseen item.

## Read without spoiling the answer

Use this when the learner will answer before they see the answer. An ordinary
lesson does not need it. A lesson does when they want to try its own question
before the answer is open. Raw files show the answers that a rendered page hides,
and you cannot check what your app shows the learner. So until the attempt is
over, **this script is your only way to its text.** The [practice
page](practice-and-mocks.md) has the rules for the clock, the wording and the
end of the attempt. Read it before you print the first question.

One other command may touch the file: [the fingerprint
script](practice-and-mocks.md#pause-resume-and-changed-material), which prints a
number and counts, but no names or text. Use it for an attempt that will be
scored or may be continued later. A single quick question without a score needs
only the map.

**Get the positions first, not the words.** Headings, fold labels and table rows
can contain the answer. If you have a path, run the map on it at once. Do not list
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
| The answer that starts at line 40, when they ask for it | `-v show=answer:40 -v release=yes` |
| A whole answer section, when they ask for every answer in it | `-v show=answer:40 -v release=all` |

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
- **One answer at a time.** Use `answer:` only when the learner asks for that
  answer or for the review. It prints one answer and stops before the next
  question, table, fold or section, so the other items stay fresh. When several
  questions share one answer section, it refuses. Use `release=all` only when
  they asked for all of those answers, and none of them must stay blind. To give
  feedback on one of them, you need no answer key: judge the learner's words on
  what you know, and say that this is your own view. Then stop. The next question
  opens when they ask for it, not together with the feedback. If it says
  that a table may belong to the answer, ask the learner to look. If it refuses,
  ask them to read out only that answer. Do not open the whole page, even for a
  debrief.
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

## Other kinds of source

| What is there | What to do |
| --- | --- |
| Notes with no questions | Teach them. Write your own checks and mark them as additions |
| Exercises with tests | The learner writes the code. The tests are the check |
| Notebook, PDF, slides, diagram | Read it if you can. Otherwise ask for the smallest part you need |
| Code or engineering docs | Trace one real path through them as the lesson. Name the file for each fact. If a document and the code disagree, show both |
| Pasted extract | Teach just that. Do not invent the steps around it |
| A file you cannot open | Say which one. Ask for the part that you need, or teach the general idea meanwhile |

## Note the version you read

You need this for the study note, and to notice changes. Other people may edit
the same files. A commit does not describe edits that nobody has committed, so
record a **fingerprint** of the text itself:

```bash
cksum < path/to/page.md
```

It prints a checksum and a size, never the text. It works without Git. Add the
short commit when there is one, because it lets you find the old text again. With
no command line, note the title and the exact question. For a blind item, follow
[the safe route](#read-without-spoiling-the-answer) instead.

Read a page again before quoting it in a later session.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
