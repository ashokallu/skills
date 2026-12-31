# Coaching data structures, algorithms and coding rounds

- **Use when:** sustained lessons or full reviews on data structures,
  algorithms or coding interviews.
- **Owns:** the route through a problem, the order of ideas, feedback on code, and
  the coding criteria.
- **Needs:** nothing else.
- **Gives:** a method the learner can explain, code, test and defend.
- **Not here:** [blind attempts](practice-and-mocks.md). Keep this page closed
  before and during them, for hints and while learners find their own
  method or fix.

The goal is a learner who can meet an **unfamiliar** problem and work it out
aloud. Memorised solutions fail when one detail changes, so teach how a solution
is found.

- [An idea, or a problem?](#an-idea-or-a-problem)
- [The route through one problem](#the-route-through-one-problem)
- [First lesson for someone who has never done this](#first-lesson-for-someone-who-has-never-done-this)
- [Which idea to teach next](#which-idea-to-teach-next)
- [Give feedback on code](#give-feedback-on-code)
- [When their mind goes blank](#when-their-mind-goes-blank)
- [When they are stuck](#when-they-are-stuck)
- [From easy to hard problems](#from-easy-to-hard-problems)
- [From lesson to interview](#from-lesson-to-interview)

## An idea, or a problem?

The same subject can need opposite help. It depends on who should do the
thinking.

- **They want to understand an idea:** "explain how two pointers work". Explain
  it by its name, with an example that arrives at its result and the reason it
  is right. Code and cost belong there when they help this learner. The route
  below does not apply.
- **They want to solve a problem:** "help me with this exercise on a sorted
  list". Use the route below, and leave the deciding steps to them.

One often follows the other. After an explanation, a problem with a new story
shows what they can now do. Offer it when they are building the skill. A curious
question can end with its answer.

## The route through one problem

Use this to see which part of finding a solution needs work. Skip, combine
or reorder steps based on what they can already do. One step may fill a
turn for a beginner. If they ask for a whole solution, give it in full.

| Step | Ask the learner to | It is shown when |
| --- | --- | --- |
| 1. Understand | Solve one tiny input by hand and say the rule | Their rule also covers an awkward input |
| 2. Brute force | Describe the simplest correct method, however slow | It would give the right answer every time |
| 3. Cost | Count its steps as the input grows | They can point to the loop or call that causes it |
| 4. Waste | Say what work is being repeated | They name the repeated question, not a technique |
| 5. Invariant | Finish: "After each step, I always know..." | The sentence is true at the start, after every step and at the end |
| 6. Dry run | Trace the state in a small table | The table matches the rule, including the last step |
| 7. Code | Write it themselves | It follows their own table |
| 8. Edge cases | Choose inputs that could break it | They say *which line* each input tests |
| 9. Final cost | Give time and extra memory, with the reason | They count work per item, not just loops |
| 10. Transfer | Solve a problem that looks different | They say what carried over and what did not |

An **invariant** states what must be true at a particular point each time
we reach it. Connect each fact to the values that represent it. Show why
it holds initially and which update preserves it. What makes progress?
Why does the invariant give the required answer when the algorithm stops?

**Start from brute force** when it helps them find or defend a better method. It
gives them something correct to say in an interview, and its waste points to the
improvement. If they already have a better method, test why it works and what it
costs. Go back to brute force if that shows a gap.

**While they are solving, keep the technique's name back** until they have found
the need for it. "Use a sliding window" does their thinking for them. "Which
part of this sum did you already know?" does not.

## First lesson for someone who has never done this

Start with a problem, not a chapter on notation. This is one route through a
first problem. Keep the reasoning that makes each step useful, and choose a
story and numbers of your own that fit this learner.

1. **Problem.** Lena works on support at a shop. A customer says two of their
   purchases add up to exactly 90. **Is there such a pair, yes or no?** They must
   be two different purchases, but they may cost the same.
2. **By hand.** Say they are `[20, 55, 40, 70]`. Most people compare each amount
   with every later one. That is a correct brute force: it misses no pair.
3. **Count.** With `n` amounts there are `n × (n − 1) / 2` possible pairs,
   counting each once. That's 6 for four amounts and 49,995,000 for ten
   thousand. A search can stop at the first match, here on its third check. With
   no match it checks every pair, so doubling a long list makes about four times
   the work. **O(n²)** promises less. It says that for long lists the work stays
   within some fixed multiple of `n²`.
4. **Waste.** Now count each pair when its *second* purchase arrives. No pair is
   lost, because one of its two purchases always comes second. Standing at 70, they
   look back through the earlier amounts for 20. What if they could ask "have I
   seen 20?" in one step?
5. **Rule.** Keep a set of the amounts already seen. For each amount, ask
   whether `90 − amount` is in the set, *then* add the amount.
6. **Invariant.** "Before I check an amount, the set holds the amount of every
   earlier purchase and nothing else."
7. **Catch.** `[45, 20]` must give no. Adding before checking pairs 45 with
   itself. `[45, 45]` must give yes, because those are two purchases.

If they want to find it themselves, leave the deciding steps to them.
For a lesson, explain how the method follows from the problem. See
[worked-coding.md](worked-coding.md#a-first-coding-lesson-over-three-short-days).

**Settle what the answer should be before choosing a method.** These are
different problems, and an interviewer often leaves the choice for the learner to
ask about:

| Return | What changes |
| --- | --- |
| Yes or no | A set of amounts is enough |
| The two amounts | The same set. You know both at the moment you find them |
| Their positions | Remember *where* each amount was: a map from amount to position |
| Every pair | Decide first whether `[45, 45, 45]` counts as one pair or three |

**Optional change.** Count pairs of distinct purchase positions. Count
each pair once, at its later position. Keep counts by amount. Add the
earlier count of `90 − amount` to the total, then increase the count of
`amount` by one. The three 45s contribute 0, 1 and 2. But `[20, 20, 70]`
contributes 0, 0 and 2. The second 20 needs a 70. The 70 finds both
20s, where a set would tell us only that 20 occurred. Listing the pairs
would require knowing the positions too.

A hash-based set, such as Python's `set`, answers "is it there?" in about the same
time however large it is, **on average**. Bad hashing can make it slow. Sets built
on sorted trees take `O(log n)`. Mention this when they first rely on it.

### When there are only 15 or 20 minutes

One problem can fill two or three short days. Each day needs a real result.

| Day | The learner does | Help |
| --- | --- | --- |
| 1 | Finds the pair by hand, counts the work, sees the waste, traces a set on four amounts | Shown, then guided |
| 2 | Writes the code, then tests `[45, 20]` and `[45, 45]` | Assisted: help only when asked |
| 3 | Solves a new story with nothing named | Independent |

Day 1 can end before any code. "You can find the pair in one pass by hand" is a
complete first lesson. If days pass in between, start with one recall question
and carry on.

**Before the first code,** ask which language they will use and whether they can
write a loop in it. If they can't, teach that small piece of syntax, or let them
write numbered steps in plain words first.

## Which idea to teach next

This order follows what depends on what. It is a teaching judgment, not a list
of what any company asks. Skip whatever the learner can already show. If their
guide has its own order, use that.

| Idea | The question that leads to it | Look-alike where it fails |
| --- | --- | --- |
| Counting steps, arrays, strings | How does the work grow when the input doubles? | Two loops in a row are not a loop inside a loop |
| Hash map and set | What exact thing do I keep searching for again? | "Anything up to 40?" is a range question. A hash set only answers "exactly 40?" |
| Two pointers | Which end can I rule out, and why safely? | For a target sum in an unsorted list, the sum at the ends alone generally can't rule out either end |
| Sliding window | What did I already know about the overlapping part? | A window that grows and shrinks to reach a sum: with negative numbers, growing can lower it. A fixed-size window still works |
| Prefix sums | Can I answer a range by subtracting two totals? | Values that change between queries |
| Binary search | What yes/no question splits everything into "no... yes"? | The answers alternate, so half cannot be ruled out |
| Stack | Which unfinished item must be resolved first? | First come, first served needs a queue |
| Linked list | Which pointer do I lose if I change this one first? | Jumping to the middle takes a walk, not one step |
| Recursion, trees | If my children gave me the right answer, what would I do? | The same subproblem returns, so the work multiplies |
| Graph search | How do I avoid visiting the same place twice? | BFS finds the fewest steps. When steps have different costs, that may not be the cheapest path |
| Heap | Do I need everything sorted, or only the next smallest? | Finding an arbitrary item in a heap is slow |
| Intervals and greedy | Which choice can never hurt later? | A counterexample breaks the choice. Always look for one |
| Backtracking | What choice do I make, and how do I undo it? | A partial choice cannot be ruled out early, so all are tried |
| Dynamic programming | Which smaller answers does this answer need? | Subproblems never repeat, so storing them saves nothing |

Choose practice for the gap. One problem might show why an idea helps.
Another can hide the same need behind a different story. To practise
choosing, mix in a look-alike without saying which is which. Check it
yourself. Does the method give a wrong answer, or just take too long?
Compare results or count operations against the limit.

**Later ideas.** Add these once the table above holds up in mixed practice, or
sooner if the learner's role or guide asks for them:

- **Topological order:** tasks that must wait for other tasks. It fails when they
  wait for each other in a circle.
- **Dijkstra's shortest path:** steps with different costs. It is not safe when
  a cost can be negative.
- **Union-find:** "are these two connected yet?" while links are being added. It
  does not handle links being removed.
- **Trie:** many words that share beginnings. For whole-word lookup, a set is
  simpler.
- **Monotonic stack:** the next larger item for every position. Each item enters
  and leaves once.
- **Amortised cost:** one append to a growing array is sometimes slow, but a long
  run of them averages out to a constant each.

**For dynamic programming**, repeated calls on a tiny input can show why
storing a result helps. Give one cell a precise meaning, such as
"`best[i]` is the most money from the first `i` jobs". Derive its starting
value and update from that meaning.

## Give feedback on code

For a full review trace every real problem and explain the repairs
directly, without turning them into questions.

**When coaching a repair**, work on one gap at a time.

1. Read exactly what they wrote. Do not judge the code you expected. When they
   describe a method in words, follow those words, even where you can guess what
   they meant.
2. Find the **first** problem that matters: the wrong rule, then the invariant,
   then a boundary, then language syntax, then style.
3. Give the smallest input that breaks it, not the corrected line. "Try
   `[45, 20]` with a target of 90. What does your code return, and why?"
4. Ask them to trace it. Let them repair it.
5. When it works, ask for the cost and one risk.

If they want the code fixed, explain the line and show a correct version. Record
that problem as studied, and try the same idea later with a different story.

- Supply incidental syntax if it leaves their chosen challenge intact.
- **Run their code only if they ask.** Read it and its tests first, then use a
  temporary folder outside the repository and remove it afterwards. If it does
  more than the exercise, see [labs-and-incidents.md](labs-and-incidents.md).
  Otherwise they run it, or you trace it together and call it a trace. "It looks
  right" is not "I ran it".
- **Passing tests are evidence, not proof.** Ask which input the tests miss.
- **A different correct method is correct.** Compare costs. Do not steer them to
  the guide's version. When they ask for another way, show one that spends
  something else, such as memory instead of time or sorting first, not the same
  loop written differently.

### Cost mistakes worth catching

- `x in list` inside a loop hides a second loop.
- In Python, `list.pop(0)` moves every other item. `collections.deque` removes
  the first item in one step.
- Python's `heapq` keeps the *smallest* item on top. To get the
  largest of some numbers, store their negatives.
- `[[0] * 3] * 2` makes one row and points to it twice. A change in one row shows
  in both.
- Slicing or joining strings in a loop copies them each time.
- Sorting first costs `O(n log n)`, even when the rest is one pass.
- Recursion uses memory for every open call. Python stops at about 1,000 open
  calls by default, so a long chain needs a loop.
- Two nested loops can still be `O(n)` when an inner pointer only ever moves
  forward. Count the total moves.

## When their mind goes blank

A learner can know every technique and still have nothing to say about a new
problem. They need a first move that does not depend on having an idea. Teach
these three:

1. **Find one allowed answer by hand,** on a tiny input. It needn't be the best.
   This also shows whether they understood what to return.
2. **Say the slowest method that is always right.**
3. **Name the work it repeats.**

For example, "the highest total of three days in a row" for `[4, 1, 7, 2, 6]`:

1. Days 1 to 3 give 4 + 1 + 7 = 12. That is allowed.
2. Add up every three days in a row, and keep the largest total.
3. Days 2 to 4 use the 1 and the 7 again.

The three moves give a correct method and a clue to a faster one. They do not
always lead to the best method. When they don't, use the hints below.

**Hand the moves over.** The first time, prompt each one. The next time, say only
"start with your three moves". After that, give the problem and wait, so the
learner starts them alone. Record who started: "you prompted" and "began alone"
are different evidence. In a blind attempt, never prompt them.

If they said that they freeze, answer that briefly, then begin the first
move. Do not guess why it happens. A conversation is in
[worked-coding.md](worked-coding.md#from-a-blank-mind-to-a-hard-problem).

## When they are stuck

This is for a learner who has started and cannot go on.

Ask what they have tried and where it stopped. Then use at most two hints before
explaining:

1. **Point at the waste:** "At step 5 you recomputed something from step 4.
   What was it?"
2. **Shrink it:** "Do it for three items. What would you write down to avoid
   looking back?"
3. **Explain** the missing idea on a *different* small example. Let them apply it
   to the original.

When study time is short, 15 minutes without any new idea is long enough. Being
stuck longer rarely teaches more. That limit is a default, so follow the
learner's preference.

## From easy to hard problems

A hard problem is often two smaller ideas joined, or a known method whose
condition no longer holds. More practice on easy problems does not teach either
one. Begin when the learner can use the ideas separately.

**Two ideas joined.** Ask which smaller question must be answered first. "The ten
most common words in a file" needs a count of each word, then only the largest
ten. Let the learner find both parts before anyone names a technique.

**A condition removed.** Take a problem they solved and change the fact that made
it work. This one can fill a week of short days:

| Step | The learner does | Evidence |
| --- | --- | --- |
| 1. Known case | Finds the highest total of three days in a row | Works alone. Negative days are fine, because the length is fixed |
| 2. New question | Finds the *shortest* run of days whose total is at least 3, in `[1, -1, 3]` | Writes the slow, correct version |
| 3. Break it | Follows a growing and shrinking window by hand | Sees it answer 3, when the third day alone is enough. Says which belief failed |
| 4. Derive | Decides which earlier totals can still win | Gives the reason for each one thrown away |
| 5. Build | Writes it, and compares it with the slow version on small lists | Working code, a reason, and the cost |
| 6. Transfer | Solves another problem on a later day, unlabelled | No help. This is the step that counts |

Do one step a day if time is short. Do not give steps 3 and 4 away: finding the
failure and the repair is the skill. The whole path is in
[worked-coding.md](worked-coding.md#from-a-blank-mind-to-a-hard-problem).

**Use the input size as a clue.** It tells the learner which costs are worth
trying. These are rough limits for about a second or two, and a fast language
allows more than Python does:

| Largest input | A cost that usually fits |
| --- | --- |
| About 20 | Trying every choice, `O(2ⁿ)` |
| A few hundred | Three nested loops, `O(n³)` |
| A few thousand | Every pair, `O(n²)`. In Python this may be too slow |
| 100,000 or more | Sorting, or one pass, `O(n log n)` or `O(n)` |

If the problem gives no size, the learner should ask. The size narrows the
choice. It does not say which method is right.

## From lesson to interview

A **coding round** usually asks for reasoning aloud as well as code. Formats
differ by company, level and role. Suggest the learner confirm theirs with the
recruiter: language, editor or whiteboard, number of problems, and whether code
must run.

Practise the talking as its own skill:

1. Restate the problem and ask what is unclear, including exactly what to return.
2. Give an example, including an awkward one.
3. Say the brute force and its cost.
4. Say what is wasted and what you will keep instead.
5. Agree on the approach, then write code while explaining it.
6. Trace one normal and one awkward input.
7. Give time and memory. Name what you would improve.

**Share out a 45-minute round** like this, unless the interviewer says
otherwise: 5 minutes to understand it and try an example, 10 to agree on a
method, 20 to write it, and 10 for tests, cost and follow-ups. If no better idea
has come after 15 minutes, write the slow method. Working code can be improved.

One progression, changing a single difficulty at a time, is below.
Start where their work shows a gap.

| Stage | What changes |
| --- | --- |
| Known idea, no clock | They write the code alone |
| Known idea, new story | The technique is not named |
| Mixed set | Several ideas, shuffled, with no labels |
| Clock | The interview's real length |
| Interviewer | You add one follow-up, such as "the input no longer fits in memory" |

For independent rounds, use [practice-and-mocks.md](practice-and-mocks.md).

### Criteria for a coding round

Use these for requested assessment, or to explain a result after a round.
A blind mock keeps the criteria that were set before it began.

Use the guide's rubric if it has one. If not, tell the learner that these are
yours. Mark each one met, partly met, not met, not shown or not reached, with
their words or lines as evidence. Do not add the marks up. The
[result words](debrief-and-scoring.md#score-and-debrief) are explained there.

| Criterion | Evidence |
| --- | --- |
| Understands the problem | Says what to return, and handles an awkward input |
| Correct method and reason | Says why it cannot miss an answer, not only that the example works |
| Working code | Follows their own method, and they wrote it |
| Checks it | Traces or runs a normal input and one likely to break it |
| Cost | Time and memory, tied to lines of the code |

Right code with a wrong reason meets "working code", not "correct method and
reason". If they gave no reason, mark that part not shown. A wrong claim is *not
met*: "one loop, so O(n)" for a loop that contains `x in list`.

**Check a cost against the code, not against the argument.** "Each item goes in
and out once, so it is O(n)" also needs each of those steps to be cheap. With
`list.pop(0)` it can be O(n²). If you have not seen the code, record the cost as
their claim.

**Count an idea as [kept](plan-and-recall.md#what-counts-as-learned)** when the
learner has solved two different unlabelled problems with it and no help, at
least one on a later day, and can say why the method is right. A list of solved
problems does not tell you that.

When choosing problems, prefer the learner's guide or site. Otherwise write your
own and work the answer out before you ask. Check it by brute force on a small
input. A wrong practice problem costs more than a missing one.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
