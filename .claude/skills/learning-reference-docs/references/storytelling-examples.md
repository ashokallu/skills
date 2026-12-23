# Storytelling worked examples

These examples show the
[storytelling guide](problem-driven-storytelling.md) at work. Read the
full guide first. Then use its
[task map](problem-driven-storytelling.md#find-the-guidance-and-the-example)
to pick the example closest to your page and reader, and read it through.
All of them work offline or on paper. The three contrasting drafts reuse
the Service lesson just before them.

<!-- markdownlint-disable MD013 -->
| Example | What it demonstrates | Reader level | Mode |
| --- | --- | --- | --- |
| [Two openings that make the reader care](#two-openings-that-make-the-reader-care) | DeepSeek Flash’s payment and Neon’s cake order, from a familiar choice to a technical decision | Beginner & intermediate | Paper |
| [From a feature note to a story](#worked-draft--from-a-feature-note-to-a-story) | Working backward from `pipefail`, `but`/`so`/`because` spine, beginner vs. intermediate openings and `SIGPIPE` look-alike | Beginner & intermediate | Offline Bash |
| [Kubernetes to GitOps](#worked-path--keeping-a-web-service-available) | Eight-step causal path, outside changes vs. repair-introduced risks, honest stopping points and progressive delivery | Beginner to intermediate | Paper |
| [Why a stable name can still fail](#worked-lesson--why-a-stable-name-can-still-fail) | Standalone Service selector lesson, distinct field names, DNS vs. routing distinction and direct lookup route | Beginner & returning operator | Paper / YAML |
| [Three ways to teach the same decision](#three-ways-to-teach-the-same-decision) | Poor, adequate and exceptional drafts for the same selector failure | Beginner & returning operator | Paper, for judging drafts |
| [Do we need a distributed lock?](#worked-example--do-we-need-a-distributed-lock) | Progressive failure of simpler fixes, stop-early exit, lease expiry and fencing token SQL | Intermediate | Offline SQL |
| [The retry storm](#worked-example--the-retry-storm) | Interacting retry policies, multiplicative load model, demand-spike look-alike and selective retry removal | Intermediate | Offline Python |
| [The sixth copy](#worked-example--the-sixth-copy) | Actor-visibility table, live repair carrying old pools, rollout math, timeout look-alike and beginner reduction | Intermediate & beginner | Paper |
<!-- markdownlint-enable MD013 -->

To continue a path, see the guide’s
[seven trade-offs](problem-driven-storytelling.md#when-yesterdays-solution-becomes-todays-constraint).

## Two openings that make the reader care

These two adaptations teach the same rule. A missing reply leaves the
result unknown. Choose the opening that gets your reader to the question
they need to ask.

### Should Ana tap again?

In DeepSeek Flash’s *The screen goes dark*, the shoes are already in
the bag. Ana taps her card to pay 80. The card reader beeps and goes dark.

> “Did that go through?” Theo asks.
>
> “It beeped.”
>
> “It beeps when it reads the card. Could you tap again?”

Ana checks her bank app. No charge. Theo has seen charges take two
minutes to appear.

**You’re holding the bag. Do you tap again?**

If the first charge went through, Ana could pay 160. If it never
reached the bank and Theo lets her leave, the shop gets nothing.
The empty screen fits both stories. It also fits a third one. The
first request could still be on its way.

Now put the same sale online. The shop saves sale `8812` before
asking for payment. A background program called a **worker** sends
the charge. Its machine loses power before it can save the reply.
Its replacement finds the sale but no receipt. What could it send
that tells the payment service this is still the same purchase?

Both workers use `order-8812:charge`. In this example the payment
service allows only one charge for that key, even if both requests
arrive together. A repeat of the same request returns the saved
result once it is ready. Ana pays 80 for one pair of shoes.

That is **idempotency** here. Repeating the same operation has the
same effect as doing it once. The protection lasts only as long as
the service remembers the key. If it has forgotten, the shop must
check the payment records before risking another charge.

**Why the scene works.** The beep gives Ana a reason to believe she
paid. Theo knows what the beep actually proves. The bank app lets
the reader try the obvious check. The replacement worker faces the
same decision, with one extra constraint. It can use only what the
first worker saved or what the payment service can tell it.

### Did the baker hear you?

Neon’s *The idea in one minute* gets there in a few sentences.

> You phone a bakery to order a birthday cake. You say “yes, please”
> and the line goes dead. Did the baker hear you?
>
> Order again and you might get two cakes. Leave it and you might
> have no cake for the party.

**What would you ask when you call back?**

“Do you have my order?” and “Please make me a cake” are different
requests. The first asks the baker to check. The second may start
more work. Hanging up never tells you what the baker wrote down.

Now an engineer asks a service to reserve the name `orders-api`.
The service saves the reservation, but the reply never reaches the
engineer. The engineer’s program gives up waiting after five seconds.
That limit is a **timeout**. It ends the wait. It cannot undo the
saved reservation.

The baker can ask which party you mean. The service needs an explicit
way to match the request. A lookup that shows `orders-api` belongs to
the engineer’s team confirms the reservation. A reply saying only
“name taken” leaves open whether another team got it.

**Why the scene works.** “Yes, please” puts the reader at the exact
instant the evidence runs out. Two cakes or none gives the decision
weight without a long setup. Use that economy when one question is
enough. Use Ana and Theo’s longer exchange when the reader needs to
see a tempting check fail.

## Worked draft — from a feature note to a story

Lessons often start as a note about a tool, so the author already knows
the answer. Work backward to the job the tool protects. Then write
forward from there. This note could come from any Bash cheat sheet.

> `set -o pipefail` makes a pipeline return the status of the rightmost
> command that failed, or zero if every command succeeded. Off by default.

### Find the story in the note

1. **Take the feature away.** Who gets hurt, and what do they see?
   A nightly export can fail halfway while the job reports success.
   Someone finds out when they need the missing orders. If nobody is
   hurt and no decision changes, the material is a reference entry with
   its conditions, not a story.
2. **Go back to when nobody needed it.** The export once wrote straight
   to a file, and its own status told the job whether it had worked.
   Piping it through `gzip` to save disk space opened the gap.
3. **Try the repair people reach for.** `set -e` is meant to stop a
   script when a command fails. Run it. Here it stops nothing.
4. **Shrink the case until you can trace it by hand.** Two printed
   orders and a `return 1` can stand in for the database.

Now write the spine, one short sentence per step. Join the steps with
*but*, *so* or *because*.

> The job alerts when the export fails. **But** the files fill the disk,
> **so** the export goes through `gzip`. **But** a lost connection now
> raises no alert, **because** Bash reports the last command and `gzip`
> succeeded. **So** the job needs a status that covers every command.
> `pipefail` supplies it. **But** by the time the alert fires, half an
> export has replaced last night's good file. **So** write to a new name
> and replace the old file only after success.

Compare a spine built from the feature list.

> A pipeline has an exit status. Bash **also** has `set -e`. It **also**
> has `set -u`. `PIPESTATUS` **also** records each command's status.

Swap two steps. The first spine breaks; the list still reads as well,
so nothing pulls the reader through it. A fact that joins only with
*also* belongs in a reference or another lesson. Keep the spine in your
notes. A good spine can still be wrong, so run the example before
writing the prose around it.

Now test the first draft. Before changing the filename, turn off
`pipefail` and repeat the failed export. What changes for the job? What
changes on disk? The alert disappears, but both runs overwrite the
file. That gives the lesson a natural pause. Let the reader discover the
second problem by checking the file.

### Write it for a beginner

This reader can run a Bash script and knows that a status of zero means
success.

> A nightly job alerts you when `bash save.sh` returns a nonzero status.
> Tonight you expect orders 41, 42 and 43. The connection drops after 42.
> Will the job notice?
>
> Use Bash with its default settings and `gzip` in an empty practice
> directory. These examples overwrite files. Save this as `save.sh`.
>
> ```bash
> export_orders() {
>   printf 'order 41\norder 42\n'
>   return 1
> }
>
> export_orders > orders.txt
> ```
>
> The function prints two orders and reports failure. The last line
> runs it and sends its output to a file. Run these two commands in
> your terminal after each edit. `$?` gives the preceding command's
> status, the same number the job checks.
>
> ```bash
> bash save.sh
> echo "$?"
> ```
>
> You get `1`. The export was the last command, so the script reports
> its failure. Now disk space is tight. Replace just the last line with
> `export_orders | gzip > orders.gz`. The pipe (`|`) feeds the orders
> to `gzip` for compression. Same lost connection. What will the job see?
>
> It sees `0`. Bash normally reports the last command in the pipeline.
> `gzip` compressed everything it received. How could it know about 43?
>
> The repair people reach for is `set -e`, which is meant to stop a
> script when a command fails. Put it above the pipeline and run the
> script again. Does the job notice now?
>
> It still sees `0`. Bash gives the whole pipeline one status, and here
> that status comes from `gzip`, which succeeded, so `set -e` sees
> nothing to stop for. In the first version the failing export was the
> last line, so `set -e` had nothing to add there either. The gap is in
> which status Bash reports, not in the option. Remove that line before
> you continue.
>
> You need a failure anywhere in the pipeline to reach the job. Put
> `set -o pipefail` immediately before the pipeline. Run the script
> again. Bash now reports the rightmost failure, here the export's
> `1`. Did that also protect yesterday's file?
>
> Give yesterday's copy a recognizable order. Run these in the terminal.
> The last command prints the contents without changing the file.
>
> ```bash
> printf 'order 40\n' | gzip > orders.gz
> bash save.sh
> echo "$?"
> gzip -dc orders.gz
> ```
>
> You see `1`, then orders 41 and 42. Where did 40 go? The shell emptied
> `orders.gz` for `>` before starting `gzip`. By the time Bash knows the
> pipeline failed, the old contents are gone.
>
> Give the new export its own file. For this single job in a private
> directory, keep the function and replace everything below it with this.
>
> ```bash
> set -o pipefail
> if export_orders | gzip > orders.new; then
>   mv orders.new orders.gz
> else
>   echo "Export failed. orders.gz was not replaced." >&2
>   exit 1
> fi
> ```
>
> Repeat the four terminal commands starting with order 40. Which order
> survives? The job reports failure again, but now you read 40. The
> incomplete export stays in `orders.new` because only success runs `mv`.
>
> Now add `printf 'order 43\n'` just before `return 1` and change that
> return to `return 0`. Repeat the check. You should see status `0` and
> all three new orders. The rename replaced yesterday's copy.
>
> If you have room to save the raw export first, you can check its
> status before compressing it and skip `pipefail`. You still need room
> for the old copy until the new one succeeds.

Stop there. The two failed runs with the same alert and different files
show exactly what the second repair bought. Two things stay open on
purpose. A failed export leaves a partial file behind in `orders.new`,
a risk the repair introduces. And a file that an earlier run already
overwrote stays overwritten, a problem the repair does not fix.
Restoring it belongs to a separate lesson.

### Open later for an intermediate reader

This reader already uses Bash pipelines with `pipefail`. Start where a
familiar check becomes hard to interpret.

> Your backup check looks for at least one order. It passed on small
> files. Now the pipeline fails even though you can read the first order.
> Which command failed?
>
> Use an empty directory on Linux with Bash, GNU coreutils, gzip and
> GNU grep. These commands overwrite practice files. Run the blocks in
> order in one Bash script. Turn off exit on failure to inspect the
> result. Print `$?` and `PIPESTATUS` together, before another command
> replaces them. You'll see the pipeline status, then each command's
> status from left to right.
>
> The decompressed export has to be bigger than what the pipe can hold.
> Otherwise `gzip` writes all of it and finishes before the reader
> leaves, and nothing goes wrong. The million orders below exist only
> to make the writer block.
>
> ```bash
> set +e
> set -o pipefail
> seq -f 'order %.0f' 1000000 | gzip > orders.gz
> gzip -dc orders.gz | grep -q '^order'
> echo "$?" "${PIPESTATUS[@]}"
> ```
>
> With default signal handling, the result is `141 141 0`. The search
> succeeded. On the first match, `grep -q` left while `gzip` was still
> writing. With no reader, the next write can kill `gzip` with signal
> 13 (`SIGPIPE`). Bash reports 128 + 13 and `pipefail` passes that
> status on. A parent process that ignores `SIGPIPE` gives `1 1 0`
> instead: `gzip` reports a broken pipe and exits `1` rather than dying
> from the signal. Timing, buffering and signal handling can change the
> result.
>
> A three-order export in a separate file, `small.gz`, fits in the
> pipe before the reader leaves, giving `0 0 0` every time. That leaves
> the million-order `orders.gz` intact for the next check:
>
> ```bash
> seq -f 'order %.0f' 3 | gzip > small.gz
> gzip -dc small.gz | grep -q '^order'
> echo "$?" "${PIPESTATUS[@]}"
> ```
>
> Would accepting 141 let a damaged file through? Remove the last eight
> bytes from a copy. Predict whether the search will notice.
>
> ```bash
> head -c -8 orders.gz > cut.gz
> gzip -dc cut.gz | grep -q '^order'
> echo "$?" "${PIPESTATUS[@]}"
> ```
>
> You may see the same `141 141 0`. The search can finish long before
> the missing end matters. Make the reader count every matching line
> instead. Will the count alone distinguish the files?
>
> ```bash
> for file in orders.gz cut.gz; do
>   gzip -dc "$file" | grep -c '^order'
>   echo "$?" "${PIPESTATUS[@]}"
> done
> ```
>
> Here both counts reach a million. The intact file gives `0 0 0`.
> The cut file gives `1 1 0` and a diagnostic from `gzip`. It delivered
> the lines but couldn't finish checking the archive. Dropping
> `pipefail` would hide that failure behind a successful count.
>
> Keep `pipefail` where every byte must arrive. Where a reader is meant
> to stop early, expect the writer to be cut off and judge the reader's
> own status.
>
> For a quick existence check, a match answers only “did I see an
> order?” For a backup, pay for the full read. Require successful
> decompression and compare the count with the source snapshot. Even
> a valid archive can contain a partial export.

The beginner discovers the difference between reporting failure and
preserving data. The intermediate reader has to decide what a successful
search proves when the writer fails. On a shared page, give the second
draft its own heading, such as “Why does the pipeline fail when
`grep -q` finds a match?”

Both drafts ran on Linux with Bash 5.2, gzip 1.12 and GNU grep 3.11; a
parent process that ignores `SIGPIPE` changes the result as noted above.
The Bash manual covers
[pipeline status](https://www.gnu.org/software/bash/manual/html_node/Pipelines.html)
and [signal status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html).

## Worked path — keeping a web service available

This is a teaching sequence, not a history of infrastructure, and no
step makes a particular tool inevitable. Say where each new problem
comes from. Some arrive from outside. In step 5 orders increase, and
the stable address from step 4 didn't cause that. Others come from the
last repair. In step 7 the rollback itself leaves two versions to
reconcile. The team could stop at several points. Each chapter opens
with enough context to work on its own. Keep the numbers illustrative
and the decisions real.

### 1. One server is enough

A team runs a web server on one machine during office hours. A developer
starts the program, requests a page and checks that the expected text
arrives. If the program exits, the developer restarts it. For a demo
with someone at the keyboard, that takes seconds. Why add anything?

### 2. The program crashes at night

Customers now place orders overnight. At 02:00 the server process exits.
The machine still works, but nobody sees the failure until morning.
A local supervisor such as systemd can restart the process on failure.
Try the request again. If an invalid configuration makes every start
fail, the restart count rises while orders still fail. Inspect the
error and restore the last working configuration before retrying.

### 3. The machine disappears

The machine running both the server and its supervisor loses power.
Where could a restart run now? If tomorrow is soon enough, restore the
machine then. Otherwise recovery needs somewhere to run the server and
someone who knows how to start it. For one service, a spare machine and
a person on call may be enough.

For a team running many services across a pool of machines, consider
Kubernetes. The team records the number of copies it wants in a
Deployment. Each copy runs in a Pod, a group of containers scheduled
together. Once a failed copy stops counting as active, a controller
requests a replacement. A scheduler selects a suitable machine and its
local agent starts the containers. No suitable capacity? The new Pod
can stay pending. Someone must operate the control plane and supply
that capacity. Check the replacement's placement and readiness.

### 4. The server is back but callers cannot find it

The replacement answers at a new address. Clients still call the old
one. Editing a single client works until the next replacement. Give
clients a stable destination through a Kubernetes Service. It selects
Pods by labels and lets new connections reach ready backends. A wrong
label can leave that stable name pointing to no usable destination.
The [worked lesson](#worked-lesson--why-a-stable-name-can-still-fail)
shows how to check this without a cluster.

### 5. Orders arrive faster than one server can handle

One copy handles 50 orders per second. At 30 arrivals per second the
queue drains. At 80, how many orders are still waiting after ten seconds
if the queue started empty and none time out or are dropped? The
shortfall is 30 per second, so 300 wait.

Two ready copies could handle 100 per second if they can share the work.
A Service can distribute new connections across them. One long-lived
connection may still send every request to one copy. Check the work per
copy and whether the queue shrinks. If a shared database caps the whole
system at 50 per second, adding servers still leaves 300 waiting.

### 6. Reliable machinery keeps a bad release running

Both copies of version 2 answer the health check, yet they reject valid
orders. A rolling update limited how many copies changed at once, but
the check never tried an order. Replacing a failed copy starts version 2
again. An operator confirms version 1 is still compatible and restores
it in the cluster. A test order succeeds and the error rate recovers.
Which version will the next deployment install?

### 7. The repair disappears on the next deployment

An operator restored version 1 in the cluster. The file in Git still
says version 2. The next deployment reads that file and brings the
failure back. This mismatch between intended and running configuration
is **drift**. For rare releases a reviewed checklist might suffice.
With frequent updates, who will keep comparing the two?

In a GitOps setup, a controller such as Argo CD compares the version
declared in Git with the live one. With automatic sync and self-healing
enabled, it can undo a manual rollback. Correct the desired version in
Git, reconcile, then check both the running version and an order. The
controller can now reproduce a mistake as reliably as a repair.

### 8. Agreement with Git still permits a bad outcome

A reviewed change names an approved image, yet that image rejects
orders. A policy can reject an unapproved image before rollout. It
cannot prove that a valid order succeeds. Which evidence could catch the
bug before everyone sees it?

Try **progressive delivery**. Route a small share of traffic to the new
version and compare successful orders by version. In an illustrative
sample, the old version accepts 990 of 1,000 valid orders and the new
one accepts 70 of 100. Combined success is 1,060 of 1,100, about 96%.
A rule that accepts anything above 95% overall would let this pass.
The new version alone succeeds only 70% of the time. Pause expansion,
restore traffic to the old version and verify recovery. If the new
version has no observations, hold the decision until there is evidence.

That is why this rollout needs observability. Keep the release identity
on the measurement, use a trace to locate the failing step and check
whether the fix changes the result. The team now pays for operating
two versions and collecting trustworthy signals. For a low-risk internal
tool, a tested rollback may still be the better bargain.

## Worked lesson — why a stable name can still fail

Compare a definition-first opening, “A Service exposes a set of Pods,”
with the following standalone entry. The reader knows only that a
client connects to a server at a network address and port.

> Your client reaches the web server at `10.0.0.5:80`. A release
> replaces the running copy, called a **Pod** in Kubernetes. The new Pod
> answers at `10.0.0.9:80`. Your client still calls the old address.
> You can edit the client today. Who will edit it after every release?
>
> Give the client one stable destination and let the cluster keep track
> of the changing addresses behind it. A Kubernetes **Service** can do
> that. Here the client looks up `web` from the same namespace, a group
> of resources in the cluster. It gets the Service's own address.
> Where should a connection to port 80 at that address go?

The addresses are illustrative. These self-contained excerpts model a
standard Kubernetes Deployment and Service, omitting fields not needed
for the decision (`apiVersion`, Deployment `selector`, probes and
container details). The example works on paper without a cluster.

```yaml
# Deployment excerpt. Each new Pod gets the template label below.
kind: Deployment
metadata:
  name: storefront
spec:
  replicas: 2
  template:
    metadata:
      labels:
        app: web-demo
---
# Service excerpt. Clients look up metadata.name; the selector names
# the labels to match.
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web-demo
  ports:
    - port: 80
      targetPort: 80
```

> The Deployment asks for two copies. Suppose these are the only Pods
> with an `app` label in this namespace. Both are ready, one at
> `10.0.0.9:80` and the other at `10.0.0.10:80`. Each gets
> the label `app: web-demo` from the template. The Service's **selector**
> matches that label. Kubernetes records matching destinations and
> their readiness in **EndpointSlices**. With the usual settings, once
> routing catches up, a new connection can reach either Pod on port 80.
>
> Someone tidies up the selector to match the Service name, changing
> only `app: web-demo` under `selector` to `app: web`. Does the address
> the client gets for `web` change? Which Pods can a new connection
> reach once routing catches up? If the name still resolves, does that
> prove a request can reach a server?
>
> Same Service address. Neither Pod. Both still carry the old label.
> A resolved name only says the Service exists; it says nothing about
> the destinations behind it. Restore the selector to `app: web-demo`,
> check that both addresses reappear as ready destinations, then retry
> through `web:80`.
>
> Now keep that selector and suppose neither Pod is ready. How many
> match? Both. How many are ready to take traffic? Zero. Check why
> readiness failed. Editing the selector again won't make a Pod ready.
> If both are ready, check that the servers listen on `targetPort`.

The payoff is a distinction the reader can carry into an incident. A
stable name solves address churn. Choosing the right destinations is a
separate responsibility, and it can fail while the name still resolves.
Give unrelated fields different values. If the Deployment, Service and
label all say `web-demo`, a reader can match the wrong pair and still
get the right answer. Here only the selector and Pod label agree.
For a direct lookup under “Name resolves but requests fail,” compare
the selector with the Pod labels before changing name resolution. Keep
the comparison and recovery check usable without the opening
paragraphs.

## Three ways to teach the same decision

Keep the audience, facts and task fixed. A beginner can compare labels
and read a table. A returning operator wants to know why a Service name
resolves but requests fail. Both need to decide what to inspect first.
Use the same two ready Pods and Service from the
[worked lesson above](#worked-lesson--why-a-stable-name-can-still-fail).

### Poor

> A Service abstracts a dynamic set of Pods. Check DNS, selectors,
> EndpointSlices and readiness when debugging connectivity.

The list names relevant objects. It gives the reader no basis for
choosing one check over another. A glossary would leave that gap intact.

### Adequate

> A Service sends traffic to matching ready Pods. Both Pods have the
> label `app: web-demo`. The Service selects `app: web`. No labels match,
> so change the selector to `app: web-demo` and retry the request.

The reader can fix this example. They still cannot explain why a name
lookup succeeded or decide what to do if the labels already match.

### Exceptional

> A rollout replaced two web servers. You used to update clients whenever
> a server address changed. Now clients use one stable Service name.
> The name still resolves, yet requests fail. Would changing the name
> again help?
>
> The lookup found the Service's address. The Service has a separate
> rule for choosing servers. Its selector requires `app: web`. Both
> running copies, called Pods, are ready and carry `app: web-demo`.
> How many can receive a new connection through that rule?
>
> Zero. Confirm which Pods should receive traffic, restore the selector
> to `app: web-demo` and check that both appear as ready destinations.
> Retry through the Service. If the labels already match but neither
> Pod is ready, investigate the readiness failures before editing labels.

The stronger version lets the reader predict zero, repair the mismatch
and recognize a different failure with the same symptom. It earns its
extra words through a decision. In a playbook, put the selector and
readiness checks first. In a drill, withhold the answer until the attempt.

## Worked example — do we need a distributed lock?

Two workers can receive the same request to build report 42. We want
one published result. First ask whether duplicate computation is merely
expensive or whether it can corrupt the result. Those are different jobs.

### Let the obvious repairs fail on paper

Start with one worker processing one request at a time. A local variable
called `busy` tells it whether a build is in progress. Now two threads
both read `false` before either sets it to `true`. Both enter. A mutex
lets just one thread at a time enter the protected section. That works
when all contenders use the same mutex in one process.

Move worker B to another machine. A locks its local mutex. B locks its
own. Both believe they have exclusive access. Give them one shared
database and have each check for a result before writing. Predict the
outcome with no uniqueness constraint.

| Step | Worker A | Worker B |
| --- | --- | --- |
| 1 | Reads report 42. No row. | Waiting |
| 2 | Starts building. | Reads report 42. No row. |
| 3 | Inserts its result. | Starts building. |
| 4 | Returns success. | Inserts its result and returns success. |

The shared read was accurate both times. The gap between checking and
writing allowed two inserts. If either identical result is acceptable,
let the database enforce one row per report. In this illustrative SQL
the primary key makes the second insert fail. The losing worker can
read the existing result and check that it matches the request.

```sql
CREATE TABLE reports (report_id INTEGER PRIMARY KEY, result TEXT NOT NULL);
INSERT INTO reports VALUES (42, 'v1');
INSERT INTO reports VALUES (42, 'v1');
```

Stop here if the goal is one published row and repeated work is cheap.
A unique row cannot undo an email both workers already sent.

### Change the requirement

A build now occupies the only available rendering slot for ten minutes.
Rejecting the second result after the build wastes that work. A single
consumer may suffice. If several machines must compete for the same
slot, they need a shared decision **before** starting. A distributed
lock gives one contender ownership of the slot. All contenders must
use the same authority and the same resource key.

If A crashes while holding the lock, B could wait forever. A **lease**
puts a deadline on ownership so B can take over. But A might merely be
paused. At time 10 A holds grant 7. At time 20 it expires. At time 21 B
obtains grant 8. At time 22 A resumes. Who can stop A writing late?

The storage system can enforce a **fencing token**, a number that rises
with each grant. Here the authority has already recorded grant 8 in
the same database that receives the result. The grant change and write
checks must be atomic with respect to one another. The following SQL
models the write check only. It assumes a trusted grant and one final
result per grant.

```sql
CREATE TABLE slots (id INTEGER PRIMARY KEY, grant_no INTEGER, result TEXT);
INSERT INTO slots VALUES (42, 8, NULL);

UPDATE slots SET result = 'late A'
WHERE id = 42 AND grant_no = 7 AND result IS NULL;

UPDATE slots SET result = 'current B'
WHERE id = 42 AND grant_no = 8 AND result IS NULL;
```

A changes zero rows. B changes one. Swap the arrival order and B still
wins. Remove the grant check and let A arrive first. A fills the empty
row and B can no longer repair it. That is the test a happy path misses.

This check rejects an older grant once the new one is recorded. It
does not check the clock, prevent overlapping computation or protect
an external service that ignores the token. If expiry alone must stop
writes, also check expiry at the authority. If two workers must never use
the hardware together, the device or its gateway must enforce ownership.
A lease alone cannot guarantee that. Ask which system can actually refuse
the dangerous action before recommending a lock.

## Worked example — the retry storm

A customer places an order. Usually the payment client sends one request
and gets a receipt. Occasionally the connection fails before the request
reaches the payment service. A second attempt can save the customer
from starting over. The team lets the client try again.

Now suppose the payment service is slow. The client waits until its
deadline and gives up. Does that tell us whether the payment happened?

No. A timeout tells the caller that it did not receive a timely answer.
The payment might already have succeeded. Before retrying a payment,
the team needs a way to recognize the same operation across attempts.
Give the payment an **idempotency key**, an identifier reused for every
attempt at the same payment. Assume every layer preserves the key and
the payment service enforces at most one charge per key. Without that
guarantee, resolve the unknown outcome before attempting another charge.

The team now sees one charge per order, yet the payment service is
getting slower. Why? Recognizing a duplicate still takes work. A slow
response can trigger another attempt while the first is still running.
The extra work lengthens the queue, so more callers time out and retry.
That feedback loop is a **retry storm**.

### How many payment calls can one order produce?

The gateway team and the order service team have seen brief failures
too. Each independently adds a retry policy. Now all three callers
permit **three total attempts**, including the first. Each new call
starts a fresh allowance at the next layer. In this illustrative worst
case every attempt reaches the next layer, every result is retryable,
and no shared deadline or budget cuts the sequence short. Predict the
count before reading on.

```text
Gateway calls the order service                 3 calls
Each order-service call invokes the client      3 × 3 = 9 calls
Each client invocation calls the payment API    9 × 3 = 27 calls
```

The local limit of three held everywhere. The payment API still saw
27 attempts for one order. That is an upper bound for this model.
Three *retries* after the first attempt would allow four attempts per
layer, or 64 calls. A success on the first attempt needs only one.

Try this offline Python model. Its three limits count total attempts at
the gateway, the order service and the payment client. `succeeds_on` is
the payment API call that succeeds, or `None` if none does. The model
returns `(calls, succeeded)`, so a success on call 1 looks different
from an order that fails after its only attempt. It makes no network
requests and models neither elapsed time nor charges.

```python
def payment_calls(gateway, order_service, client, succeeds_on=None):
    """Worst-case attempts reaching the payment API for one order.

    gateway, order_service and client are each one caller's total number
    of attempts. succeeds_on is the payment API call that succeeds, or
    None if no call does.
    """
    calls = 0
    for _ in range(gateway):
        for _ in range(order_service):
            for _ in range(client):
                calls += 1
                if calls == succeeds_on:
                    return calls, True
    return calls, False


assert payment_calls(3, 3, 3) == (27, False)
assert payment_calls(3, 3, 3, succeeds_on=1) == (1, True)
assert payment_calls(1, 3, 3) == (9, False)
assert payment_calls(1, 1, 3) == (3, False)
assert payment_calls(1, 1, 3, succeeds_on=2) == (2, True)
assert payment_calls(1, 1, 1, succeeds_on=2) == (1, False)
```

### Is the extra traffic coming from customers or retries?

Compare distinct payment keys with attempts reaching the payment API
over the same time window, including timed-out and failed orders rather
than only completed ones. Use a trace to find which layers repeat the
work. In this synthetic comparison both periods show 900 attempts.
Which one calls for investigating retries first?

- 900 distinct keys and 900 attempts mean one call per key.
- 100 distinct keys and 900 attempts mean nine calls per key on average.
  That average alone cannot identify which layer repeated a request.

Look for repeated attempts after timeouts on the same trace. If new
orders rose while attempts per key stayed flat, investigate demand and
capacity. If repeated calls rose first, test whether limiting them lets
the queue drain. Keep the incoming workload fixed for the comparison.

### Which retries should survive?

In the model, remove retries from the gateway and order service. Leave
the payment client three attempts because it knows which errors are
temporary and can preserve the payment key. The worst case falls from
27 to three. A brief failure followed by success still takes two calls.
With one attempt everywhere, the same order would fail on its first try.

Three attempts can still be too many when a dependency is saturated.
Choose the next control from the failure you can observe.

- Many callers try again at the same instant. Increase the wait after
  each failure (**backoff**) and randomize it (**jitter**). Spreading
  attempts out leaves the maximum count unchanged.
- Retries consume capacity needed for new orders. Limit extra attempts
  across requests with a **retry budget** and stop when the original
  request's time is up. A budget can also deny a useful retry.
- Calls keep failing even with fewer attempts. A **circuit breaker**
  can pause calls and later allow a few probes. While open it can also
  turn away calls that would have succeeded.
- New work alone exceeds capacity. Slow producers (**backpressure**) or
  reject excess work early (**load shedding**) where the caller can
  handle rejection. Decide what happens to an order already accepted.

Repeat the comparison under brief failures and sustained overload.
Check completed orders, duplicate charges, waiting time and attempts
per key together. If attempts fall only because more customers give up,
the original problem remains. For a permanent rejection, stop retrying
and explain what the customer can correct.

**Author's choice.** A beginner lesson can stop once the duplicate layers
are fixed and link to the remaining controls. An intermediate lesson can
continue with the one control that matches its symptom.

**Critic check.** Ask the reader to change only the gateway limit from
three to one. Can they predict nine payment calls in the worst case,
explain why one charge can still cost nine calls, and name evidence
that would favor a demand spike over a retry storm? If the only takeaway
is “retries are bad,” restore the case where the second attempt succeeds.

## Worked example — the sixth copy

An autoscaler, a connection pool and a database limit can each be a good
decision. Together they can still cause an outage. This story is for an
intermediate reader who has run several copies of a web service against
one database. The numbers are invented and the case works on paper.

> Your shop runs three copies of its web service. Each asks for 20
> database connections at startup and keeps them open until it stops.
> Reusing these connections saves the cost of connecting for every
> request. This is a **connection pool**. The database allows 100 open
> connections, all for this shop.
>
> Every price lookup needs a connection. The shop sends one lookup to
> each running copy in turn, even if its pool is empty. A copy that
> can't open a connection keeps trying while its customers wait.
>
> A sale starts. When the queue grows, an autoscaler adds a copy.
> It adds a fourth, then a fifth. The wait drops. The sale grows,
> the queue builds again and a sixth copy starts. Follow the next
> six lookups, starting at the first copy. Who has to wait for a
> connection that never opens?
>
> The sixth customer. The first five copies hold all 100 connections.
> Even an idle connection belongs to the copy that opened it. The sixth
> lookup times out while the other five finish. The growing queue
> triggers another copy. How many of the next seven lookups land on
> copies with empty pools?
>
> | Copies | Connections wanted | Connections open | Copies left with none |
> | --- | --- | --- | --- |
> | 3 | 60 | 60 | 0 |
> | 5 | 100 | 100 | 0 |
> | 6 | 120 | 100 | 1 |
> | 7 | 140 | 100 | 2 |
>
> Two in seven. You added a server. Now two customers in each round
> time out while the same five copies do all the work.

Pause the story here and ask who made the mistake.

> | Actor | What it sees | What it does | What it can't see |
> | --- | --- | --- | --- |
> | Autoscaler | Requests waiting | Adds a copy | Connections left |
> | Sixth copy | Connections refused | Keeps trying | The other pools |
> | Database | 100 connections open | Refuses the next | Why copies are added |
>
> Each one did its job. The pool made requests cheaper, the limit kept
> the database from taking on too much and the autoscaler handled the
> first rise. Nobody was watching copies multiplied by connections.
>
> Pause scaling and take the two empty copies out of rotation. Stop
> them. Try six more lookups starting at copy one. The sixth goes
> back to the first copy. It may wait, but now it can get a connection.
> Check that the timeouts clear and the five remaining copies keep up.
>
> Would you raise the database limit to 200? That can help if the
> database has memory and processing time to spare. If queries already
> slow down at 100, running more at once can hurt every copy. Measure
> query time under load before raising the limit.
>
> On paper, plan for ten copies with ten connections each. That fits.
> During a release, two replacements start before any of the ten stop.
> How many connections would you need at the busiest moment?
>
> Twelve times ten is 120. Try the whole calculation again with eight
> connections per copy. How many would be left for investigation?
>
> Four. Even at the peak, twelve times eight is 96. You change the
> startup setting to eight and try one replacement. The database
> refuses its very first connection. Where did those four go?
>
> Look back at the five copies serving the sale. Which one has
> restarted since you edited the setting?
>
> None. Five old pools still hold 100. The four spare connections
> exist only in the plan. Stop the empty replacement so it won't
> keep trying or take customer traffic.
>
> Suppose traffic has eased enough for four copies to cope. Keep
> scaling paused. Stop sending work to one old copy, let it finish
> its requests and stop it. Check that its connections actually close.
> Now start the replacement outside the traffic rotation. How many
> connections will be open once its pool fills?
>
> | During the repair | Old pools | New pools | Connections open |
> | --- | --- | --- | --- |
> | Before the edit | 5 | 0 | 100 |
> | One old copy stopped | 4 | 0 | 80 |
> | First replacement connected | 4 | 1 | 88 |
> | All five replaced | 0 | 5 | 40 |
>
> Check a price through the replacement before sending it regular
> traffic. Repeat one copy at a time. Each swap frees another twelve
> connections. Check capacity before each swap since the new pools
> are smaller. If four copies can't cope, wait for a quieter period.
>
> Now bring back the sixth copy. Run the same six lookups. All six
> pools can connect using 48 connections in total. Did the sixth
> customer get a price in time? Compare the time spent waiting for
> a connection with the original run. With only eight connections per
> copy, a ninth simultaneous lookup on one copy can still wait while
> another copy has connections to spare.
>
> Consider a different shop with the original settings. Three copies,
> 60 connections open, the same timeout waiting for a connection.
> Would you shrink the pools there?
>
> The database has room for 40 more. Check which pool has a queue
> and how long requests hold its connections. Slow queries or code
> that never returns a connection could explain the wait. A smaller
> pool could make it worse. If three copies handle the busiest day,
> keep three and leave room for a release.

The useful pause comes just after the reader gets 96 right. Let that
answer stand. It solves the problem they were asked to solve. Now put
them back in the shop with five old copies. “How many connections will
we need?” and “Can the first replacement get a connection?” have
different answers because the old copies are still there.

At the start the reader could say, “More copies serve more customers.”
That was true up to five. By the end they can say, “More copies help
until they run out of something they share.”

Give the reader a chance to use that sentence elsewhere. A team has six
software licences, one per machine. Six machines each hold one until
shutdown. Can the team run the software on the first replacement before
shutting down an old machine? All six licences are still in use. The
reader can explain the delay without mentioning a database.

For a beginner, keep the customer and shrink the arithmetic. Leave the
rollout for later. Here's a whole ending you can tell on paper.

> Two servers, A and B, each keep two connections to a database.
> The database allows four. Every price lookup needs a connection.
> Send one lookup to A, one to B, then one to A. Each finishes before
> the next begins. All three customers see a price.
>
> Expecting a rush, you start server C. It asks for two connections
> too. Before the rush, try the same three lookups, this time on A,
> B and C in turn. A and B have finished their work. Can C use one
> of those connections?
>
> The third customer waits. Finished work leaves a connection idle,
> but A and B still own all four. Take C out of rotation and repeat
> the lookups. The third customer gets a price from A again.

The first and last routes are identical. The reader can now explain
why the smaller setup works. That's a good place to end a story.
