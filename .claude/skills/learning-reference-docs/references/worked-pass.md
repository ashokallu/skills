# Worked pass: repair one lesson excerpt

This example shows the diagnosis and repair stages of
[SKILL.md](../SKILL.md). It then revises a small collection, traces
an upload across its commit boundary and turns a true page into one that
[someone can teach from](#can-someone-teach-from-this-page). To build a
lesson from scratch, use the
[storytelling guide](problem-driven-storytelling.md) and its
[worked examples](storytelling-examples.md).

The exchanges and retry policy are synthetic. RFC 9110 (*HTTP Semantics*,
June 2022), §§9.2.2, 10.2.3 and 15.6.4 supplies the method semantics,
header grammar and status code. RFC 6585 (April 2012), §4 covers `429`.

## Fix the job

These are the author’s notes. Only the text under [After](#after) is the
lesson excerpt.

- **Outcome.** Compute the wait duration from either `Retry-After` format
  on a `503` response and decide whether the client may replay the request
  automatically after waiting.
- **Prerequisites and scope boundary.** The reader can read an HTTP/1.1
  request and response (method, path, status code, headers) and subtract
  UTC timestamps. Redirects (`3xx`), rate-limit policies (`429`), proxy
  header rewriting, and client-side exponential backoff belong to sibling
  lessons. Allow an estimated four minutes including the exercise.
- **Page shape.** Lesson / primer.
- **Source mode.** Public source — RFC 9110 (June 2022), §10.2.3
  (`Retry-After`) and §9.2.2 (Idempotent Methods).
- **Page action.** Revise in place.

## Before

> `Retry-After` tells the client when to retry. Clients must not retry
> non-idempotent requests, and must handle 429, 503, and 301 responses.
> For example, a client that receives `Retry-After: 120` should wait.
> What happens if the server sends a date instead of seconds? The client
> parses the date. Note that some proxies strip the header.

## Line-by-line read

<!-- markdownlint-disable MD013 -->
| Line in `Before` | Reader state | Violation | Rule | Kind | Closes when |
| --- | --- | --- | --- | --- | --- |
| "`Retry-After` tells the client when to retry." | Knows HTTP response basics; no header syntax or response shown. | Prose-only claim without the primary artifact or value formats. | 3 | Observed fact | A synthetic `503` response with `Retry-After` and the RFC 9110 §10.2.3 grammar appear on the page. |
| "Clients must not retry non-idempotent requests, and must handle 429, 503, and 301 responses." | No normal case seen yet; `non-idempotent` is undefined; `429` and `301` never reappear. | Undefined term, caveats before canonical trace, orphaned `429`/`301` setups, and RFC overclaim (RFC 9110 §9.2.2 says `SHOULD NOT` with stated exceptions, not `must not`). | 1, 2, 3, 4 | Observed fact | `idempotent` first appears in its defining sentence; a clean trace completes before variants/caveats; `429` and `301` resolve or move to a boundary note; prose preserves `SHOULD NOT`. |
| "For example, a client that receives `Retry-After: 120` should wait." | A fragment arrives after the prohibitions, with no request or end-to-end retry loop. | Incomplete canonical case, no organizing model, and no near-miss contrast. | 2, 5, 8 | Observed fact | One request/response example runs through every step of the policy before secondary formats or contrasts, followed by a look-alike with a named flipping variable. |
| "What happens if the server sends a date instead of seconds? The client parses the date." | Knows a date format exists, not how a timestamp becomes a wait duration. | Question answered by a mechanism-free assertion (`parses the date`) with no `input -> rule -> wait seconds` derivation. | 4, 6 | Observed fact | An explicit `wait = ...` subtraction rule is taught in the body and exercised in a prediction-first check. |
| "Note that some proxies strip the header." | Main retry mechanism just ended; proxies add a new system boundary. | Off-scope detour introduced without a boundary note (under the four-minute scope). | 7 | Teaching judgment | Proxies appear only inside a brief scope-boundary note naming the owning lesson, and prose stays within the estimated four-minute budget. |
<!-- markdownlint-enable MD013 -->

Rows 1–4 are observed facts verifiable directly against `Before` line
order and RFC 9110 §§9.2.2, 10.2.3; routing proxy behavior to a sibling
lesson under a four-minute budget (Row 5) is a teaching judgment.

## One more edit before publishing

An accurate outline can still leave the reader doing the author’s work.
Consider this draft opening.

> **Outcome:** Determine retry eligibility and delay.
>
> **Organizing model:** Evaluate timing and repeat-safety.
>
> **Canonical trace:** A GET receives a 503.

Keep the two decisions. Give the reader an order to look up and a reason
to make those decisions. A returning reader can jump straight to the
header formats or the payment example.

## After

### When can you retry a failed order lookup?

Allow about four minutes. You’ll need to recognize the method, path and
status in an HTTP exchange and subtract two UTC times.

You ask for order 42. The server is temporarily overloaded and sends back
`503 Service Unavailable`. How long should you wait, and what happens if
the server receives your request twice?

Here are the relevant lines of a synthetic exchange.

```http
GET /orders/42 HTTP/1.1
Host: api.example.test

HTTP/1.1 503 Service Unavailable
Date: Fri, 31 Dec 1999 23:58:00 GMT
Retry-After: 120
```

The server suggests that the client wait **120 seconds** from receipt of
the response (RFC 9110 §§10.2.3, 15.6.4). Both requests ask the server to
read the same order. Even if it logs both attempts, the intended effect
is the same as reading the order once. A method with this property is
**idempotent**. `GET` has that property (§9.2.2).

Our example client waits 120 seconds and sends `GET /orders/42` once more.
The header tells it how long to wait. The effect of repeating the request
determines whether it should retry automatically. This client allows at
most one automatic retry.

### How to read Retry-After as seconds or a date

RFC 9110 §10.2.3 allows two value forms in `Retry-After`.

```abnf
Retry-After   = HTTP-date / delay-seconds
delay-seconds = 1*DIGIT
```

`delay-seconds` is a non-negative integer counting seconds after reception
(`120` above). In this grammar `/` separates alternatives and `1*DIGIT`
means one or more decimal digits. For an `HTTP-date` timestamp, our
client uses whole-second UTC times and treats a past date as zero wait.
Its rule is `wait = max(0, target_date - current_utc_time)` in seconds.

### Could a retry charge the customer twice?

Suppose `POST /payments` names an order but charges the card on every
application. The same `503` and `Retry-After: 120` leave the first charge
uncertain. Waiting cannot prevent a second charge.

For a non-idempotent method, RFC 9110 §9.2.2 says a client `SHOULD NOT`
retry automatically unless it knows the request semantics are idempotent
or can establish that the first request was never applied. Here neither
condition holds. The client reports uncertainty.

Change just the service contract. Suppose the service guarantees one
charge at most for that same order across both attempts. With that
guarantee in force from the first attempt, repeating the payment has the
same intended effect. Our client can wait 120 seconds and retry.

### Would you retry this refund?

Each application of `POST /refunds` issues another refund.
The client cannot tell whether the first attempt took effect. It receives
these lines at `Fri, 31 Dec 1999 23:59:00 GMT`.

```http
HTTP/1.1 503 Service Unavailable
Retry-After: Fri, 31 Dec 1999 23:59:59 GMT
```

Predict the wait and replay decision. Then change one fact. A reliable
record proves the first request was never applied. Predict both results
again and name the deciding condition before reading on.

### Compare your prediction

1. **59 seconds.** `Retry-After` carries an `HTTP-date`, so the client
   computes `23:59:59 GMT - 23:59:00 GMT = 59` seconds.
2. **Unknown outcome.** Another refund is possible. Neither exception
   applies, so the client declines automatic replay (§9.2.2).
3. **Proven non-application.** The header still gives 59 seconds. The
   second exception applies, so our client waits and retries once.

For redirects (`301`), see RFC 9110 §10.2.3. For rate limits (`429`),
see RFC 6585 §4. The resilience and caching lessons cover missing-header
backoff and proxy behavior.

## What the pass changed

This lesson uses a visible explanation after a pause. In an assessed drill,
hide the answer and scoring criteria using the destination’s supported format.

<!-- markdownlint-disable MD013 -->
| Repair | Rule |
| --- | --- |
| Start with an order lookup and follow a complete `GET /orders/42` -> `503 + Retry-After: 120` canonical trace to replay *before* introducing the second value form (`HTTP-date`) or write caveats. | 2, 3, 7, 8 |
| Explain why reading the order twice is safe, then name the property *idempotent*. | 1 |
| Introduce the RFC 9110 §10.2.3 grammar and `wait = max(0, target_date - current_utc_time)` in the body before testing date subtraction in the check. | 1, 3, 4, 6 |
| Contrast look-alike `503 + Retry-After: 120` responses on `GET /orders/42` vs `POST /payments`. Show how an enforceable one-charge guarantee changes the decision under §9.2.2. | 3, 5 |
| Compress `301`, `429`, missing-header backoff, and proxy detours into one scope-boundary note. | 4, 7 |
| Test both `HTTP-date` subtraction and the §9.2.2 repeat-safety rule in a prediction-first check that varies proof of application while holding the wait fixed. | 6 |
<!-- markdownlint-enable MD013 -->

## Revising a lesson, a map and a drill together

Imagine a fictional upload service. It accepts files up to **8 MiB**,
including exactly 8 MiB. An older lesson says 5 MiB. The map lists
`FILE_TOO_LARGE` and the exercise asks whether a 9 MiB upload succeeds.

A proposed edit corrects the limit but replaces the diagnostic table with
“check your upload settings.” A reviewer asks for the old table back.
Recover the lookup and its first check while correcting the outdated value.

| Entry point | What the revised page lets the reader do |
| --- | --- |
| Lesson | Explain why 7 MiB succeeds and 9 MiB fails under the new rule. |
| Map | Find `FILE_TOO_LARGE` and compare the file size with 8 MiB. |
| Drill | Predict both boundary cases and justify the difference. |

Changing the drill to 10 MiB still rewards repeating the 9 MiB answer.
Instead, ask the reader to predict what happens at exactly 8 MiB and
again one byte above it. Assume both requests otherwise pass validation.

- **Optional hint**, revealed separately on the practice page. Which
  words in the contract decide what happens at equality?
- **Plausible weak answer.** “Both fail because the limit is 8 MiB.”
  This treats reaching the limit as exceeding it.
- **Worked answer.** The first fits. The second exceeds the limit.
  Compare 8,388,608 and 8,388,609 bytes with the inclusive threshold.
  A passing explanation predicts both results and names the comparison.

This is an author example. On the learner's page, conceal the weak answer,
resolution and scoring together. Test the lookup directly and attempt
the drill from the lesson with the answer closed.

### When the same symptom has two causes

Suppose an upload client also displays “Upload failed” on a timeout.
A 7 MiB file fails. The file size alone cannot tell you whether the
service rejected it or the reply arrived too late. Match the request ID
to a service record. A recorded acceptance rules out a size rejection.
If the record is missing, check whether a known request from the same
interval appears before trusting the log. Leave the cause open if the
evidence is incomplete. Repeat the lookup from the troubleshooting map.

Now suppose a release changes the comparison from `>` to `>=`. The map
may still point to the right error, but the old boundary result is stale.
Reopen the changed comparison, rerun both sizes and update the lesson
and the scoring key together. Check what the exercise prints first.
A banner saying “exactly 8 MiB now fails” would spoil the prediction.

## Did the upload finish?

An architecture note says “The gateway retries a failed upload.” Draw
the missing boundary before promising that a retry is safe. In this
example the gateway forwards the file and a request key. The storage
service commits the file and a receipt for that key together. Only
then does it send the reply. These are design assumptions to check
against the service contract.

| What the client sees | What the storage service recorded | Next check |
| --- | --- | --- |
| Timeout before delivery | No record yet | Can the request still arrive? |
| Timeout after commit | File and receipt saved | Look up the original key. |

A timeout alone cannot select a row. Even an empty lookup can race
an earlier request. Find out whether the service deduplicates concurrent
requests with the same key and how long it keeps receipts. Without that
guarantee, leave the outcome open and reconcile before resending.

Now test the map. Start with only the timeout and request key. A link
to “look up the file by ID” strands anyone who never received that ID.
Link to a lookup by request key and show who may use it. Keep these
details in the playbook. On the diagram, label the commit and the reply
separately so readers can point to where the reply can disappear.

Suppose a dashboard reports 99 successes in 100 attempts. One timed-out
upload succeeded on retry. If the other 98 attempts were distinct jobs,
all 99 jobs finished. That still leaves a question about duplicates.
Count stored files per job before claiming every job produced one file.
The dashboard counts attempts, the client log groups them by job and
the store settles the number of files. Change the exercise by removing
the job IDs. A reader should now refuse to infer a job completion rate
from the dashboard alone.

## Can someone teach from this page?

The mechanism in this draft is right.

> `rm` unlinks a file. Space is released when the link count and the number
> of open descriptors both reach zero. If `df` still shows the space as used,
> restart the process.
>
> **Quiz.** Does deleting an open file free its space? (No.)

A teacher who picks it up must invent the rest. What does a learner expect
to happen? Why would Linux keep a deleted file? When does a restart not
help? The quiz repeats the text, so “no” shows only that the reader saw it.
The answer stands beside the question, so nobody can try it first.

The finished pages are a [lesson](../examples/full-disk/lesson.md) and its
[practice](../examples/full-disk/practice.md). Read both in full. They are
learner pages, with no author's notes in them.

<!-- markdownlint-disable MD013 -->
| What a teacher would have to invent | Where the pages now give it |
| --- | --- |
| Why anyone needs the rule | The same `rm` freed the space last week. |
| Why the space stays | A name and an open file both lead to the contents. |
| A sensible wrong idea and where it fails | “`df` is slow” predicts that waiting helps. |
| A cause that looks the same | Something else fills the disk. A list of deleted files that are still open separates the two. |
| A changed case | The archive has a second name, and no program has it open. |
<!-- markdownlint-enable MD013 -->

### Four replies to one question

The self-check asks whether the archive's space comes back, what decides it
and which action would change the result.

<!-- markdownlint-disable MD013 -->
| Reply | What it shows | What the feedback offers |
| --- | --- | --- |
| “No. `keep.tar` still leads to it. Remove that too.” | The rule, used on a new case | Agreement, with the reason |
| “No. Some program has it open.” | The right result by luck | The prompt says that nothing has it open. |
| “Yes. Nothing has it open.” | Half of the rule | The names count too. |
| “No, one name is left. A `cp` copy would have its own contents, so then yes.” | The rule, tested on another case | It is accepted, and the action for this archive is added. |
<!-- markdownlint-enable MD013 -->

Ask only “does the space come back?” and the first two replies look the
same. The words “what decides it” separate them.

### How the parts stay apart

- **Explanation.** The lesson answers its own questions at once. A reader
  with a full disk can go straight to “How do you get the space back?”
- **Self-check.** It is on the lesson page. The hint says that there are
  two things to count, and leaves the counting to the reader.
- **Staged challenge.** Drill A can be finished without its change. The
  change has its minute in its label. An earlier draft had a colleague find
  `app.log` empty in question 3. That gave away question 1, so the colleague
  now only plans to read the file.
- **Independent practice.** Drill B repeats its own setup and changes how the
  job works. The new lines are in the file that kept its name, and `rm` does
  free the space. Repeating the results of Drill A fails. Its feedback uses only
  its own case, so either drill can come first.
- **Instructions.** Each drill asks for reasons in its own opening. A line at
  the top of the page would be missing when somebody shows one drill alone.

### Try to break the sample answer

Drill A's change has more than one good answer, so its feedback names three
conditions: enough space on the log's own disk until 06:00, no lost order line,
and a program that keeps running. The sample answer has to pass them too.

An earlier sample answer copied the log and then emptied it, which looked
complete. Let one order arrive between the two steps, and its
line is gone. That plan is now the colleague's suggestion, where a learner can
find the fault.

The new sample moves another file and shows how long the space lasts. Change the
growth from 2 GB to 3 GB an hour, and the same plan ends at 05:10, too early.
The feedback says so. A learner who only writes “10 GB is a lot” can now see
what is missing.

### Follow the shortcut without the story

The lesson sends a reader with a full disk straight to the recovery steps. That
reader has not seen the rest, so the steps must stand alone. They begin with
which disk is full. They say what to do when the list is empty, and warn before
a restart or the loss of contents. Try them with a large deleted file on another
disk, and with two programs that hold one file.

### Name the parts on a map

A map entry can say what each page is for without a spoiler:

```markdown
- [Why is the disk still full after you delete the log?](full-disk/lesson.md)
  Lesson, about 12 minutes. You need to run commands in a Linux shell.
- [Full disk: practice](full-disk/practice.md)
  After the lesson. Drill A has a timed change, 20 minutes. Drill B stands
  alone, 8 minutes, and is better on another day.
```

**What was checked.** On Linux 7.0 with Bash 5.2, coreutils 9.4 and `lsof`
4.95, the lesson's commands printed the values shown. They also stopped without
touching another `app.log` when the directory could not be made or entered, or
when writing failed. Small programs stood in for the shop and the bakery, with
files of a few megabytes. They confirmed when the space came back. A log held
open by a second program kept every line that was written until the restart.
The hours in Drill A are arithmetic, not a measurement. The `lsof` and `du`
commands were tried without `sudo`, on small files of one user. No learner has
tried these pages yet, so the times are estimates.
