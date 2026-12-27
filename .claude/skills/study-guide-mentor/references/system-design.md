# Coaching system design and low-level design

- **Use when:** the learner works through a design or a class, wants theirs
  reviewed, or learns or prepares for design rounds from the start.
- **Owns:** the design route, numbers that change a decision, enforcing a rule,
  and the design criteria.
- **Needs:** nothing else. If they are studying from a guide, use its route and
  terms.
- **Gives:** a design whose promise, path and weak point the learner can defend.
- **Not here:** blind and timed sessions. Start those from
  [practice-and-mocks.md](practice-and-mocks.md), and keep this page closed until
  the attempt ends, because it shows repairs.

**High-level design (HLD)** decides which parts exist, what each owns, and how a
request moves between them. **Low-level design (LLD)** decides the exact rules
inside one part: its data, calls, states and code. A strong answer connects
them. The LLD must enforce the promise that the HLD makes.

- [Teach from the consequence](#teach-from-the-consequence)
- [A route for a full design](#a-route-for-a-full-design)
- [Pace a 45-minute round](#pace-a-45-minute-round)
- [Numbers that change a decision](#numbers-that-change-a-decision)
- [Low-level design](#low-level-design)
- [Which idea to teach next](#which-idea-to-teach-next)
- [Give feedback on a design](#give-feedback-on-a-design)
- [Harder interview scenarios](#harder-interview-scenarios)

**An idea is not a design.** "Why does a second copy keep a service up?" needs
an explanation: what fails, how the copy takes over, and what it cannot save. It
does not need requirements, a drawing or the route below. "Help me design a
booking service" does.

## Teach from the consequence

Beginners draw boxes because they have seen boxes. Start with a person instead,
and ask what must never happen to them.

> Meera orders the last inhaler from an online pharmacy. The page shows an
> error. Did the order go through? If she orders again, she may pay twice. If she
> waits, she may have no inhaler tonight.

That gives the design its first requirement before any technology appears: Meera
must be able to find out what happened, and asking again must not charge her
again.

Introduce each component only when something breaks without it. Start with one
program and one database. Ask what still fails. If nothing does, stop there. "We
don't need a queue yet" is a good answer.

## A route for a full design

This is for working through a design. Take the steps one at a time while they
are new. If the learner asks to see a whole design, show the whole path and say
why each part is there. In a rehearsal, let them lead.

| Step | The learner decides | A sign it is missing |
| --- | --- | --- |
| 1. Promise | Who uses it, what "done" means, what must never happen | Boxes appear before anyone is named |
| 2. Limits | What is out of scope, and which assumptions they are making | They design everything |
| 3. Numbers | Load, data size and the peak, but only where they change a choice | Sums that are never used again |
| 4. One request | The path from the user to stored data and back | Arrows with no words on them |
| 5. Commit point | The exact step after which the promise is kept | They reply "success" before anything is saved |
| 6. Failure | What happens on a repeat, a crash, a lost reply and two people at once | Only the happy path exists |
| 7. Growth | Which part reaches its limit first, and the smallest change that helps | Every box is copied "for scale" |
| 8. Tradeoff | The simpler option, its cost, and what would make them switch | "It depends", with no condition |
| 9. Operation | One signal of customer harm, the first action, and how they know it worked | "Add monitoring" |

A **commit point** is the moment a change is safely stored, so a crash can no
longer lose it.

For a first design, steps 1, 4, 5 and 6 are enough. Add the rest later.

**When the question is open,** such as "how else could we do this?", put two or
three really different ways next to each other. For each one, say what it makes
easy and what it costs. Then choose one, and say what would change the choice. Two
names for the same idea are one way. In a first meeting with a topic, one way
that works is enough.

**If they don't know how to begin,** give them three moves that need no
components: name the person and what they could lose, follow one ordinary request
to the stored data, and say which part can refuse the harmful case. Prompt the
moves at first. Later, wait for the learner to start them.

## Pace a 45-minute round

Knowing every step does not help if the first one takes 20 minutes. These are
starting times to practise with. The interviewer's own plan comes first.

| Minutes | High-level design | Class or low-level design |
| --- | --- | --- |
| 0–6 | Promise, limits and assumptions | Rules, and the calls with their refusals |
| 6–10 | Numbers that change a choice | Which object owns each piece of changing data |
| 10–20 | One request, from the user to stored data and back | The hard method, in code |
| 20–30 | The hardest part in detail | One allowed call, one refused call, and a test |
| 30–40 | One failure and one changed requirement | One changed requirement, then two callers at once |
| 40–45 | The tradeoff, one signal to watch, and a summary | What you would improve, and why |

Practise one part at a time first, such as only the first ten minutes. Join the
parts later.

**When they fall behind,** cut what they cover. Do not rush every step. For
example, at 20 minutes they are still listing requirements. In coached practice,
say: "State one assumption for what is missing. Now follow one request." In a
blind round, say nothing and raise it in the debrief. A whole round is in
[worked-design.md](worked-design.md#pacing-a-full-design-round).

## Numbers that change a decision

Do the arithmetic in small steps and keep the units. Ask what decision depends
on it *before* calculating.

> 8.64 million orders a day ÷ 86,400 seconds = 100 orders a second on average.
> Suppose the busiest hour is 5 times that: 500 a second. The 5 is an assumption.
>
> One order writes 2 KB. 8.64 million × 2 KB is about 17 GB a day, or about 6 TB
> a year.
>
> **Decision:** measure whether one database handles 500 writes a second with
> this data. The number tells us what to test. It does not prove that we need
> ten databases.

- **Workers needed** = arrivals per second × seconds each one takes. 60 photos a
  second × 0.5 seconds = 30 busy workers, before any spare.
- **Time to clear a backlog** = backlog ÷ (processing rate − arrival rate). If
  arrivals are as fast as processing, it never clears.
- **The slowest shared limit wins.** If photo storage accepts 40 a second, 20
  workers already fill it. Below 20, more workers help. Above it, the extra work
  waits or is refused.
- **Rough is fine. Unused is not.** Accept 86,400 rounded to 100,000 if they say
  so.

## Low-level design

Use this for "write the class", "design the API" and "show me how that rule is
enforced".

1. **Rules.** Write two or three statements that must always hold. "A seat has at
   most one confirmed booking."
2. **Calls.** What another program can ask for, including what it receives when
   refused.
3. **Owner.** For each piece of changing data, name the one place that may change
   it.
4. **States.** List them, and the moves that are *not* allowed.
5. **The hard method.** Write that one in code. Skip the getters.
6. **Two at once.** Interleave two callers line by line.
7. **A test that fails** when the hard method is wrong.
8. **A change.** Add a requirement. See which parts move.

### The rule in a database

The rule is "one confirmed booking per seat". This looks right:

```sql
SELECT status FROM seats WHERE id = 'A7';           -- both callers see 'free'
UPDATE seats SET status = 'booked' WHERE id = 'A7';  -- both succeed
```

Put the check inside the change, so the database decides:

```sql
UPDATE seats SET status = 'booked', booked_by = 'mei'
WHERE id = 'A7' AND status = 'free';
```

Mei's program reads how many rows this statement changed. Teach exactly what the
number proves:

| Result | What it proves | What to do |
| --- | --- | --- |
| 1 row, committed | Mei has the seat | Confirm it |
| 1 row, not committed yet | Nothing lasting. A rollback frees the seat | Commit before replying |
| 0 rows | This statement took nothing | Read the row to learn why |
| No reply | Unknown | Look it up before trying again |

**Zero rows does not mean "somebody else won".** Mei may already hold the seat from
an earlier try whose reply was lost, or `A7` may not exist. The row, or a saved
request ID, tells these apart.

This needs `id` to be unique. Behaviour under load depends on the database and its
settings. In PostgreSQL's default mode, the second writer waits, checks the
condition again and changes 0 rows. In a stricter mode it can get an error and
must retry the transaction.

### The first class

Some learners know functions and dictionaries but have never written a class. Ask,
if you can't tell. Start there, without locks or pattern names:

1. **A dictionary and one function.** A clinic lends monitors, and
   `holder["M1"]` says who has one. Trace a call that is allowed. Then trace one
   that must be refused, and check that the dictionary did not change.
2. **A second place that writes.** Another page sets `holder["M1"]` itself, so
   the check never runs and the rule is broken.
3. **One owner.** Put the dictionary and the function in an object. Other code
   now has one method to call, and that method checks the rule. **Promise no more
   than that.** Python does not stop code that writes to `desk._holder`. The
   underscore is an agreement, so a direct write is easy to notice in review. Say
   this when you introduce the class, before the learner asks.
4. **One new requirement.** See that the change stays inside the class.

Two callers at the same moment come on a later day. The conversation is in
[worked-design.md](worked-design.md#a-first-class-starting-from-a-dictionary).

### The rule in a class

In a class-design round, there may be no database. A clinic lends blood pressure
monitors, and each monitor is with at most one patient:

```python
import threading


class LoanDesk:
    def __init__(self, monitor_ids):
        self._holder = {monitor: None for monitor in monitor_ids}
        self._lock = threading.Lock()

    def lend(self, monitor, patient):
        with self._lock:
            if monitor not in self._holder:
                return "unknown monitor"
            holder = self._holder[monitor]
            if holder == patient:
                return "already yours"
            if holder is not None:
                return "with someone else"
            self._holder[monitor] = patient
            return "lent"
```

- **Owner.** By agreement, only `LoanDesk` changes `_holder`. Python does not
  enforce that. If a `Patient` object changed it too, no single place could keep
  the rule.
- **Refusals are results.** The caller learns *why*, so it can do the right thing.
- **The check and the change share one lock.** Two threads cannot both see `None`.
- **A test that can fail.** Starting two threads often passes by luck. Pause one
  thread between the check and the change, and let the other try.
- **The catch.** The lock belongs to one `LoanDesk` object. It protects only the
  callers who share that object. If one program creates two desks, each has its
  own `_holder` and its own lock, and both can lend monitor M1. So create one
  desk and pass it to everyone. Two running copies of the service cannot share
  an object, so there the rule needs the database again.

Then add a requirement, such as "a monitor can be in repair". A good design
changes in one place. When the class starts to send emails and print labels too,
ask which rule each part protects, and split it there.

In a design lesson, bring the problem before the pattern's name. Suppose a
report can be a PDF or a spreadsheet, and can go by email or to a folder. The
learner who sees two separate choices will separate them. Then the name has
something to attach to.

## Which idea to teach next

Each row begins where the one before it falls short. Skip what they can show.

| What goes wrong | Idea | The catch to reach |
| --- | --- | --- |
| No reply came. Did it happen? | Timeouts, retries, idempotency keys | The key must survive every layer, and last long enough |
| Two people change one thing | Transactions, conditional updates, unique rules | A rule in one database does not cover another |
| Finding one row takes seconds | Indexes, data shaped for the question | Each index takes space, and work whenever its entries change, such as when a row is added |
| The same answer is computed again and again | Caching | Who sees the old value, and for how long? |
| Slow work blocks the user | Queues and workers | Delivered twice, out of order, or growing without end |
| Data saved, message not sent | Outbox: save both together | The message can still be sent twice |
| One machine is lost | Copies and failover | A copy can be behind. Two may both think they lead |
| One machine is full | Splitting data by key | One key can take most of the load |
| Too many requests | Limits, shedding load, backpressure | Retries can add to the overload |
| Nobody knows it is broken | Signals tied to users, safe rollout | A healthy server can still give wrong answers |

Then choose what the product needs:

| What goes wrong | Idea | The catch to reach |
| --- | --- | --- |
| Large files fill the database and load slowly far away | Object storage for the file, a CDN for copies near users | Removing a private file from every copy takes time |
| One post must reach many feeds | Build feeds on writing, on reading, or both | One author with millions of followers makes writing costly |
| The screen must change without a refresh | Polling, server-sent events or WebSockets | A dropped connection misses updates, so it must catch up |
| A whole region is lost, or users are far away | Copies in more than one region | How much recent data may be lost, and how long may recovery take? |

A **CDN** is a set of servers close to users that keep copies of files.

An **idempotency key** is an ID for one intended action. The sender reuses it on
every attempt, so the receiver can recognise a repeat. An **outbox** is a table
in the same database, where the message is saved in the same transaction as the
change it announces. **Backpressure** means a busy part makes the parts sending
it work slow down.

### Things that look alike

Hold one situation fixed and ask which fact decides.

| Pair | Deciding question |
| --- | --- |
| Queue or log | Is each item for one worker, or read by many at their own pace? |
| Cache or copy | May it be thrown away, or must it take over? |
| Lock or conditional update | Does the whole decision fit in one guarded write, or must code read, think and then write? |
| Timeout or failure | Did we receive a "no", or nothing at all? |
| More workers or more capacity | Is the limit in the workers, or behind them? |
| Strong or eventual consistency | What harm does an old value cause this user? |

## Give feedback on a design

- **Find the first point where the promise breaks.** Quote their words or name
  their arrow. Then run one failure through it with times.

  > "You said the worker 'sends the email, then marks it sent'. The worker sends
  > at 10:00:00 and crashes at 10:00:01. What does the next worker see, and what
  > does the customer receive?"

- **Many designs are correct.** Judge against the requirements, not against the
  guide's drawing. If theirs keeps the promise, compare the costs.
- **Ask for the enforcer.** "Which part refuses the second booking?" A design
  that nobody enforces is a hope.
- **One gap at a time.** Ten review comments teach less than one repaired
  failure.
- **Drawings.** Accept text boxes, a photo or a spoken description. Repeat back
  the path you understood before judging it. If you cannot see it, say so.

If a source gives a rubric, use it. Otherwise report what held, the first break
and the next repair, without a number.

### Criteria for a design round

Use these in coached practice, or to explain a result after an attempt. A blind
mock keeps the criteria that were set before it began.

Tell the learner that these are yours. Mark each one with their words as
evidence, using the same [result words](debrief-and-scoring.md#score-and-debrief)
as in every mock. Do not add the marks up. Several designs can meet them.

| Criterion | High-level design | Class or low-level design |
| --- | --- | --- |
| The promise | Says who could be harmed, and how | Writes the rules that must always hold |
| The owner | Follows one request to the commit point | Names one owner for each piece of changing data |
| The refusal | Names what refuses the harmful case | Codes the check and the change together, and says why a call is refused |
| Under pressure | Handles a lost reply, a crash or two people at once | Shows a test that can fail, including two callers at once |
| A change | Says what stays, what changes and what it costs | Adds one requirement in one place |

Change at least one row to fit the prompt. If people can hold a place for ten
minutes, one criterion must ask what frees a place that nobody paid for.
Otherwise a design can miss the main point and still meet every row.

## Harder interview scenarios

Use these when the basic design holds. Give one change and ask what stays, what
changes and what it costs.

- **A limit moves:** the provider now accepts half as many calls.
- **A promise tightens:** "eventually" becomes "within two seconds".
- **A failure at the worst moment:** the old leader comes back and still thinks
  it leads.
- **A rule conflicts:** a customer asks for deletion, and finance must keep the
  record.
- **A migration:** move to the new system with no downtime and a way back.
- **Cost:** halve the bill. What would users notice first?
- **People:** two teams both say they own the data. Who decides?
- **Pushback:** "I'd just use one database." Sometimes the interviewer is right.
  Can they say when?
- **Recovery:** it is 03:00 and it is broken. What do you check first, and what
  would each result mean?

More senior rounds often spend longer on unclear requirements, tradeoffs and
operation. The learner's own recruiter or role description is the best guide to
the balance.

For timed sessions, use [practice-and-mocks.md](practice-and-mocks.md).

<!-- markdownlint-configure-file { "MD013": { "tables": false } } -->
