# Finding and reading study material

Read this when the right page is not obvious, or when a page mixes questions
with answers.

## Find the page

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

   **Count first. Do not list names.** A filename such as `slow-provider.md` can
   spoil a drill, and the learner may see your search. This prints only a count
   for each folder, never a filename:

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

4. **No page found.** Say what you searched, where, and what you left out.
   Then offer the nearest page you did find, or teach it yourself and say it is
   your own lesson.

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
lesson does not need it. Raw files show the answers that a rendered page hides,
and you cannot check what your app shows the learner. So until the attempt is
over, **this script is your only way into the file.**

**Get the positions first, not the words.** Headings, fold labels and table rows
can contain the answer. The script `scripts/question_map.awk`, in this skill's
folder, prints only line numbers, kinds and plain names such as "Drill A":

```bash
awk -f <skill>/scripts/question_map.awk path/to/page.md
```

For example, `7: heading (Drill A)` means that `show=drill:7` prints its opening.
Then let the same script print the text. It prints a whole part or nothing. It
refuses when an answer, a later stage or missing setup may be involved:

| You want | Add |
| --- | --- |
| The question that starts at line 29 | `-v show=29` before `-f` |
| The opening of a page made for one drill | `-v show=opening` before `-f` |
| The opening of the drill under the heading at line 18 | `-v show=drill:18` before `-f` |
| The change or follow-up at line 24, **only when it is due** | `-v show=later:24` before `-f` |

- **Do not read around it.** `UNSAFE` means that a question and an answer may
  share those lines. Do not open them another way.
- **Tables:** it shows only the first cell of a row, and only when that column is
  headed as questions. The other cells often hold the answers.
- **Openings:** it stops before the next drill, answer or change, and names the
  kind of line it stopped at. It never prints a title. It refuses when a link, a
  table, an unlabelled fold or a smaller section may belong to the drill. Use it
  only on a drill. A lesson can explain the answer in plain text. On a page with
  several drills, use `drill:` with the right heading's line.
- **`question needs setup`:** the question depends on text, code or a table above
  it. Use `drill:` with the line of the heading above it, which prints both.
- **`[text above it ... is not shown]`:** the question has its own label, but more
  text comes first. If that may be needed, ask the learner to read from the
  heading down to the question.
- **`later part`:** a change, a second stage or a fold with a follow-up. Leave it
  until its moment. For example, the map says `14: later part`. The learner
  answers the opening and says "next". Now use `later:14`. It prints the change
  and stops before the answer. If it refuses, the learner opens that part and
  reads it to you.
- **Answers have no mode.** The script never prints them. When the attempt is
  over, or the learner asks for the answer, open only its lines: from its line in
  the map to the next heading. Other drills on the page then stay fresh.
- **What it can miss:** an answer or a new stage in plain words with no label. A
  comment inside code can also give a fault away. If the page does not clearly
  separate its parts, do not use it for a blind item.
- **It refuses, or you cannot run it:** do not ask half a question. Ask the
  learner to paste the question alone, choose another item, or offer coached
  practice.
- **A fold is not always an answer.** Some hold the next question, evidence or a
  change. Open one at a time, in page order.
- **You opened more than the opening?** Count everything you opened as seen. A
  warning does not make the attempt blind again. Offer an item from another page,
  one you write, or coached practice.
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
| Only code or engineering docs | Say so. Trace one real path through the code as the lesson |
| Pasted extract | Teach just that. Do not invent the steps around it |
| No files, or no file access | Teach from the chat, or from first principles |

## Note the version you read

You need this for the study note, and to notice changes. Other people may edit
the same files. A commit does not describe edits that nobody has committed, so
record a **fingerprint** of the text itself:

```bash
cksum < path/to/page.md
```

It prints a checksum and a size, never the text. It works without Git. Add the
short commit when there is one, because it lets you find the old text again. With
no command line, note the title and the exact question.

Read a page again before quoting it in a later session.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
