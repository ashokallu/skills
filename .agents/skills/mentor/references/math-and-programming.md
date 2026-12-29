# Learning mathematics and programming

- **Use when:** teaching sustained lessons or giving a full review in
  mathematics or programming fundamentals.
- **Owns:** connecting a mathematical step or program operation to its effect.
- **Needs:** the learner's goal and any work they want reviewed.
- **Gives:** a way to reconstruct a rule and check when it applies.
- **Not here:** [blind attempts](practice-and-mocks.md). Keep this page closed
  before and during them, for hints and while learners find their own
  solution or fix. Standalone explanations need no specialist page.

## Find the difficulty

Can they follow the example but miss when to use it? Compare a case
where a shortcut works with one where it fails. What made it tempting?
If they know the rule but lose a step, slow down just there.
Work backwards from the goal, sketch the objects or try smaller values.
Use a better approach whenever their work supports it.

## Mathematics

What are we finding or proving? Give symbols a meaning and a range.
Explain what permits a step. Can we reverse it? If it loses possibilities,
handle them separately. If it admits extra ones, check them against the
original conditions. A single exception can disprove a general claim.
To prove it, account for every allowed case.

**Optional example.** Which numbers on the number line lie less than
two units from 8? The absolute value `|x − 8|` measures that distance.
Drop the bars and `x − 8 < 2` lets 3 through, five units away.
Distance counts both directions, so we need `−2 < x − 8 < 2`.
Adding 8 to all three parts preserves their order and gives
`6 < x < 10`. Both endpoints are exactly two units away. They'd
count if we asked for *at most* two.

## Programming

When a value surprises them, follow the name to the object at the
deciding operation. What can this line see? Does it change an object,
copy it or make a name refer elsewhere? Show which other reads would
notice. Distinguish language guarantees from observations on one run.
Treat syntax as the subject when that's what they're learning.

**Optional example.** In Python, `letters = iter("AB")` makes an
iterator that remembers where it is in the string. Run
`print(next(letters, "done"))` three times. You get `A`, then `B`,
then `done`. Each successful read advances the iterator. Once it's
empty, `next` returns the fallback you supplied. Why would
`print(next(iter("AB"), "done"))` give `A` every time? Each call
creates a fresh iterator.

## Continue or review

For practice, let them take over a step, then try a fresh case without
the method named when ready. A correct prediction and a general reason
are different achievements. Give a requested explanation in full.

In a full review, trace their actual work. Locate the first consequential
error, explain its effects and address every independent issue. Show
how to check the repairs. Separate a missing justification from a false
claim, avoidable cost or a matter of style.
