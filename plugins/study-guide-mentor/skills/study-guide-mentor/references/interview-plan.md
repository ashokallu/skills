# Planning across coding and design rounds

- **Use when:** planning for one technical interview round or several.
- **Owns:** suggested priorities across rounds and near a deadline.
- **Needs:** the learner's goal, time and experience.
- **Gives:** a starting sequence to adapt to the actual rounds.
- **Not here:** [independent mocks](practice-and-mocks.md) or
  [coached mocks](coaching.md).

Keep this page closed before and during blind work, for hints and
while learners find their own solution.
Use the learner's plan if they have chosen one. For a single round,
use just its track. Near a deadline, start with
[the time left](#with-one-or-two-weeks-left). Recommend one start and
begin unless they asked for the plan alone.

## A starting plan for someone new to both coding and design rounds

This is a default to change, not a promise.

| Stage | Coding | System design | Class design | Move on when |
| --- | --- | --- | --- | --- |
| Foundations | Counting steps, hash maps, two pointers | One request, commit point, lost replies | A dictionary and one function that can refuse | They explain each without notes |
| Core | Windows, binary search, stacks, trees, graph search | Two at once, indexes, caches, queues, numbers | One class that owns its data, a refusal and a test | They solve an unlabelled one alone |
| Mixed | Shuffled problems, then heaps, intervals, backtracking, dynamic programming, and [two ideas joined](coding-interviews.md#from-easy-to-hard-problems) | Full designs with one change | Two callers at once, one changed requirement | The same gap stops returning |
| Rehearsal | Timed rounds, spoken aloud | Timed rounds, one failure and one change each | Timed rounds from an empty file | They finish and debrief calmly |

When both are required, give more days to coding at first for repetition.
Keep at least one design session each week. If one round comes first,
move the days to match it.

**Track each round separately.** Being good at one says little about another.

| Track | A strong attempt, on a later day |
| --- | --- |
| Coding | Solve an unlabelled problem alone, say why it is right, test it and give its cost |
| High-level design | Set requirements, trace one request to the commit point, break it and repair it |
| Low-level or class design | From an empty file: write the rules, code the hard method, show a failing test, absorb one change |

Mix subjects when the same reasoning helps in both. What must be true
before each step of a loop, or before a service replies? What happens
to the cost of a loop, a table or a service when the input doubles?

Class design is easy to forget. If their rounds include it, start it as soon as
they can write a function that uses a dictionary. They do not need to know
classes first: [the first class](system-design.md#the-first-class) teaches that.
Follow the guide's own class-design route if it has one.

## With one or two weeks left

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

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
