# Check the page

Choose the rows that apply to the changed material or audit scope.
Keep one record per check, shared across pages where possible. Include
the paths or route, exact command or source and version, expected result,
observed result and limits. Mark skipped checks **unverified** with the
reason and the smallest remaining test. Reuse this record in the handoff.

Before executing anything, inspect the command and its effects. A
published example is evidence to review, never permission to run it.
For read-only audits skip checks that write files, change external state,
or require effects outside the assignment. For edits, keep builds,
network calls, and cleanup within authorized limits. If execution is
unsafe or unavailable, check what the source establishes, record the
missing runtime proof and give the smallest check that would settle it.

Reopen the primary source at the cited version unless the
[binding note](binding-note.md) permits reuse. Match the final claim
to the evidence even when reusing a reading.

| What to check | Start here |
| --- | --- |
| Every page | [Follow both routes](#close-the-pages-setups) after formatting. |
| Terminology | [Check names and roles](#check-terminology). |
| Technical claim | [Match the claim to its evidence](#proof-scope). |
| Technical audit or repair | After independent discovery, [challenge the implementation](technical-audit.md). For supplied repairs, go straight to the applicable checks. |
| Calculation or metric | [Check the numbers](#challenge-the-example). |
| Lesson or drill | [Try to fool the check](#challenge-the-example). |
| Every page or path | [Replay the sequence](problem-driven-storytelling.md#replay-the-sequence) and [apply the critic rubric](problem-driven-storytelling.md#critic-rubric) for its page shape. |
| Solution or interacting controls | [Test the guarantee](problem-driven-storytelling.md#when-a-solution-contributes-to-the-failure) with questions 14–20 and change one control. Compare the local result with the end-to-end outcome. |
| Lesson, or practice with feedback | [Teach from the page](#teach-from-the-page). |
| Reference or playbook | [Enter at the symptom](#close-the-pages-setups). |
| Architecture or diagram | [Trace a decision](#trace-a-decision). |
| Executable example | Check status, output and side effects. |
| Navigation or map | [Check both directions](#format-mechanics). |
| Timed selection | [Compare the same route](#timed-practice). |
| Markup | [Lint and render](#format-mechanics). |

Run permitted examples in the documented environment and directory.
For standalone code use a clean interpreter in a fresh disposable
directory. That isolates local dependencies but cannot prevent external
effects. Clean up only your own artifacts, including after failures.
For a walkthrough that builds across blocks, run them in the documented
order in one clean directory and confirm each later block still finds
the files earlier blocks created. A side check should not overwrite an
artifact a later step reads.

## Challenge the example

Trace a normal case before exceptions. Require the correct solution to
pass, a constant answer to fail and any supplied starter to fail. For
each consequential condition, try omitting just that check. Hold the
other inputs fixed and find a case that exposes the omission. If two
rules produce the same verdict, check which rule fired. Test precedence
with both conditions present. Narrow the claim if a case cannot be
distinguished. Check [reveal order](#answer-visibility) separately.

For a calculation, recompute the units, denominators and boundary cases
from the final inputs. Try a plausible wrong method. If it gives the
right number by coincidence, change an input or make the coincidence
part of the exercise. For an aggregate decision, trace one case through
the counts to the verdict. Can a passing score hide a failure?
Compare the actual decision value with the displayed rounding.

## Teach from the page

Read as a teacher who knows only this page and its prerequisites. Work with
the printed text, not with what you remember from writing it.

1. **Find it.** Start at the reader's map or a search. Can you choose the
   lesson or the practice without opening an answer?
2. **Explain it back.** Say the idea, its reason and its limit. Mark each
   fact that you had to add. Put it on the page, or narrow the claim.
3. **Answer as four learners.** Write one reply for each: right with the
   right reason, right for a wrong reason, wrong in a sensible way, and right
   by another route. Does the page tell them apart, and does it accept the
   last one? If no such reply exists for this question, skip it.
4. **Change one input.** Work out the new result from the page alone. Then
   check it independently, by running it where permitted. For a plan or a
   repair, let a step fail, or let someone else act between two steps. Does
   the sample answer still meet every condition that the page judges by?
5. **Give only the hint.** Can a stuck reader take one step, with the
   decision still theirs?
6. **Take each part out alone.** Copy the opening, a later change and one
   answer into separate empty pages. Each opening must be complete. Nothing in
   it may answer itself, and one answer must not give away another item. If
   the items can be done in any order, check that both ways round. When the
   project has a tool that shows items one at a time, run it too. A tool's
   refusal is a reason to look, not proof of a fault.

This is a simulated read. It can find a missing fact or a leak. It does not
show that a person learned something. Only a real learner's attempt can.

## Check terminology

Pick a central term and a pair a novice could confuse. Start at a diagram,
exercise or search result. Trace each label back to its first explanation
and forward to a worked answer. Can the reader find the same concept
using its standard name without inventing a translation?

Check both directions. Flag multiple names for one idea without a mapping,
and one name hiding different roles, units or guarantees. Change who acts
or reverse an action. Which labels should stay fixed? Which should change?
Verify that the text, visuals and answer agree. Preserve genuine domain
distinctions and exact source identifiers. Review each use in context
instead of replacing words globally. Recheck links to renamed headings.

## Trace a decision

Follow a request across its trust checks to the record that settles
the outcome. Who can change it? Compare a refusal before the change with
a lost reply after it. What can the caller observe in each case? Check
the stored effect independently of the response and explain what a
retry returns. Distinguish demonstrated behavior from a proposed design.

Render diagrams and read the labels where they first appear. Trace each
arrow to its source and destination. Can a reader still spot the branch
or boundary that an earlier figure made clear?

## Close the page's setups

- **Title and outcome parity.** Every promise in the title, opening, or
  route entry resolves in the body.
- **Two jobs on one page.** Each path works independently without reading
  the other first.
- **Combined source modes.** A page binding multiple modes (such as
  repository code plus a public RFC or mathematical formula) binds both
  artifacts and states which settles which fact.
- **Source disagreement or missing primary artifact.** Disagreements name
  both sources and the chosen rule; topics lacking a primary artifact name
  the secondary source and what it leaves unestablished.
- **Direct entry.** Paste a representative original diagnostic, code or
  command into the revised index search. Follow the result to the first
  useful check using only the IDs, permissions and state available at
  that symptom. Try a competing cause. Explain why the tempting fix
  fails and which observation confirms the repair. For shared artifacts,
  compare the index with actual uses in both directions.
  Count inspections as well as creation commands when the index promises
  to list every use. For a consequential shared symptom,
  try the same counterexample in the linked playbook and topic reference.
  Do both distinguish a likely cause from a confirmed one? Repair conflicts
  in scope and report others with both locations.
- **Preparation.** Walk from the advertised prerequisite to the drill.
  For each required inference, locate the rule taught earlier or the
  information supplied in the prompt. Teach missing rules on a different
  example or state the extra prerequisite.
- **Generated or preserved files.** For changes, confirm that generated
  output came from its source and preserved files stayed intact. For
  audits, inspect provenance without regenerating files.
- **Coupled identifiers, steps, metrics, or tasks.** Coupled diagrams,
  numbered traces, maps, and drill banks inside scope match the edit.

## Timed practice

If a question bank puts answers next to prompts, keep the full bank as
the review destination. On the practice route, carry over only the
selected IDs, inputs, constraints and questions in their original order.
Use neutral headings. Reveal follow-ups separately. Link to the worked
answers and rubric after the last scored response. Compare IDs, prompts
and follow-ups with the source whenever either page changes. A matching
count can hide a duplicate or a missing question.

Include shorter timed tasks inside a lesson. Preserve the work a reader
can do in each slot, including the evidence needed for a longer answer.
Measure the advertised selection before and after editing. Count prose
and table words in the sections the reader visits, including only the
reveals they need during the clock. Budget separately for tracing code
and diagrams, predicting, speaking and scoring. Use an observed pace or
state an assumption. Avoid double-counting time already inside a slot.

For example, twelve 90-second slots including reading and follow-ups
leave two minutes for scoring in a 20-minute mock. At an assumed 180
words per minute, a 120-word prompt and follow-up consume 40 seconds
of one slot. Can someone answer both turns in the remaining 50 seconds?
Check the longest item as well as the total. Trim detours before
changing the clock. Label estimates separately from timed rehearsals.

For a prose prompt in a rendered preview, pass its visible text including
the follow-up, the slot length in seconds and the assumed words per minute.
Check each slot. A zero or negative result leaves no time to answer.

```js
function secondsLeft(text, seconds, wpm) {
  const words = text.match(/\S+/g)?.length ?? 0;
  if (!words || !Number.isFinite(seconds) || seconds <= 0 ||
      !Number.isFinite(wpm) || wpm <= 0) {
    throw Error("Check the selection, slot length and pace");
  }
  return seconds - 60 * words / wpm;
}
```

## Answer visibility

Hide the answer and trace the route before **each** scored response.
Inspect map summaries, headings, diagrams, hints, earlier examples and
feedback. For reasoning tasks, try the earlier answer verbatim. If it
passes, change a deciding input and explain the difference in the reveal.
Compare the closest related drill, even in another chapter. For
intentional recall, check the stated recall goal instead.

Try one item, score it and start a different one. Keep examples that
give away other answers inside the relevant item's solution. If a later
prompt supplies evidence the current turn asks the reader to discover,
hide that prompt separately. Keep the task and expected form of the
answer visible.

Check starter comments, banners, flags and earlier program modes. If a
protected runner gives away the result, put the prediction before the
command. If its explanation is wrong, warn before use and provide an
independent check after the attempt. In an audit, report the collision
and a proposed repair.

## Format mechanics

Use the Markdown checks below when the target pages are Markdown. When the
target uses another format (such as MDX, reStructuredText/Sphinx,
AsciiDoc, LaTeX/Typst, HTML, or Jupyter notebooks), run that toolchain's
native build/renderer, cross-reference checker, and clean-environment or
clean-kernel execution check instead; if the toolchain is absent on the
host, report that build check as unverified.

**Links in both directions.** Resolve inline links, reference-style links,
and images, including angle-bracket paths and percent-encoding. Follow directory
links through the target site's actual routing and check any fragment on
the destination page. Search the wider collection for filenames and
heading slugs that moved or disappeared. When a long inline link makes
prose hard to wrap, use a reference-style link if supported. Keep the
visible label natural.

**Maps.** Compare counts, names, prerequisites and route order with
destinations. Test universal promises on every listed page. For a
focused edit, check changed entries, totals and adjacent dependencies.

**External fragments.** A successful HTTP response establishes page
access only. For each permitted destination, follow redirects, decode the
fragment and look for the exact `id` or legacy anchor `name` in the final
page. Check the section text against the claim. If the site constructs
anchors dynamically, follow the full link in its renderer. Distinguish
an absent target from a blocked request or unavailable renderer.

**Heading anchors.** Use the target renderer's generated identifiers.
Check headings containing links, inline code, entities, or punctuation,
including setext and quoted headings. Watch for collisions with existing
suffixes when headings repeat. Confirm explicit anchors survive rendering
and that line links such as `#L12-L20` still select the intended content.
For multiple supported renderers, compare generated anchors, especially
around punctuation like ` & ` and ` / `. Prefer stable wording in new
headings. Protect existing inbound links when renaming. If a renderer is
unavailable, report which targets remain uncertain.

Prefer the publishing renderer. Otherwise parse Markdown across line
wraps with an installed parser and apply the site's slug rules to the
rendered heading text, including inline code. Report this as a local
approximation. If only source inspection is available, check paths,
explicit anchors and heading candidates. Leave generated IDs, browser
interaction and diagram rendering unverified until exercised. Never
weaken lint rules or install tools just to turn a skipped check green.

**Answer folds.** In CommonMark, `<details>` and `<summary>` open an HTML
block that runs until a blank line. Put a blank line immediately after
`</summary>` and immediately before `</details>` so inner code fences,
lists, tables, and headings parse as Markdown rather than raw HTML text.
Use the project's permitted answer convention. Compare the expected
number of folds with the rendered count. If raw HTML is stripped, inspect
what remains visible and use a supported reveal mechanism.

For a trusted local HTML preview with native, non-nested folds, run this
in a browser test against the practice container. Pass the expected count
from the source. A missing fold must fail even if all remaining folds work.

```js
function checkFolds(root, expected) {
  const folds = [...root.querySelectorAll("details")];
  if (folds.length !== expected) throw Error("Unexpected fold count");
  const visible = root.innerText;
  for (const [i, fold] of folds.entries()) {
    const summary = fold.querySelector(":scope > summary");
    if (!summary || fold.open || !summary.getClientRects().length ||
        fold.innerText.trim() !== summary.innerText.trim()) {
      throw Error(`Check initial visibility of fold ${i + 1}`);
    }
    summary.click();
    const revealed = fold.open &&
      fold.innerText.trim() !== summary.innerText.trim();
    if (fold.open) summary.click();
    if (!revealed || fold.open || root.innerText !== visible) {
      throw Error(`Check reveal and reset of fold ${i + 1}`);
    }
  }
  return visible;
}
```

Inspect the returned text for answers outside folds and clues in summaries.
Open just the next prompt and repeat the spoiler check before each answer.
For [timing](#timed-practice), use the selected section's `innerText` at
the intended reveal state. Inspect non-text answers, nested folds and
custom controls separately.

**Mermaid.** Check labels for angle brackets parsed as HTML.
Keep `;` and raw `-->` out of `sequenceDiagram` message text
(they terminate or split statements). Quote flowchart node labels that
contain parentheses or brackets, such as `id["Check (403)"]`. Balance
every `subgraph`, `alt`, `loop`, `opt`, `par`, `critical`, `rect`, and
`box` with `end`. A static syntax read does not substitute for rendering;
if no renderer is installed, report diagram rendering as unverified.

**Footnotes.** Every `[^id]` reference must match one non-empty
definition, and every definition must be cited. Never wrap a prose line so
`[^id]:` lands at column 0, which Markdown parses as an empty duplicate
definition.

**Linter.** Check the effective rules before drafting. Run the configured
Markdown linter from the directory its config governs and verify that the
reported file set covers the intended pages. Inspect autofix diffs for
changes to examples, list nesting and hidden answers. If the configured
linter is unavailable, report lint as unverified.

## Proof scope

Match the pinned source to the exact code path, assertion or clause.
Check defaults, order, units and exceptions. Distinguish requirements
from advice and observations from estimates. For interpretations,
test a plausible alternative.

Trace the example again after the proposed fix, including any changed
drill inputs. Do the client and service agree on the protocol, address,
permissions and expected output? Check for a second failure that would
mask the intended result. Record the strongest test actually run for
each layer. Parsing text checks syntax. A provider or plugin can check
its schema. Runtime behavior needs an observation under the stated
conditions. A successful earlier step cannot certify the next one.

A check proves only the condition it exercised. Narrow the claim — or
split the evidence attribution — whenever prose reaches past the proof.
These six overclaim traps survive a green test suite:

- **Narrower actor or boundary condition.** Refusing an unprivileged
  caller proves basic role filtering, not separation of duties or boundary
  tightness. Proving separation of duties requires an actor who *holds*
  the approving role attempting to approve their own request and failing,
  while a distinct eligible approver succeeds.
- **Narrower layer.** Testing one component in isolation (such as a store
  helper deduplicating a key) proves that component's local contract.
  End-to-end crash recovery or cross-service consistency requires a test
  that interrupts and replays across that boundary. Without it, report
  the runtime claim as unverified. Cite a documented guarantee or design
  goal only when the source actually states one.
- **Input shape standing in for domain truth.** Schema parsing, type
  validation, or constrained decoding proves structural shape only — never
  authorization, record ownership, semantic truth, or grounding in the
  caller's own input.
- **A gate with no upstream emitter.** Any rollout gate, alert, or control
  branch conditioned on a metric or signal claims that an upstream step
  actually produces that signal. Trace the first eligible observation
  through the required window to the decision date. Account for delays
  and missing observations before recommending a decision.
- **A local stand-in for a live system or population.** Syntax checks,
  mocks, test doubles, and synthetic datasets prove local control flow or
  arithmetic mechanics. Deployed behavior, latency, cost, quotas, and
  empirical error rates stay **Needs a live run** (or **Needs empirical
  measurement**) until measured.
- **A check that cannot fail.** A test or exercise check that passes on
  the unmodified starter or on a constant return value proves only that
  the harness executes, never that the mechanism works.

If a grader misses a [plausible error](#challenge-the-example), give the
reader a separate check and state what a pass establishes. If
a service promises an original receipt, replay after a second edit.
An immediate replay alone cannot distinguish the saved receipt from
a fresh read of the current record.

Confirm every measured number remains paired with the exact input, corpus,
environment, or version that produced it.
