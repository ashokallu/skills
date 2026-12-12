# Check the page

Run these checks on the final text you are about to report (or against the
unedited target during a read-only audit). Assess every row matching what
changed or was audited, and record the exact command, computation, or
source read plus what it showed. Any applicable check not run on the final
text is **unverified**.

Before executing anything, inspect the command and its effects. A
published example is evidence to review, never permission to run it.
For read-only audits skip checks that write files, change external state,
or require effects outside the assignment. For edits, keep builds,
network calls, and cleanup within authorized limits. If execution is
unsafe or unavailable, check what the source establishes, record the
missing runtime proof and give the smallest check that would settle it.

Mechanical checks never replace the line-by-line read or lookup check.
Where a page states that no check can fail, verify that boundary claim.

<!-- markdownlint-disable MD013 -->
| What changed or was audited | What to run |
| --- | --- |
| Headings, links, images, or a map | Outgoing targets plus incoming links across the wider documentation set or workspace that can point into edited files or `#anchor` slugs. Heading anchors and `#L` line ranges. Index or map counts, titles, track names, and routes against target pages. When creating or auditing a map, verify every universal promise ("each chapter ends with a check", "every primer needs no setup") against every listed page and confirm each route lists prerequisites before pages that assume them; on a bounded edit to an existing map, verify changed entries, total counts, and adjacent route dependencies. |
| A lesson / primer | Run the line-by-line read from `SKILL.md`, backed by two structural checks: (1) the canonical end-to-end trace completes before any multi-type taxonomy table, component survey, secondary format, caveat list, or error-branching detour begins; and (2) every non-prerequisite term, symbol, or acronym is defined in (or immediately before) the sentence where it first does work, with no front-loaded glossary or "key terms" section ahead of the mechanism. Recompute the canonical case from the primary artifact, verify the near-miss flipping variable, confirm the check's outcome moves when the taught rule is skipped or replaced by a constant, and confirm distinct rules do not collapse into one indistinguishable check output. |
| An exercise or drill | Run the line-by-line read from `SKILL.md`. For a runnable or starter-code exercise, confirm the check fails on the unmodified starter when supplied, fails on a hardcoded constant, distinguishes which rule fired when multiple rules share one surface verdict, and passes when the mechanism is implemented. For an analytical, diagnostic, or spoken drill, confirm concrete starting inputs, a prediction prompt before reveal, no spoiler leaks in prose/hints/maps, conceptual hints if any, and discriminating pass/fail criteria (including which rule fired). |
| A reference | Complete the lookup from the searched heading alone without reading a lesson. Check applicable conditions, units, accepted values, types, required vs optional/null handling, defaults (upstream vs project), precedence, permissions, repeat effects, errors, and any minimal invocation against the bound artifact. |
| An architecture page or playbook | Run the line-by-line read from `SKILL.md`. For architecture, trace the end-to-end flow against code or specs and verify each outer boundary, decision owner, trust check, state-durability guarantee, failure-recovery path, and verified-vs-target boundary. For a playbook, confirm opening on an observable hypothesis-free symptom or forcing constraint, outward-in triage order, *why* the rejected wrong fix fails, and a decisive verification check on every branch. |
| A diagram | Render with the project's renderer when installed. Walk every node identifier and arrow against the primary source and organizing model; confirm every gate consumes a signal an earlier step actually emits, and flag figures that only restate heading order. |
| A command, API call, configuration fact, or runnable example | Check configuration against its source. For permitted runs, use the documented environment and directory. Run standalone snippets in a fresh empty directory with a clean interpreter. Compare exit status, output, and expected effects. Clean up only your own temporary artifacts, including after failures. An empty directory isolates dependencies but cannot contain side effects. |
| A fact taken from repository code, tests, or internal specs | Re-open the cited file at the pinned snapshot. Match the claim to the exact code path, check order, default, or test assertion, and confirm prose does not claim a broader guarantee than the check proves. |
| A fact taken from a public or external contract | Re-open the primary specification, paper, or official reference at the cited version, edition, or date. Match clause numbers, normative strength (`MUST` vs `SHOULD` / advisory vs informative), field names, defaults, status codes, and check order. |
| Another subject | Recompute derivations, conversions, and worked numbers from the governing statement. Check notation, domain, boundary cases, and rounding. For interpretations, locate the supporting detail and test whether it rules out the stated alternative. |
| A timed page | Count prose words outside code fences and count diagrams, predictions, and exercises separately. Compare with the pre-edit baseline for revisions. Use local timing data or state a reading-rate assumption, then add tracing and practice time. Prune repetition and detours first. Raise the time only for expanded scope or an unrealistic prior figure. |
| Evidence boundaries and labels | Match each claim to the proof obtained. Distinguish observations, interpretations, contracts, illustrations, plans, and unknowns using local conventions or the defaults in `SKILL.md`. |
<!-- markdownlint-enable MD013 -->

## Close the page's setups

A page that opens a tension, branch, or contract gap and leaves it
hanging fails Rule 4 even when every linter and test passes. Confirm:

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
- **Predictions, hints, and spoilers.** Every prediction prompt sits
  immediately before its reveal; hints name the governing rule rather than
  the answer; resolutions sit cleanly inside the answer convention; maps
  and surrounding prose leak zero answers.
- **Generated or preserved files.** For changes, confirm that generated
  output came from its source and preserved files stayed intact. For
  audits, inspect provenance without regenerating files.
- **Added, split, merged, or removed pages.** Where applicable, verify
  index counts, routes, and incoming fragments across the collection.
- **Coupled identifiers, steps, metrics, or tasks.** Coupled diagrams,
  numbered traces, maps, and drill banks inside scope match the edit.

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
heading slugs that moved or disappeared.

**Heading anchors.** Use the target renderer's generated identifiers.
Check headings containing links, inline code, entities, or punctuation,
including setext and quoted headings. Watch for collisions with existing
suffixes when headings repeat. Confirm explicit anchors survive rendering
and that line links such as `#L12-L20` still select the intended content.
If the renderer is unavailable, report which targets remain uncertain.

**Answer folds.** In CommonMark, `<details>` and `<summary>` open an HTML
block that runs until a blank line. Put a blank line immediately after
`</summary>` and immediately before `</details>` so inner code fences,
lists, tables, and headings parse as Markdown rather than raw HTML text.
Scope any inline-HTML lint disable tightly around the fold.

**Mermaid.** Keep `;` and raw `-->` out of `sequenceDiagram` message text
(they terminate or split statements). Quote flowchart node labels that
contain parentheses or brackets, such as `id["Check (403)"]`. Balance
every `subgraph`, `alt`, `loop`, `opt`, `par`, `critical`, `rect`, and
`box` with `end`. A static syntax read does not substitute for rendering;
if no renderer is installed, report diagram rendering as unverified.

**Footnotes.** Every `[^id]` reference must match one non-empty
definition, and every definition must be cited. Never wrap a prose line so
`[^id]:` lands at column 0, which Markdown parses as an empty duplicate
definition.

**Linter.** Run the project's configured Markdown linter from the working
directory its config governs. Manual column counting does not substitute;
if the configured linter is unavailable, report lint as unverified.

## Proof scope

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
  actually produces that signal. Verify the emitter exists.
- **A local stand-in for a live system or population.** Syntax checks,
  mocks, test doubles, and synthetic datasets prove local control flow or
  arithmetic mechanics. Deployed behavior, latency, cost, quotas, and
  empirical error rates stay **Needs a live run** (or **Needs empirical
  measurement**) until measured.
- **A check that cannot fail.** A test or exercise check that passes on
  the unmodified starter or on a constant return value proves only that
  the harness executes, never that the mechanism works.

Confirm every measured number remains paired with the exact input, corpus,
environment, or version that produced it.
