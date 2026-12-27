<!-- markdownlint-configure-file {
  "MD013": { "tables": false },
  "MD033": { "allowed_elements": ["a"] }
} -->

# Problem-driven storytelling

Give the reader a reason to care about the next mechanism. A good
transition lets them predict what the current solution cannot do.
Sometimes the right ending is to keep the simpler solution.

Read and follow this guide in full before drafting, revising or
auditing. Then use the [task map](#find-the-guidance-and-the-example)
to choose and read the closest worked example in full.

## Find the guidance and the example

After reading the whole guide, use this table to choose your example and
to return to the guidance for a decision. The storytelling examples live
in [storytelling-examples.md](storytelling-examples.md), which lists each
one's reader level and mode. Examples for audits and other page shapes
live in [worked-pass.md](worked-pass.md). Two rules apply to every row:
[keep the story organic](#keep-the-story-organic) and
[adapt the causal flow by page shape](#adapt-causal-flow-by-page-shape).

| Author or reviewer task | Guidance | Worked example |
| --- | --- | --- |
| Make the reader care before naming a concept | [Choose a familiar decision](#choose-a-familiar-decision) | [DeepSeek Flash’s payment and Neon’s cake order](storytelling-examples.md#two-openings-that-make-the-reader-care) |
| Turn a feature into a lesson | [Narrative structure](#the-narrative-structure), [spine and 20 questions](#plan-the-change) | [Bash `pipefail`](storytelling-examples.md#worked-draft--from-a-feature-note-to-a-story) |
| Choose an opening | [Baseline and stake](#earn-the-world-before-and-choose-a-true-stake), [reader level and page shape](#adapt-the-story-to-the-reader-and-the-page) | Bash for a [beginner](storytelling-examples.md#write-it-for-a-beginner) or an [intermediate reader](storytelling-examples.md#open-later-for-an-intermediate-reader) |
| Let simple repairs fail | [Turning points](#shape-the-three-turning-points) | [Distributed locking](storytelling-examples.md#worked-example--do-we-need-a-distributed-lock) |
| Separate causes | [Look-alikes](#give-the-failure-a-look-alike) | [Service selectors and readiness](storytelling-examples.md#worked-lesson--why-a-stable-name-can-still-fail) |
| Build a path | [Hand over a question](#hand-the-reader-the-next-question) | [Kubernetes to GitOps](storytelling-examples.md#worked-path--keeping-a-web-service-available) |
| Continue or stop | [Seven trade-offs](#when-yesterdays-solution-becomes-todays-constraint) | [Kubernetes steps 5–8](storytelling-examples.md#5-orders-arrive-faster-than-one-server-can-handle) |
| Trace interacting controls | [Misunderstood solutions](#when-a-solution-contributes-to-the-failure) | [Retry storm](storytelling-examples.md#worked-example--the-retry-storm) |
| Start the repair from the failure | [Turning points](#shape-the-three-turning-points), [what each actor sees](#follow-what-each-actor-can-see) | [The sixth copy](storytelling-examples.md#worked-example--the-sixth-copy) |
| Write a reference, playbook or architecture page | [Shape contracts](../SKILL.md#shape-specific-contracts) | [Header format lookup](worked-pass.md#how-to-read-retry-after-as-seconds-or-a-date) · [upload failure triage](worked-pass.md#when-the-same-symptom-has-two-causes) · [upload trace](worked-pass.md#did-the-upload-finish) |
| Make a page that someone can teach from | [Lesson contract](../SKILL.md#lesson-or-primer), [exercise contract](../SKILL.md#exercise-or-drill) | [Full-disk lesson and practice](worked-pass.md#can-someone-teach-from-this-page) |
| Judge a draft | [Replay](#replay-the-sequence), [retell without the name](#retell-the-chain-without-the-name), [critic rubric](#critic-rubric) | [Service drafts](storytelling-examples.md#three-ways-to-teach-the-same-decision) |
| Audit an existing page | [Revise or audit](../SKILL.md#revise-or-audit-an-existing-page), [critic rubric](#critic-rubric), [verification guide](verification.md) | [Retry-After audit](worked-pass.md#line-by-line-read) · [collection revision](worked-pass.md#revising-a-lesson-a-map-and-a-drill-together) |

<a id="worked-examples"></a>

### Worked example sections

The links below open each example and its sections in
[storytelling-examples.md](storytelling-examples.md). Each anchor also
keeps an earlier bookmark to this guide working.

<!-- When an example is added, renamed or removed, update this table, the
task map above, the index in storytelling-examples.md and the reference
table in SKILL.md. -->

| Worked example | Sections |
| --- | --- |
| [Two openings that make the reader care](storytelling-examples.md#two-openings-that-make-the-reader-care) | [Should Ana tap again?](storytelling-examples.md#should-ana-tap-again) · [Did the baker hear you?](storytelling-examples.md#did-the-baker-hear-you) |
| <a id="worked-draft--from-a-feature-note-to-a-story"></a>[From a feature note to a story](storytelling-examples.md#worked-draft--from-a-feature-note-to-a-story) | <a id="find-the-story-in-the-note"></a>[Find the story in the note](storytelling-examples.md#find-the-story-in-the-note) · <a id="write-it-for-a-beginner"></a>[Write it for a beginner](storytelling-examples.md#write-it-for-a-beginner) · <a id="open-later-for-an-intermediate-reader"></a>[Open later for an intermediate reader](storytelling-examples.md#open-later-for-an-intermediate-reader) |
| <a id="worked-path--keeping-a-web-service-available"></a>[Keeping a web service available](storytelling-examples.md#worked-path--keeping-a-web-service-available) | <a id="1-one-server-is-enough"></a>[1. One server](storytelling-examples.md#1-one-server-is-enough) · <a id="2-the-program-crashes-at-night"></a>[2. Night crash](storytelling-examples.md#2-the-program-crashes-at-night) · <a id="3-the-machine-disappears"></a>[3. Machine loss](storytelling-examples.md#3-the-machine-disappears) · <a id="4-the-server-is-back-but-callers-cannot-find-it"></a>[4. Discovery](storytelling-examples.md#4-the-server-is-back-but-callers-cannot-find-it) · <a id="5-orders-arrive-faster-than-one-server-can-handle"></a>[5. Demand](storytelling-examples.md#5-orders-arrive-faster-than-one-server-can-handle) · <a id="6-reliable-machinery-keeps-a-bad-release-running"></a>[6. Bad release](storytelling-examples.md#6-reliable-machinery-keeps-a-bad-release-running) · <a id="7-the-repair-disappears-on-the-next-deployment"></a>[7. Drift](storytelling-examples.md#7-the-repair-disappears-on-the-next-deployment) · <a id="8-agreement-with-git-still-permits-a-bad-outcome"></a>[8. Rollout evidence](storytelling-examples.md#8-agreement-with-git-still-permits-a-bad-outcome) |
| <a id="worked-lesson--why-a-stable-name-can-still-fail"></a>[Why a stable name can still fail](storytelling-examples.md#worked-lesson--why-a-stable-name-can-still-fail) | — |
| <a id="three-ways-to-teach-the-same-decision"></a>[Three ways to teach the same decision](storytelling-examples.md#three-ways-to-teach-the-same-decision) | <a id="poor"></a>[Poor](storytelling-examples.md#poor) · <a id="adequate"></a>[Adequate](storytelling-examples.md#adequate) · <a id="exceptional"></a>[Exceptional](storytelling-examples.md#exceptional) |
| <a id="worked-example--do-we-need-a-distributed-lock"></a>[Do we need a distributed lock?](storytelling-examples.md#worked-example--do-we-need-a-distributed-lock) | <a id="let-the-obvious-repairs-fail-on-paper"></a>[Let the obvious repairs fail on paper](storytelling-examples.md#let-the-obvious-repairs-fail-on-paper) · <a id="change-the-requirement"></a>[Change the requirement](storytelling-examples.md#change-the-requirement) |
| <a id="worked-example--the-retry-storm"></a>[The retry storm](storytelling-examples.md#worked-example--the-retry-storm) | <a id="how-many-payment-calls-can-one-order-produce"></a>[How many payment calls can one order produce?](storytelling-examples.md#how-many-payment-calls-can-one-order-produce) · <a id="is-the-extra-traffic-coming-from-customers-or-retries"></a>[Is the extra traffic coming from customers or retries?](storytelling-examples.md#is-the-extra-traffic-coming-from-customers-or-retries) · <a id="which-retries-should-survive"></a>[Which retries should survive?](storytelling-examples.md#which-retries-should-survive) |
| <a id="worked-example--the-sixth-copy"></a>[The sixth copy](storytelling-examples.md#worked-example--the-sixth-copy) | — |

## The narrative structure

Use the hero and antagonist as an author's shorthand. The antagonist
can be a perfectly ordinary constraint, such as a connection closing
before a job finishes. The hero is a capability the reader now needs.
Several tools may provide it. Keep these labels in your working notes.

| Story element | Teaching equivalent |
| --- | --- |
| The world before | How things originally worked and why that was sufficient |
| The disruption | What changed in the environment |
| The antagonist | The actual problem, constraint or failure |
| The struggle | What people naturally attempt first |
| The hero's arrival | Why the new concept becomes necessary |
| The hero's powers | How the mechanism actually works |
| The good | What problems it solves |
| The bad | What complexity and trade-offs it introduces |
| The ugly | Where it fails, misleads or creates operational risk |
| The changed world | How the system behaves after adoption |
| The next conflict | An unresolved problem that motivates the next concept |

Start with the reader's decision. If the reader came for a command,
give the command and its safety conditions first. If the reader came
to understand a concept, let them feel the constraint before explaining
the mechanism. Never turn these rows into compulsory lesson headings.

### Keep the story organic

Keep one request, manifest or query in view through failure, repair,
check and trade-off. Cut the invented pager anecdote if the rest of
the page drops it. For a familiar setup, a paragraph can show what
worked, what changed and what failed. Give the simpler method a fair
hearing. Show where it still wins and stop if it does the job.

## Plan the change

Start with the **spine**. In working notes, write one short sentence per
step and join the steps with *but*, *so* or *because*. Swap two steps.
If nobody would notice, a cause is missing or a step belongs in a
reference or another lesson. Undo the change behind the most important
*because*. What would change, and what would stay the same? Test the
example before writing around it, within the
[limits on execution](verification.md). If you start from a feature
list, work backward to the job it protects, as in the
[`pipefail` note](storytelling-examples.md#find-the-story-in-the-note).

Then use these questions to fill the gaps. Answer the ones that govern
the reader's decision and spend time where their prediction would go
wrong. One tight example often answers several. Questions 1–7 earn the
need, 8–13 trace the mechanism and its limits, and 14–20 test its
guarantees and interactions.

1. What was someone trying to accomplish?
2. How did the original approach work, and why was it reasonable?
3. Which assumption stopped holding?
4. What would someone actually observe?
5. What would they try first?
6. Under which conditions would that repair work or fail?
7. What capability can the reader now ask for?
8. Which concept provides it, and what alternatives could do the job?
9. What acts on what, in which order, and what changes as a result?
10. What improved, and what does it now cost to operate?
11. When would you decline the added complexity?
12. What can now go wrong, how would you tell, and how would you recover?
13. Does the result raise a useful next question, or is the job done?
14. What do people commonly misunderstand about this solution?
15. What does it guarantee under the stated conditions, and what outcome
    might someone wrongly assume follows?
16. How could an engineer use it correctly in one component and still
    undermine the goal of the whole system?
17. What changes when it is overused, misconfigured or applied outside
    the conditions that made it useful?
18. Can several individually reasonable decisions combine to cause harm?
    Trace one input across their boundaries.
19. What evidence would show the solution is making the problem worse?
    What other cause would produce the same symptom?
20. When should the team simplify, disable, replace or remove it? What
    would they lose, and how would they know the change helped?

Keep the goal fixed while changing the condition that makes the old
approach inadequate. Let a learner try a plausible repair before
explaining its limit. Skip unsafe trials and put any necessary warning
before the action. Keep invented history, fictional heroes and a sense
that each tool had to follow the last out of the technical account.
Distinguish a risk introduced by a solution from a separate problem it
leaves unsolved, and give the current question a complete answer before
opening another.

## Craft the causal story

The spine sets the order of events. These moves turn it into something
the reader can follow, predict and check.

### Earn the world before and choose a true stake

<a id="earn-the-world-before"></a>

Start in a world that already works. Run one ordinary task with the real
artifact and let its own check pass. Name the standing condition that
made that enough, such as one machine, an awake operator or disk room.
Then change that condition and run the same check, so the reader sees
which condition moved the result. The change need not be an incident. A
second worker joins, disk space tightens or a requirement changes. Show
it as an observed event or value, not a verdict.

Keep the baseline one step back, not a history of earlier tools: a long
sequence makes each step feel inevitable and pulls attention away from
the task. In a path, the last lesson's changed world is the next one's
starting point. If the old method never worked under the stated
conditions, the page describes a defect rather than earning a change.

Compare an asserted baseline with a working one:

> Backups were fragile, and failures often went unnoticed.
>
> The nightly job runs `bash save.sh` and alerts on a nonzero status.
> While the export writes straight to `orders.txt`, a dropped connection
> makes the script return `1`, so the alert fires. The disk fills and the
> export is piped through `gzip` before writing `orders.gz`. Run the same
> check with the same dropped connection: the script returns `0` and the
> alert stays quiet.

<a id="choose-a-stake-small-enough-to-be-true"></a>

Pair that baseline with a **stake small enough to be true**: what a
particular person loses and sees while the problem stands. “Someone
finds out when they need the missing orders” beats “the company loses
revenue.” “The sixth customer waits” beats “the site goes down.” A small
stake is not a weak one: it is one the reader can picture standing in,
and it survives a reader who has seen real outages and distrusts drama.
Keep the same stake from the first paragraph to the last. If the repair
covers less than the stake, say which part stays open. Then delete the
sentence that names it. If the page still reads as a complete
explanation, the stake was decoration on a feature list.

### Choose a familiar decision

When two examples teach the same mechanism, prefer the one where the
reader can already tell what might go wrong for someone. A missed
payday, a second charge or a birthday without a cake carries its own
weight. For an operator, it might be deciding whether to wake a
colleague when the backup job says it succeeded. Choose a situation
your audience knows well enough to have an instinct about it.

Find the last moment when that person could still act. What did they
see or hear? What would they try first? Let them try it. A line of
dialogue earns its place when it exposes a different interpretation of
the same clue. A pause after a question can do the same work. See
[the payment and the cake](storytelling-examples.md#two-openings-that-make-the-reader-care).

Keep the general rule. Show exactly which observation, action and
consequence carry over to the technical example. Say where the
comparison stops. If the real incident already gives the reader that
decision, start there. A second story would only delay it.

### Follow what each actor can see

Good mechanisms often do harm because they act on what they can see
while the deciding fact sits elsewhere. `gzip` sees its input end and
cannot know order 43 is missing. Argo CD reports `Synced` because live
configuration matches Git, not because a customer's order succeeds. A
database commits a transaction because its changes are stored, not
because the parcel shipped. At each turn, trace what each actor
observes, what it does next and what it cannot see, using real inputs
(“The autoscaler counts waiting requests and adds a copy,” not “The
autoscaler panics”). The gap often gives you the misunderstanding, the
failure and the check that would catch it.

The reader is an actor too, and the one whose belief changes:

- **Put the clue on the page early.** Mention the deciding fact while
  it still looks ordinary so the reader can look back and find it. If
  the explanation needs a fact they never saw, the surprise was a trick.
- **Let the old belief be right first.** Show where it works before
  finding its edge (“Retries help when the failure is brief and layers
  don't multiply them,” not “Retries are bad”). A beginner is forming a
  first belief, so keep it small enough to stay true in the next lesson.
  An intermediate reader has trusted theirs for years, so show what they
  could see that made it reasonable.
- **Compare the first and last sentence.** Write down what the reader
  would have said at the start and what they can say now. If the only
  difference is a tool's name, they were given a tour.

See [the sixth copy](storytelling-examples.md#worked-example--the-sixth-copy)
for three individually sensible settings failing together.

### Shape the three turning points

- **Engineer productive surprise before the explanation.** Give the
  reader enough concrete state to commit to a specific prediction (a
  status code, row count, file contents or failing layer) using only
  what they already believe. Ask without leaking the outcome in the
  heading or lead-in, then place the observed result beside what the
  old model expected (`expected 1, saw 0`; `expected 3 calls, saw 27`).
  Never ask an unanswerable “guess what I'm thinking” question.
- **Earn the name, then rerun the broken input.** State the missing
  capability in plain words and name the concept that supplies it.
  Start the repair where the failure left you. Old servers may still
  hold connections. A file may already be overwritten. Say what a
  fresh start clears and what happens to work in progress. Replay the
  same input and show what changed before adding variants.
- **Show the good, bad and ugly through mechanics, not adjectives.**
  Cut labels such as “high availability” or “operational complexity.”
  Prove the **good** on the original broken input. State the **bad** as
  the bill paid even on a healthy day (disk space for both copies,
  running a control plane, tagging metrics by release). Show the
  **ugly** as the mechanism's own strength working as designed and
  harming the wider goal, paired with the observation that exposes it.

### Retell the chain without the name

Cover the concept's name and walk baseline, change, observation, repair
and check. For an intermediate reader, cover the name of the exception
to their trusted rule. If the explanation needs the word, the page
taught vocabulary, and a case with different names will defeat it.
Supply the missing cause instead of repeating the definition. A
searchable title may still name the concept upfront.

### Give the failure a look-alike

One failure teaches what happened. Two causes sharing one symptom teach
diagnosis. [Rule 5](../SKILL.md#the-model-and-the-eight-rules) uses a
near miss to choose between approaches. Here it separates causes. Build
the look-alike before writing the repair. Hold the symptom fixed and
change one hidden fact, then give the reader the one observation that
separates the causes and make them use it. The closer the twin, the
harder the reader has to think, so spend the effort finding a near
neighbour rather than a convenient one. [Question 19](#plan-the-change)
asks what other cause would produce the same symptom; this is that
answer on the page.

| Shared symptom | Two causes | What separates them |
| --- | --- | --- |
| [`141 141 0` from a quick search](storytelling-examples.md#open-later-for-an-intermediate-reader) | A whole archive, or one eight bytes short | Reading to the end makes `gzip` report the damage |
| [Timeout waiting for a connection](storytelling-examples.md#worked-example--the-sixth-copy) | Pools multiplied past the limit, or connections held too long | Open connections compared with the limit |
| [Name resolves but requests fail](storytelling-examples.md#worked-lesson--why-a-stable-name-can-still-fail) | The selector matches no Pod, or the matching Pods aren't ready | Compare the selector with Pod labels. If Pods match, check their readiness. |
| [900 payment attempts](storytelling-examples.md#is-the-extra-traffic-coming-from-customers-or-retries) | More customers, or repeated calls | Attempts per distinct payment key |
| [“Upload failed” message](worked-pass.md#when-the-same-symptom-has-two-causes) | Rejected for size, or the reply arrived late | The service record for that request ID |

When nothing observable separates the causes, say so and narrow the
claim instead of teaching guessing. Place the look-alike right after the
repair works, before the fresh rule hardens into a slogan. A rule that
also names the symptom it doesn't explain is one the reader can carry to
the next system.

### Hand the reader the next question

A lesson can end because the job is done. Stop on what the reader can
now do. If a real problem remains, hand it over. Both sides must hold:

- **End on a question the reader can already ask.** Point at what they
  can see is still wrong, in the story's own words rather than the next
  product's name. A reader who can guess how your next page opens has a
  story. One who cannot has been handed a syllabus. Avoid cliffhangers
  with no consequence inside the story world (“What if the region falls
  over too?”) and plain summaries that merely recap.
- **Answer before you name.** The receiving page restates what the
  reader just asked, shows why the familiar answer no longer holds, and
  only then names the new concept. At the front of a path, where no
  prior question exists, earn a believable working baseline first.

Compare the transition from
[chapter 7](storytelling-examples.md#7-the-repair-disappears-on-the-next-deployment)
to [chapter 8](storytelling-examples.md#8-agreement-with-git-still-permits-a-bad-outcome).
The controller can reproduce a mistake as reliably as a repair. Which
opening gives the next chapter a reason to exist?

> Progressive delivery solves this. Send a little traffic to the new
> version and compare the results.

Or start with the order that failed.

> The approved image matches Git. It also rejects valid orders. How
> could you catch that before every customer sees it?

The first opening starts from the answer, so the reader has no
expectation to test it against. The second stands alone. A reader
arriving from search can ask for evidence, and a reader following the
path can see why checking Git again won't supply it.

## Adapt the story to the reader and the page

<a id="calibrate-by-reader-level-and-page-shape"></a>
<a id="calibrate-for-beginners-and-intermediate-learners"></a>

Both audiences learn from the same facts, but they enter at different
points. The
[Bash worked draft](storytelling-examples.md#worked-draft--from-a-feature-note-to-a-story)
opens one feature both ways.

| Dimension | Beginner (first mental model) | Intermediate (upgrading a working model) |
| --- | --- | --- |
| Starting point | Small, hand-traceable working case; change one visible condition | Familiar working setup; skip known syntax and break the hidden assumption, ideally where the tool did its configured job and the wider goal still suffered |
| Stake | An ordinary task they can picture doing and getting wrong | A trusted rule of thumb whose hidden edge just caused harm |
| Turning point | Exposes a missing piece; cover the new term to check causal clarity | Exposes where a trusted rule stops; cover the exception name to check why |
| Look-alike | Short second case running the same check to a different outcome | Opens directly on the shared symptom and separates competing causes |
| Planning focus | Mainly questions 1–13 (add a failure from 14–20 only if hit immediately, such as mistaking a restart for recovery) | Heavy on questions 14–20 (guarantees, interactions and scaling back) |

On **dual-audience pages**, give beginners the earned opening and give
returning readers a readiness check or searchable subheading that lands
straight on the failure, decision rule or lookup.

<a id="adapt-causal-flow-by-page-shape"></a>

A lesson can follow the whole arc. **Every other page shape** keeps the
order set by its [shape contract](../SKILL.md#shape-specific-contracts),
which also says where a cause helps. Use cause and effect inside that
order, only where it changes a decision. A playbook earns its baseline
from expected behavior or the last known good state. A reference with no
story to tell still opens with its lookup answer.

## When a solution contributes to the failure

Yesterday's hero can make today's incident worse while doing exactly
what people asked it to do. Start with the job the mechanism actually
performs and the outcome the person cares about; look for three ways
they diverge. This section follows one mechanism on its own. The chain
where each hero's success creates the next hero's need is in
[seven trade-offs](#when-yesterdays-solution-becomes-todays-constraint).

- **Misunderstanding.** A supervisor restarts a crashing process; an
  operator sees it running and declares recovery while the same
  malformed input still crashes it. Replay that input safely before
  trusting the restart count.
- **Misuse.** An operator rolls back a bad release in the cluster while
  Git still declares the bad version; a drift controller restores it.
  Compare live and declared versions and fix the intended target first.
- **Overuse.** A team copies a multi-service release process onto a
  small internal script so every edit waits on duplicate approvals.
  Identify the risk each check owns, trial removing duplicates while
  keeping required controls, and compare lead time and escaped errors
  before keeping the change.

Notice how often the same strength that solved the first problem drives
the incident when conditions or instructions change:

| Mechanism | Intended job | Same strength causing harm | Signal to check |
| --- | --- | --- | --- |
| Retries | Survive brief blips | Multiply load on overload | Attempts per key |
| Caching | Cut read latency | Serve revoked access | Cache age vs revoke |
| Autoscaling | Handle load | Overload the database | Wait time vs copies |
| Argo CD | Stop config drift | Reapply bad Git state | Live vs Git commit |
| Terraform | Repeat setup | Spread bad config widely | Affected resources |

Use [questions 14–20](#plan-the-change) to test the solution under
pressure, picking the most revealing case for the lesson. Keep the
opening stake in view: would the person who asked for help agree that
the system now works?
[The retry storm](storytelling-examples.md#worked-example--the-retry-storm)
and [the sixth copy](storytelling-examples.md#worked-example--the-sixth-copy)
apply these questions end to end.

## When yesterday's solution becomes today's constraint

Use this table to find a plausible next question. Test the condition in
the last column against the case; these costs are possibilities, not a
mandatory sequence of technologies. Each row follows one hero into the
problem it hands on. For the ways a single mechanism's own strength
causes harm, see
[misunderstood solutions](#when-a-solution-contributes-to-the-failure).

| Hero | Problem solved | New problem introduced |
| --- | --- | --- |
| Containers | Inconsistent environments | Managing many copies |
| Kubernetes | Workload placement | Control plane operations |
| Helm | Repeated manifests | Debugging rendered configuration |
| Argo CD | Configuration drift | Reapplying a faulty Git config |
| Prometheus | Limited visibility | Series growth and storage costs |
| Distributed tracing | Following one request | Sampling gaps and overhead |
| Platform engineering | Repeated setup work | Owning exceptions and support |

A cost becomes a [handover](#hand-the-reader-the-next-question) only
once phrased as a question the reader could investigate. For Helm,
which values produced the unexpected setting in the rendered manifest?
For Prometheus, how many new series would a unique request ID create
as a label? For tracing, what evidence distinguishes a span that was
never emitted from one lost during collection or sampling?

## Replay the sequence

- **Beginner.** Pause before the solution. Can a reader name the missing
  capability and explain why the first repair no longer holds? Hide the
  previous lesson and optional case. Repeat from this page alone.
- **Intermediate.** Enter at the decision or symptom. Change one input.
  Can the reader predict a different outcome, distinguish the cause from
  a look-alike and check recovery? Try a case where the old method wins.
- **Editor.** Rebuild the [spine](#plan-the-change) from the finished
  text. Where only “also” or “and then” joins two steps, supply the
  cause, mark a branch or cut a step. Check that the opening problem
  reaches its answer. Cut scene setting before cutting mechanisms,
  checks or trade-offs. Recheck the time budget. In the handoff, show
  one change before and after, with the evidence used to check it.
  Distinguish a simulated read from user testing.

## Critic rubric

Authors self-review the final draft. Critics independently inspect the
assigned snapshot. Use **Pass** when the text and evidence support the
test, **Revise** for an observed gap, **Unverified** for missing evidence
and **N/A** only with a page-shape reason. For a collection, group
identical findings and identify the pages actually checked.

- **Starting point and stake.** Does the page run its own check on a
  working task, change one condition and run the same check again? Can a
  newcomer say why the old method worked and who is hurt now? For a
  lesson, pause before the explanation. Can the reader say what they
  would do next, which clue they trust and what they risk if wrong?
  Check that the technical trace settles that same decision. Look for
  missing prerequisites and an unfair account of the old method.
- **Cause and first repair.** Which changed condition explains the
  symptom? Check that the simpler repair works under the old condition
  and falls short under the new one. Find the observation that rules out
  a plausible look-alike, or a narrowed claim if nothing can.
- **Prediction and name.** Could the reader predict from the clues already
  on the page and compare the result with that prediction? Check that
  the need precedes the name and the chain stands with it covered.
- **Mechanism and view.** Trace an input through the responsible actor to
  the result. Each actor should act only on what it observes, and no
  diagram or constant may hide the decision. The reader's first and last
  sentences should differ by more than a tool's name.
- **Cost, failure and repair.** Are the benefit, the healthy-day cost and
  a reason to decline the tool shown on the case rather than described?
  Follow one failure from its live state through diagnosis and recovery.
  Check whether correct local behavior can still harm the wider system
  and what separates misuse from a fault in the tool.
- **Continuity and handover.** Does the opening case stay active through
  the recovery check? Remove the next chapter and see whether the
  promised result still holds. If the page hands over, it should end on
  a question the reader can ask, and the next page should answer it
  before naming a concept.
- **Standalone use.** Try a beginner's first task and a direct lookup
  without the shared application, preceding story or optional cases.
- **Transfer and economy.** Change one input and ask for a prediction
  within the time budget. Cut prose that adds no decision. Check that
  exercises let the reader attempt the task before seeing the answer.
  [Teach from the page](verification.md#teach-from-the-page) to see
  whether a lucky answer passes or a sound alternative fails.

For each gap, use the
[audit finding fields](../SKILL.md#revise-or-audit-an-existing-page).
Show the exact passage, the prediction a reader could reasonably make,
the evidence that settles it and the smallest repair. Replay that branch
after editing. For read-only work, specify the check without applying it.
A polished narrative cannot compensate for an incorrect mechanism,
unsafe action or missing prerequisite. Keep these findings open even if
every other row passes. Do not average them into a score.

**Calibration.** These verdicts show how the tests apply to the examples.

- The [adequate Service draft](storytelling-examples.md#adequate) passes
  the mechanism test for the mismatch. Transfer needs revision. With
  matching labels and zero ready Pods, repeating the suggested edit
  fixes nothing. Close the finding when a reader can choose the
  readiness check and explain why another selector edit has no effect.
- The [sixth copy](storytelling-examples.md#worked-example--the-sixth-copy)
  passes on the deciding fact. Startup connections, the limit of 100 and
  one lookup to each copy in turn all appear before the prediction.
  Revise if connection ownership appears only in the answer. Close the
  finding when the reader can point to the earlier line.
- The [retry storm](storytelling-examples.md#worked-example--the-retry-storm)
  passes prediction and naming. The reader predicts the call count before
  the reveal, and the idempotency key follows the timeout that calls for
  it. Revise if the concept arrives before the need or the cost is an
  adjective instead of a bill.
