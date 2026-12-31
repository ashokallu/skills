# Worked coding conversations

- **Use when:** you are unsure how to pace coaching in coding over several turns
  or days. Read only the section that fits.
- **Owns:** examples of judgment, with checked numbers and code. It adds no rules.
- **Needs:** nothing.
- **Gives:** an idea of what to decide next, for your own lesson.
- **Not here:** text to repeat. Teach in your own voice, with your own example.

Keep this page closed before and during a blind attempt. All people and
conversations here are invented. The notes after each one say what the mentor
decided and why.

- [A first coding lesson, over three short
  days](#a-first-coding-lesson-over-three-short-days)
- [From a blank mind to a hard problem](#from-a-blank-mind-to-a-hard-problem)
- [A week when the evidence keeps
  changing](#a-week-when-the-evidence-keeps-changing)
- [Short feedback on code](#short-feedback-on-code)
- [Shortest paths, and a case that fails](#shortest-paths-and-a-case-that-fails)

## A first coding lesson, over three short days

### Day 1: shown, then guided

> **Learner:** I've never done DSA and I only get about 20 minutes a day. Where
> do I start?
>
> **Mentor:** With one problem. Tell me when your time is nearly up.
>
> Lena works on support at a shop. A customer says two of their purchases add up
> to exactly 90. The amounts are `[20, 55, 40, 70]`. Is there such a pair, yes
> or no? It must be two different purchases, but they may cost the same.
>
> I'll start, by hand. I take 20 and add it to each later amount: 75, 60, 90.
> The last one works.
>
> Suppose it hadn't. How would you carry on, so that you can't miss a pair?
>
> **Learner:** Take 55 and add it to 40 and 70. Then 40 with 70.
>
> **Mentor:** Yes. That checks every pair once, so it can't miss one. It is
> called the **brute force** solution. It gives you a correct answer to improve.
>
> Our search stopped at the third check. If no pair worked, it would check all
> 3 + 2 + 1 = 6 possible pairs. How many would that be for 8 amounts?
>
> **Learner:** Double, so 12?
>
> **Mentor:** The list doubles, but the pairs grow faster. The first amount now
> has 7 partners, the next has 6, and so on: 7+6+5+4+3+2+1 = 28. When
> no pair works, doubling a long list means about four times the checks. If n is
> the number of amounts, we call this work **O(n²)**. That promises only that for
> long lists the work stays within some fixed multiple of n × n.
>
> So let's save some work. Count each pair when its *second* purchase arrives. No
> pair is lost, because one of the two always comes second. When Lena reaches 70,
> which one amount does she need to have seen already?
>
> **Learner:** 20.
>
> **Mentor:** Right, and looking back through the list for it is the slow part.
> A **hash set**, which Python calls a `set`, can answer "is 20 in here?" in about
> one step on average. Look first and add after, so that no purchase makes a pair
> with itself. I'll do two rows. You do the other two.
>
> | Amount | Set before | Needs | There? |
> | --- | --- | --- | --- |
> | 20 | empty | 70 | No. Add 20 |
> | 55 | 20 | 35 | No. Add 55 |
> | 40 | ? | ? | ? |
> | 70 | ? | ? | ? |
>
> **Learner:** 40: the set has 20 and 55, needs 50, no, add 40. 70: the set has
> 20, 55, 40, needs 20, yes! And that's my time.
>
> **Mentor:** You found the pair in one pass. That is a complete first lesson.
>
> ```text
> Study note, 26 Dec 2026
> Goal:    coding interviews, starting from zero
> Shown:   two amounts that make a total, by hand, two ways (guided)
> Alone:   nothing yet
> Recall:  the work when a list gets longer, gap 1 day, due 27 Dec
> Seen:    two amounts that add up to a target
> Next:    a new list by hand, then in Python
> ```

### Day 2: assisted, after a missed day

> **Learner:** *(28 Dec, pastes the note)* I missed yesterday.
>
> **Mentor:** That's fine, we carry on. First, the item that is due. Five guests
> each shake hands once with every other guest. Then five more arrive, and all
> ten do the same. How many handshakes is that, before and after?
>
> **Learner:** Five guests with 4 each is 20, but that counts each one twice, so
> 10. Ten guests with 9 each is 90, so 45. More than four times as many!
>
> **Mentor:** Yes. Why about four times, and not two?
>
> **Learner:** There are twice as many guests, and each one has about twice as
> many hands to shake.
>
> **Mentor:** Right, and you found that without help. The bigger the group, the
> closer it gets to four times. Now a warm-up for the code. You have seen this
> problem solved, so only the amounts are new: `[35, 60, 30, 10]`, total 45. Is
> there a pair? Work by hand, the fastest way you know.
>
> **Learner:** 35 needs 10, not there. 60 is too big. 30 needs 15, no. 10 needs
> 35, and I've seen it. Yes.
>
> **Mentor:** Correct, and without help. It was a familiar problem, so the note
> will call it rehearsed. Now write it in Python. You lead. Ask me if you want
> help.
>
> **Learner:**
>
> ```python
> def has_pair(amounts, target):
>     seen = set()
>     for amount in amounts:
>         seen.add(amount)
>         if target - amount in seen:
>             return True
>     return False
> ```
>
> **Mentor:** You ask the right question: `target - amount in seen`. Run it by
> hand on `[45, 20]` with a target of 90. What does `seen` hold at the first
> `if`?
>
> **Learner:** Just 45. 90 − 45 is 45, so it says True. But there's only one 45!
>
> **Mentor:** You found it yourself. What should the set hold at that moment?
>
> **Learner:** Only the ones before it. So check first, then add.
>
> **Mentor:** Yes. "Before I check, the set holds every earlier amount and nothing
> else." A statement that stays true at every step is an **invariant**. It is the
> reason your code is right.
>
> Now use it. What should `[45, 45]` give, and what does your new code do?
>
> **Learner:** Yes, because they're two purchases. At the second 45, the first
> one is already in the set. It works.
>
> **Mentor:** It does, and the same sentence explained both cases. Tomorrow you
> get a problem that you have not seen.
>
> ```text
> Study note, 28 Dec 2026
> Goal:    coding interviews, starting from zero
> Shown:   two amounts that make a total, by hand (rehearsed)
>          the same in Python (with one hint)
> Alone:   the work when a group gets bigger (28 Dec)
> Recall:  the work when a group gets bigger, gap 3 days, due 31 Dec
>          a new question about one list of numbers, gap 1 day, due 29 Dec
> Seen:    two amounts that add up to a target; handshakes between guests
> Next:    a problem with a new story
> ```

### Day 3: independent

> **Mentor:** The new problem is also the item that is due today. A baker writes
> down the oven's temperature every few minutes. Do any two readings *differ* by
> exactly 30 degrees? Start alone.
>
> **Learner:** That's like the purchases. I go through once, but I check whether
> `reading - 30` is in `seen`, then add.
>
> **Mentor:** You put the check first this time. That works for `[20, 50]`. Try
> `[50, 20]`.
>
> **Learner:** At 20 I look for −10. I miss it. I need to check `reading + 30`
> too.
>
> **Mentor:** Right. The larger reading can come first or second, and both count.
> One check looks back for only one of those two orders.
>
> ```text
> Study note, 29 Dec 2026
> Goal:    coding interviews, starting from zero
> Shown:   two readings a fixed distance apart (with one hint)
> Alone:   the work when a group gets bigger (28 Dec)
> Recall:  the work when a group gets bigger, gap 3 days, due 31 Dec
>          a new question about one list of numbers, gap 1 day, due 30 Dec
> Seen:    pairs with a sum; pairs with a difference; handshakes between guests
> Next:    a new problem on a list that is already sorted
> ```

**What the mentor decided.** Help went away in steps: rows shown, then code with
help on request, then a problem alone. Each day ended with something the learner
could do. The mentor gave inputs that break the code, not corrected lines. The
missed day changed nothing.

The two results from 28 December are not the same kind of evidence. The
handshakes were a new problem, and nobody said that it was about pairs. "More
than four times" went under `Alone`, but only after the learner gave the reason.
The purchases were the old problem with new amounts. Solving it showed that the
learner can carry out the method, so it is `rehearsed`. The third note copies the
one unaided use, so a later mentor can count a second one. The hint on 29
December kept that item's gap at one day.

Each note names what to meet again, such as "the work when a group gets bigger".
It does not say what the learner found out about it.

## From a blank mind to a hard problem

One problem, over several short days. The learner knows loops and has used a
sliding window once.

### First day: three moves that need no idea yet

> **Learner:** I've read this twice and my mind is blank. "A shop's takings per
> day are `[1, -1, 3]`. Refunds can make a day negative. A run is one or more
> days in a row. How short can a run be, if its total must be at least 3?"
> Don't solve it. Help me get going.
>
> **Mentor:** Then let's start without looking for the clever idea. Write down
> any run that is allowed, by hand. It needn't be the best one.
>
> **Learner:** All three days. 1 − 1 + 3 = 3. So length 3.
>
> **Mentor:** That is one allowed answer. Next, describe the slowest method that
> can't miss a better one.
>
> **Learner:** Try every first day with every last day, and add up what's
> between. Oh, the third day alone is 3. So length 1.
>
> **Mentor:** Correct, and slow is fine. What do you add up more than once?
>
> **Learner:** For the first day I do 1, then 1 − 1, then 1 − 1 + 3. I keep
> going back to the beginning.
>
> **Mentor:** So keep one running total for each first day. Write that version
> in Python, and we stop there today.
>
> You began with nothing and used three moves: **one allowed answer, the slow
> method, the repeated work**. Next time, start with them yourself. I'll wait.

### Second day: the learner breaks their own shortcut

> **Learner:** I did the three moves. For the repeated work I'd use a sliding
> window: grow it until the total is 3 or more, then shrink it while it's still
> at least 3.
>
> **Mentor:** You started alone this time. Follow your window on `[1, -1, 3]`.
>
> **Learner:** 1, 0, 3. That's length 3. Drop the 1 and the total is 2, so I
> stop. I'd answer 3. But it's 1!
>
> **Mentor:** Which belief about dropping a day let you stop there?
>
> **Learner:** That the total gets smaller. But dropping the −1 makes it bigger.
>
> **Mentor:** Yes. With only positive days, your window is right. "3 or more"
> matters there: takings of `[4]` jump past 3 and still count. With refunds, the
> window can stop too early.

### Third day: which earlier totals can still win?

> **Mentor:** Here is the total before the first day, and after each day:
> 0, 1, 0, 3. How do you get the third day's takings from those?
>
> **Learner:** 3 − 0. The total after it, minus the total just before it.
>
> **Mentor:** That works for any run. These are called **prefix totals**. The
> total is now 3, so you need an earlier total of 0 or less. There are two
> zeros. Which one would you keep, and could the other ever win later?
>
> **Learner:** The later one, because the run is shorter. The first zero can't
> win later either: the second one gives the same total with fewer days. So I
> can throw the first away.
>
> **Mentor:** And the 1, after the first day?
>
> **Learner:** It's earlier *and* bigger than the second zero. Worse both ways.
>
> **Mentor:** So a new total removes every kept total that is as big or bigger.
> The smallest one left is always at the front. Once the front has given you a
> run that reaches the target, do you still need it?
>
> **Learner:** No. Any later last day makes a longer run from the same place.
>
> **Mentor:** Now one with more than one possible start: `[2, 1, 4]`, target 5.
> The kept totals are 0, 2 and 3 when the total becomes 7. What do you do?
>
> **Learner:** 7 − 0 is 7, so all three days work. I remember 3 and remove the 0.
> The front is now 2, and 7 − 2 is 5, so the last two days work. Length 2. Then
> 7 − 3 is only 4, so I stop. The answer is 2.
>
> **Mentor:** Yes. You kept checking the front until it failed. One check would
> have answered 3.

### After that: code, proof, and a different problem

On the fourth day the learner writes it alone. They compare it with their slow
version on many short lists, because the slow one is easy to trust. They explain
the cost: each total is added once and removed at most once, so the time is
O(n). That is true only if each removal is cheap. Removing the first item of a
Python list, with `pop(0)`, moves every item after it. A `deque` avoids that. The
kept totals can also use O(n) memory.

An interviewer's follow-up comes next: "What if there are no refunds?" The
ordinary window is then simpler and needs no list of totals.

This problem is now studied. A few days later, the mentor gives a problem with
another story and no technique named. Only that attempt can show that the learner
starts, chooses, codes and defends a method without help.

**Optional: a correct version,** for checking the learner's code. It needs a
target above 0.

```python
from collections import deque


def shortest_run(days, target):
    kept = deque([(0, 0)])  # (total so far, number of days in it)
    total, best = 0, None
    for count, amount in enumerate(days, start=1):
        total += amount
        while kept and total - kept[0][0] >= target:
            length = count - kept.popleft()[1]
            best = length if best is None else min(best, length)
        while kept and kept[-1][0] >= total:
            kept.pop()
        kept.append((total, count))
    return best
```

**What the mentor decided.** On the first day the mentor supplied the three
moves. On the second, the learner reported using them independently.
The problem supplied the input. The mentor asked for the trace. The learner
spotted the failure and explained why the shortcut broke. Finding a new
counterexample unaided remains untested.

## A week when the evidence keeps changing

The goal line is "coding round in three weeks, 20 minutes a day, Python".

### Monday: a claim, then a check

> **Learner:** I know binary search. Check me quickly?
>
> **Mentor:** Two short ones. `[3, 8, 12, 20, 31]`, find 20. Which positions do
> you look at?
>
> **Learner:** The middle is 12, too small, so I drop the left half. Then 20.
>
> **Mentor:** Yes, and you said why the left half can go. Now find the position
> of the *first* 12 in `[3, 12, 12, 12, 20]`.
>
> **Learner:** The middle is 12, so position 2. Found it. Oh no, the first one is
> at position 1. So I don't know binary search.
>
> **Mentor:** You know one part of it: finding *a* match. Finding the *first*
> match is a separate skill. When the middle is 12, an earlier 12 may be on its
> left. So keep the middle as a possible answer, and keep searching left.

### Tuesday: find the fault, then defend

> **Mentor:** I wrote this, and it has a fault. It should return the first
> position whose value is at least `target`. Which short input shows the fault?
>
> ```python
> def first_at_least(numbers, target):
>     low, high = 0, len(numbers)
>     while low < high:
>         middle = (low + high) // 2
>         if numbers[middle] >= target:
>             high = middle - 1
>         else:
>             low = middle + 1
>     return low
> ```
>
> **Learner:** `[1, 3]` with 3. The middle is position 1, and that's the answer.
> But `middle - 1` throws it away, so it returns 0. It should be
> `high = middle`.
>
> **Mentor:** Right, and it is yesterday's idea: keep the possible answer. Now
> an interviewer says, "Most people write `low <= high`." Would you change
> yours?
>
> **Learner:** No... if both are the same position and the value is big enough,
> `high = middle` changes nothing. It would run for ever.
>
> **Mentor:** Your version survives, for exactly that reason.

### Friday: a new story, with nothing named

> **Mentor:** A test tells you whether a number of servers can carry yesterday's
> traffic. It takes five minutes. You may use 1 to 1,000 servers, and 1,000 is
> enough. How do you find the smallest number that is enough?
>
> **Learner:** Try 500. If it's enough, keep it and look lower. If not, go
> higher. It's the first yes.
>
> **Mentor:** You did that alone, three days later. What must be true for it to
> work?
>
> **Learner:** If some number is enough, any bigger number is too.
>
> **Mentor:** Now a changed case. Forget that 1,000 is enough. Every server opens
> connections to one database, and above 800 servers it refuses them. So any
> number above 800 fails the test.
>
> **Learner:** Then it goes no, yes, no. A "no" doesn't tell me which way to go.
> I could search only up to 800.
>
> **Mentor:** Yes, if you know that 800 works.

### The next Monday: the goal moves

> **Learner:** The recruiter says class design comes first now, next week.
>
> **Mentor:** Then class design becomes the main work today. First, three minutes
> of recall. An alarm log is sorted by time. How many entries came at 08:00 or
> later? You may not read them all.
>
> **Learner:** If the middle is at or after 08:00, keep it and look left. If
> not, go right. That gives the first one. If it's at position `p`, counting from
> 0, then `len(log) - p` entries count, and that includes the first one itself.
>
> **Mentor:** That is the second time alone, and I didn't say what to look for.
> Now explain it to a colleague who stops at the first match they see.
>
> **Learner:** An earlier entry may match too, so a match is only the best so
> far. And if nothing matches, you end at the length of the list, so check that
> before you read it.
>
> **Mentor:** A beginner could follow that, and you caught the empty result. We
> can stop drilling this.
>
> Now combine it with a class. `DoseLog` records a dose for a patient at a
> minute, always in time order. `dose_at(patient, minute)` returns the latest
> dose given by then. What does it store, and how does it answer?
>
> **Learner:** A map from patient to a list of times and doses. Then
> `first_at_least` on the times.
>
> **Mentor:** The map is right. Doses were given at minutes 10 and 30. What does
> your search return for minute 20?
>
> **Learner:** The one at 30. That hasn't happened yet! I need the one before.
> And for minute 30, the one at 30 itself.
>
> **Mentor:** So the last one *at or before*. That is the next small skill.

What the record said after each day:

| Day | Finds any match | Finds the first match | Next task, and why |
| --- | --- | --- | --- |
| Monday | Used once | Missed, explained | Repair only the first match. The rest held |
| Tuesday | Used once | After a faulty example, so not counted | New story later in the week, unlabelled |
| Friday | Used once | Used once | Bring it back once more, mixed with other work |
| Next Monday | Used once | Kept, and can teach it | "Last at or before", inside class design |

**What the mentor decided.** The claim "I know it" was partly right, so only the
missing part was taught. The learner's own verdict, "I don't know binary
search", was corrected too. Tuesday's success followed a faulty example, so it
did not count as unaided. When the goal moved, the main work moved the same day.
The combined problem showed a gap that separate questions had not.

## Short feedback on code

The learner has ten minutes
and pastes code that merges overlapping meetings:

```python
def merge(meetings):
    merged = []
    for start, end in sorted(meetings):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = end
        else:
            merged.append([start, end])
    return merged
```

A weak reply says: "Great job! This is a solid solution. Here are some thoughts.
Consider naming, type hints, empty input, tests, comments and complexity. You
may also want to double-check how you update the end. Overall, really nice
work!" The one real bug is hidden in the middle, and nothing shows that it is
real.

> **Mentor:** Sorting by start is right. It means that only the *last* merged
> meeting can overlap the next one, so one comparison is enough. The first break
> is `merged[-1][1] = end`. Trace `[1, 10]`, `[2, 3]`, `[9, 12]`. What is the
> last end after the second meeting?
>
> **Learner:** 3. It should stay 10! So I keep the larger one.
>
> **Mentor:** Yes. Run those three again after the change. You should get
> `[[1, 12]]`.
>
> **Learner:** I do. I've got more time now. Tell me everything else you saw.
>
> **Mentor:** Nothing else is broken. Two things an interviewer may ask:
>
> 1. **Do meetings that only touch count as overlapping?** Your `<=` joins
>    `[1, 3]` and `[3, 5]`. Say that aloud as your choice.
> 2. **What does it cost?** O(n log n), because of the sort. The loop is O(n).

**What the mentor decided.** With ten minutes, one bug and one input were worth
more than six comments. When the learner asked for everything, they got it, with
the headline first.

## Shortest paths, and a case that fails

This learner asked to understand, and wanted it funny. This mentor answered in
its own way. Another would sound different, and nothing here needs a story. The
useful parts are an example followed to its end, the reason beside it, and a
counterexample that really fails.

> **Learner:** Explain me Dijkstra's algorithm, but funny, so I actually get it.
>
> **Mentor:** Arjun is late for a wedding. Missing the vows is fine. Missing the
> biryani is not. He wants the fastest route from Home. His one-way roads, in
> minutes:
>
> ```text
> Home -> Aunty's Lane: 1
> Home -> Mall Road: 4
> Aunty's Lane -> Mall Road: 2
> Aunty's Lane -> Wedding: 10
> Mall Road -> Wedding: 5
> ```
>
> Aunty's own road to the wedding is slow because she walks along and asks about
> his salary.
>
> Arjun could take as few roads as possible. A route with two roads costs
> 9 minutes through Mall Road, or 11 through Aunty's Lane. He can do better. He
> keeps a board of the best times *so far*, each with the stop just before it. He
> repeats one step: **lock** the open place with the smallest time from Home, then
> see whether its roads improve the others. Locked means final.
>
> He locks Home at 0. The board says Aunty's Lane 1, Mall Road 4.
>
> He locks Aunty's Lane at 1. From there, Mall Road takes 1 + 2 = 3, which beats
> 4. The wedding takes 1 + 10 = 11, salary interview included.
>
> | Place | Best so far | Coming from | State |
> | --- | --- | --- | --- |
> | Home | 0 | start | locked |
> | Aunty's Lane | 1 | Home | locked |
> | Mall Road | 3 | Aunty's Lane | open |
> | Wedding | 11 | Aunty's Lane | open |
>
> Mall Road is next. But could some clever detour get there sooner? Every
> route leaves the locked places at some point and steps onto an open one. The
> locked times are final, and he has already tried every road out of those
> places. So reaching that first open place takes at least its time on the board,
> and the smallest open time is 3. The rest of the detour can't give minutes
> back. So the lock is safe, as long as **no road takes less than zero minutes**.
>
> So he locks Mall Road at 3. The wedding's 11 was never locked, so it can still
> drop. From Mall Road it takes 3 + 5 = 8, which beats 11. He writes "from Mall
> Road" beside it. He locks Wedding at 8.
>
> He follows those notes backwards from the wedding, and his route is
> Home → Aunty's Lane → Mall Road → Wedding. He greets Aunty and escapes before
> the salary question. "Lock the nearest open place, update, repeat" is
> **Dijkstra's algorithm**. The first price on the board is often a bad one. It
> gets crossed out until the place is locked.
>
> If you feel like playing with it: tomorrow the road from Aunty's Lane to Mall
> Road is closed. Which way does he go?
>
> **Learner:** Haha ok. So when does it break?
>
> **Mentor:** When a road gives something back. Minutes can't, but money can. These
> are fares in rupees, and one bus pays *him* to ride:
>
> ```text
> Home -> Aunty's Lane: 2
> Home -> Mall Road: 5
> Mall Road -> Aunty's Lane: -4
> ```
>
> He locks Home at 0, then Aunty's Lane at 2, the smallest. Then he locks Mall
> Road at 5 and finds the bus: 5 - 4 = 1. The method already answered 2, and the
> true cheapest is 1. Aunty wins again.
>
> A negative fare doesn't always do damage. If the bus pays him 3 instead, the
> detour costs 5 - 3 = 2. That's a tie, so the locked answer is right, but by
> luck. When costs can be negative, use a method that doesn't lock early, such as
> **Bellman-Ford**.

**What the mentor decided.** The learner asked to understand, so the first reply
went all the way. They saw two estimates get better, 4 to 3 and 11 to 8, and
they read why a lock is safe. Two locks and a question would have hidden both.
The rule and its condition are said plainly, beside the story.

The question at the end was a changed case, and it was optional. The learner
ignored it and lost nothing, so the second reply asked nothing. (With that road
closed, Arjun goes by Mall Road and arrives after 9 minutes.) Code and cost would
have fitted too, for someone who is about to write it. This mentor left them for
the next question. The failing case was worked out both ways, with the method's
answer and the true one.

Compare a learner who says "help me find the fastest route myself". There the
mentor would show the roads, and wait.

**Two limits, for when they ask.** Some programs reopen a locked place. They can
get this small case right, but they lose Dijkstra's promise about speed. And if
the learner asks about loops with a negative total: one matters for a destination
only if the start can reach the loop *and* the loop can reach the destination.
Then no cheapest route exists, because each extra lap costs less.

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
