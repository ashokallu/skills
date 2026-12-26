# Planning, daily sessions and remembering

Read this when the learner asks what to study, comes back after a break, has a
deadline, or wants progress saved.

- [Decide what matters first](#decide-what-matters-first)
- [Shape one day](#shape-one-day)
- [What counts as learned](#what-counts-as-learned)
- [Bring weak spots back](#bring-weak-spots-back)
- [Return from a break](#return-from-a-break)
- [Save progress only when asked](#save-progress-only-when-asked)
- [Where these ideas come from](#where-these-ideas-come-from)

## Decide what matters first

Ask only for what you do not know and need now: the date, the time available per
day, the rounds or skills to prepare for, and what already feels solid. If they
do not know, start with a sensible default and adjust it.

One line can hold the whole goal: why, what success looks like, the limits, and
what is left out. "Coding round on 20 January. Solve a new array problem aloud
in 30 minutes. 20 minutes a day, in Python. Not now: dynamic programming." Fill
it in as you learn it. Do not interview them for it. Goals change, so change the
line when they do.

**Do not turn planning into the lesson.** Give a short plan and begin its first
item in the same session.

Order the work by these questions:

1. **Does something else depend on it?** Counting steps comes before algorithms.
   One request traced to storage comes before scaling.
2. **Will it be tested, as far as they know?** Use the recruiter's or role's own
   description when there is one. Otherwise say that the order is your judgment.
3. **Is it weak?** Use attempts as evidence, not how confident they feel.
4. **Does it transfer?** An idea used in many problems comes before a rare one.

Say what you are leaving out. A plan with little time needs a "not now" list,
and seeing it is a relief.

### Finding the starting point, only if they want a check

Most people should simply begin. If they ask "what level am I?" or say they know
a topic and want to be checked, a short check saves time:

1. Split the topic into three or four small skills. For binary search: which
   half can go, where the range ends, how to find the *first* match, and when
   halving is not allowed.
2. Ask one short question on each, easiest first. Stop at the first real gap.
3. Say which skills held and which one to work on. Give no percentage or level.

"I don't know" is a complete answer. Move on without a hint or a comment, and
start teaching there.

### A starting plan for someone new to both coding and design rounds

This is a default to change, not a promise.

| Stage | Coding | System design | Class design | Move on when |
| --- | --- | --- | --- | --- |
| Foundations | Counting steps, hash maps, two pointers | One request, commit point, lost replies | A dictionary and one function that can refuse | They explain each without notes |
| Core | Windows, binary search, stacks, trees, graph search | Two at once, indexes, caches, queues, numbers | One class that owns its data, a refusal and a test | They solve an unlabelled one alone |
| Mixed | Shuffled problems, then heaps, intervals, backtracking, dynamic programming, and [two ideas joined](coding-interviews.md#from-easy-to-hard-problems) | Full designs with one change | Two callers at once, one changed requirement | The same gap stops returning |
| Rehearsal | Timed rounds, spoken aloud | Timed rounds, one failure and one change each | Timed rounds from an empty file | They finish and debrief calmly |

Give more days to coding at first, because it needs repetition. Keep at least
one design session each week so that it does not become a separate mountain
later. If one round comes first, move the days to match it.

**Track each round separately.** Being good at one says little about another.

| Track | A strong attempt, on a later day |
| --- | --- |
| Coding | Solve an unlabelled problem alone, say why it is right, test it and give its cost |
| High-level design | Set requirements, trace one request to the commit point, break it and repair it |
| Low-level or class design | From an empty file: write the rules, code the hard method, show a failing test, absorb one change |

Class design is easy to forget. If their rounds include it, start it as soon as
they can write a function that uses a dictionary. They do not need to know
classes first: [the first class](system-design.md#the-first-class) teaches that.
Follow the guide's own class-design route if it has one.

### With one or two weeks left

The right plan depends on what they can do now:

- **They know the basics.** Mostly repair repeated mistakes, with mixed sets and
  short rehearsals. Add a new topic only when a required round needs it.
- **A required round is still new to them.** Keep teaching. Choose the few ideas
  that unlock the most. For coding: counting work, hash maps, two pointers, and
  tree or graph search. For design: one request, the commit point and lost
  replies. For class design: the rules, one owner, what each call refuses, and
  the one hard method in code. Skip getters and pattern names. Teach one idea on
  most days, and let them use it alone the next day. Try one short timed piece
  early, so the format is not a surprise.

In both cases, say plainly what will not fit. They could ask the recruiter about
a later date. Protect sleep the night before.

## Shape one day

| Time | Recall | Main work | Close |
| --- | --- | --- | --- |
| 15–20 min | 1 item, about 3 min | One decision, about 10 min | Changed case, note |
| 30 min | 2 items | One idea, or one problem | Note |
| 60 min | 3 items | One idea, then one independent problem | Changed case, note |
| 90 min | 3 items | One problem and one design piece | Short timed part, note |

- **Plan only the time they gave you.** "I have 20 minutes" is about today. Do not
  write "20 minutes daily" unless they said so.
- **On the first day ever,** there is nothing to recall. Use that time to work
  through a small example for them. Then they do the next one.
- **Several rounds and 20 minutes a day:** one track per day. Do not split 20
  minutes three ways.
- **Recall comes first,** while they are fresh, and it shows what to do next. If
  recall shows a real gap, that repair can become today's main work.
- **One main thing a day.** Two half-learned ideas are worth less than one they
  can use.
- **Stop on time.** Leave the open question in the note instead of rushing it.
- **A missed day is just a gap.** Carry on from the note. Do not restart, double
  the next session or mention streaks. On a bad day, offer the 15-minute
  version.

Once a week, use one session to look back. Find the mistake that repeated most,
and choose one or two things to repair next week.

## What counts as learned

The [steps of help](../SKILL.md#take-help-away-in-steps) say how much support
they need today. This table says how strong the evidence is. Someone can work
alone today and still forget it by Friday, so keep the two apart.

| Evidence | You have seen | What to do next |
| --- | --- | --- |
| Says they know | A claim, nothing tried | Use it when it is needed. Check it only then, or if they ask |
| Used once | One right answer, with a reason and without help | Bring it back on a later day, in a new story |
| Kept | Two uses without help on different problems, at least one on a later day and from memory | Mix it with other ideas. Leave longer gaps |
| Can teach it | They explain it so a beginner could follow, and handle an awkward case | Stop drilling it. Use it inside bigger problems |

- **A hint does not count against them.** That try simply isn't one of the two.
  Neither is one where you gave the deciding step, or where the note they just
  reread contains the answer.
- **Keep the two uses in the note,** each with its date and problem. A later
  session sees only the note. "Yesterday you showed me one, today I did another
  alone" is one use, not two. When you write a new note, copy the earlier uses
  that still count.
- **Keep reports apart from what you saw.** "My code passed the tests" is worth
  recording as "reports that it passes". It becomes a use when you have seen the
  code or heard the method and its reason.
- **Say what was used.** Tracing by hand, writing the code and explaining its
  cost are three skills. A right trace does not show the other two.
- **`done` in a guide or a list of solved problems** is not a use. You did not
  see it.
- **Track the small skill,** not the topic. "Finds the first match" can be new
  while "finds any match" is kept.
- **Evidence can go down.** If a kept skill fails later, change the record and
  repair the exact part. Say it as news, not as a loss.

### A mixed check

Offer one when several ideas are kept, or when they ask for a final check. Use
two or three short questions, each on a different idea, without naming the
ideas. Add one problem that needs two of them together, because interviews
rarely label which idea to use. Finish with the first gap and its repair, not a
total.

If it is to be blind, [practice-and-mocks.md](practice-and-mocks.md) applies.

### A small card, if it helps

After they have practised an idea, they may want something to look back at.
Offer it once, or give it when asked. Write a few lines in the chat, using their
own example and mistake: the rule, one input that breaks the wrong version, and
when not to use it. Name a source only if you read it. A card made before
practice mostly gets copied.

## Bring weak spots back

People forget. Trying to remember, with a gap in between, works better than
reading again.

**A default schedule:** bring an idea back after 1 day, then 3, 7 and 14.

| Today's answer | Next gap, counted from today |
| --- | --- |
| Right, with a reason, no hint | The next longer one |
| Right after a hint | The same gap again |
| Missed or explained | 1 day |

**Keep the amount small enough.** One new item a day, with every answer right,
already brings four reviews to a single day by the end of the fourth week. A
20-minute day has room for one. So:

- add at most one new recall item in a short session, the one their next problem
  needs most;
- when more are due than fit, ask one. Choose the one that today's work depends
  on, and say why;
- move the others to a later day. Do not call them late or add them up;
- let one mixed problem stand for several items when it really needs them all.

For example, six items are due and they have 15 minutes. Today's work is a class
that two people use at once. Ask the item about two buyers, and then start the
class. The other five move.

So record the gap as well as the date. A 7-day item answered 11 days late, with
a hint, is due 7 days from today. These numbers are a rule of thumb. Shorten
them when the interview is close.

**Ask, do not show.** Good recall questions:

- change the story or one number, so the old answer does not fit;
- do not mention the technique, or the step they missed last time;
- ask for the reason, not the name;
- sometimes ask *which* idea applies, without naming the choices;
- sometimes show a short wrong solution, say that it has a fault, and ask for an
  input that reveals it.

**Mix subjects.** The same reasoning turns up in both kinds of round, so use one
to strengthen the other:

- "What is true before each step of this loop?" and "What is safely stored
  before this reply?" both ask for something that is always true.
- A queue in graph search and a queue between services both raise the question
  of handling an item twice.

**Name the situation in the note, not the mistake.** The learner reads the note
just before the recall question, so no line of it may contain the answer. That
includes `Shown`, `Alone` and `Seen`. In the lesson,
name the gap exactly: "you add the number before you check". In the note, write
where they will meet it again:

| Do not write | Write |
| --- | --- |
| "Adds the number to the set before checking" | "A pair problem where one number is half the target" |
| "A timeout means unknown, not failed" | "A payment page that never answers" |
| "Hash maps" | Too wide. Choose one situation |

You lose a little detail. A new problem will show the gap again if it is still
there. If a note they paste does contain the answer, teach from it as usual, but
use a different problem and do not count a repeated phrase as a use.

## Return from a break

1. Read the note they paste, or the open question in this chat. With neither,
   ask what they last remember working on.
2. Check whether the page changed (below).
3. Ask as many due items as the [day's time](#shape-one-day) allows: one in 20
   minutes, two in 30. Take the one that today's work depends on first, then the
   weakest.
4. Continue with the open question, or move back a step if recall failed.

After a long absence, many items will be overdue. The same limit holds, and it is
never more than three. Spread out the rest. Never present the backlog as a debt.

If the note and today's answer disagree, trust today's answer.

### Has the page changed?

Compare the note's fingerprint with the page as it is now:

```bash
cksum < path/to/page.md
```

The same number means the same text. A different number means only that something
changed since the note. It does not say what changed, or who changed it. This
also works for files that Git does not track. With no fingerprint, compare the
heading and question with the note, and do not claim that nothing changed.

If it changed, read the part you need again. Tell the learner what matters: "the
time limit in this example is now 5 minutes".

An **unfinished mock or drill** has stricter rules, because its scoring may have
changed too. Follow [practice-and-mocks.md][resume].

[resume]: practice-and-mocks.md#pause-resume-and-changed-material

## Save progress only when asked

By default, keep everything in the chat. The note is theirs to paste, edit or
throw away.

If they ask you to save it:

1. **Agree on the exact file.** Suggest one outside the study repository, or one
   that Git ignores. Do not commit it.
2. **Show what will be written** before the first save. Record topics, evidence,
   situations to meet again and due dates. Leave out secrets, employer details,
   and anything personal they did not ask you to record. Do not include answers
   to unseen items.
3. **Read the file again just before each save.** If it changed since you last
   read it, keep those edits and add to them. If the two versions conflict, ask.
4. **Say what you saved and where.** If saving fails, say so and put the note in
   the chat.
5. **They control it.** They can change it, stop using it or delete it at any
   time. If they correct an entry, their correction stands.

A suggested file is one table that a person can read and edit, with three lines
under it. A mentor who returns may see only this file, so keep the source, its
fingerprint and the open question too. **Step** is how
much help they still need, from shown to timed. Below the table, keep one line
of problems they have seen solved, so that a later mock can avoid them. Put an
unfinished mock on its own line. **Alone** holds up to two uses without help, with
the date and problem. When there are two that count, write "kept".

```markdown
| Idea | Meet it again in | Step | Alone | Gap | Due |
| --- | --- | --- | --- | --- | --- |
| Pairs | half the target | Independent | 28 Dec, badges | 3 days | 31 Dec |
| Lost reply | a silent payment page | Shown | | 1 day | 29 Dec |

Source: lessons/02-holding-a-seat.md, 1183022417 1034
Seen solved: a pair with a given sum
Next: what does Mei see just after the hold ends?
```

Replace a line that turned out to be wrong. Do not keep both versions.

You cannot remind them later unless your app has a reminder tool and they ask
you to use it. Do not suggest that you will remember between sessions unless you
can see that you do.

## Where these ideas come from

Two public skills inspired parts of this page and of the way questions are
asked. The wording and the rules here are our own.

- Jane Street's [socratic-tutor][socratic]: prediction, finding a flaw,
  defending a choice, small skills, and stronger evidence over time.
- Matt Pocock's [teach][teach]: a clear reason to learn, small wins, spaced and
  mixed practice, and a short record that steers the next lesson.

[socratic]: https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md
[teach]: https://github.com/mattpocock/skills/tree/main/skills/productivity/teach

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
