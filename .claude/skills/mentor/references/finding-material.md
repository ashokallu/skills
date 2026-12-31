# Finding and reading study material

- **Use when:** searching, following a course map, comparing editions or
  identifying the version of an ordinary lesson.
- **Owns:** search, choosing a page and versions.
- **Needs:** the [safe route](safe-reading.md) for protected items.
- **Gives:** the relevant source or a precise account of what was missing.
- **Not here:** clocks, hints and pausing. Those are in
  [practice-and-mocks.md](practice-and-mocks.md).

This page is safe to show before an attempt.

For protected material, follow [safe reading](safe-reading.md) first.
Exclude it even from counts and version checks below. If a map reveals
that a planned read may spoil an attempt, stop before that read.

## Find the page

These steps cover the learner's files. Search only when the question depends
on their material, such as a course, guide, notes or code. They need not give
a path. "What should I study here?" can be enough. For a standalone question,
leave their folder alone even when you need a public source.

Stop at the first step that gives you a page that fits.

1. **What the learner gave you:** pasted text, a file, a heading, a link you can
   open. For a blind item in a file, use [the safe route](safe-reading.md)
   before you open it.
2. **The repository's own route.** Start from its entry page, usually a README,
   index, table of contents or course map. Follow its links to the topic's own
   map.
   Use its order, prerequisites, times and "start here" advice. The author
   knows the material better than a search does.

   A map or topic README can hold answers too, or parts its author wants left
   until after the drills. Even its first lines can show one, so don't read it
   by line range. If it may hold either, run the question map with
   [`show=route`](../SKILL.md#before-opening-anything). That prints only links
   to lessons, with paths relative to the page. Follow the main README to the
   topic's README, then to the lesson. If you also need the map's times or
   advice, try `show=study` on it. A refusal there is no reason to ask for
   the whole map. If the script can't run or lists no lesson, ask for
   the lesson's path. Then read the lesson with `show=study` if it may hold
   checks.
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
     --exclude-dir=mentor . |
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

## Other kinds of source

| What is there | What to do |
| --- | --- |
| Notes with no questions | Teach them. If they want practice, mark your questions as additions |
| Exercises with tests | The learner writes the code. The tests are the check |
| Notebook, PDF, slides, diagram | Read it if you can. Otherwise ask for the smallest part you need |
| Code or engineering docs | Trace one real path through them as the lesson. Name the file for each fact. If a document and the code disagree, show both |
| Pasted extract | Teach just that. Do not invent the steps around it |
| A file you cannot open | Say which one. Ask for the part that you need, or teach the general idea meanwhile |

## Note the version you read

Use this only for ordinary material. For protected items follow
[safe reading](safe-reading.md) instead. Other people may edit the same
files without committing. For the study note, record a **fingerprint**
of the text itself.

```bash
cksum < path/to/page.md
```

It prints a checksum and a size, never the text. It works without Git. Add the
short commit when there is one, because it lets you find the old text again. With
no command line, note the title and section without claiming a match.

Read a page again before quoting it in a later session.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
