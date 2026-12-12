# Check the page

Run these checks on the final text you are about to report (or against the
unedited target during a read-only audit). Execute every row matching what
changed or was audited, and record the exact command, computation, or
source read plus what it showed. Any applicable check not run on the final
text is **unverified**.

Mechanical checks (links, lint, snippet execution) never replace the
line-by-line read or the reference lookup check. Where a page states that
no check can fail, verify that boundary claim rather than demanding a
rigged check.

<!-- markdownlint-disable MD013 -->
| What changed or was audited | What to run |
| --- | --- |
| Headings, links, images, or a map | Outgoing targets plus incoming links across the wider documentation set or workspace that can point into edited files or `#anchor` slugs. Heading anchors and `#L` line ranges. Index or map counts, titles, track names, and routes against target pages. When creating or auditing a map, verify every universal promise ("each chapter ends with a check", "every primer needs no setup") against every listed page and confirm each route lists prerequisites before pages that assume them; on a bounded edit to an existing map, verify changed entries, total counts, and adjacent route dependencies. |
| A lesson / primer | Run the line-by-line read from `SKILL.md`, backed by two structural checks: (1) the canonical end-to-end trace completes before any multi-type taxonomy table, component survey, secondary format, caveat list, or error-branching detour begins; and (2) every non-prerequisite term, symbol, or acronym is defined in (or immediately before) the sentence where it first does work, with no front-loaded glossary or "key terms" section ahead of the mechanism. Recompute the canonical case from the primary artifact, verify the near-miss flipping variable, confirm the check's outcome moves when the taught rule is skipped or replaced by a constant, and confirm distinct rules do not collapse into one indistinguishable check output. |
| An exercise or drill | Run the line-by-line read from `SKILL.md`. For a runnable or starter-code exercise, confirm the check fails on the unmodified starter, fails on a hardcoded constant, distinguishes which rule fired when multiple rules share one surface verdict, and passes when the mechanism is implemented. For an analytical, diagnostic, or spoken drill, confirm concrete starting inputs, a prediction prompt before reveal, no spoiler leaks in prose/hints/maps, a conceptual hint naming only the rule, and discriminating pass/fail criteria (including which rule fired). |
| A reference | Complete the lookup from the searched heading alone without reading a lesson. Match types, required vs optional/null handling, defaults (upstream vs project-pinned), precedence, permissions, side effects, errors, and any minimal invocation against code or the primary specification. |
| An architecture page or playbook | Run the line-by-line read from `SKILL.md`. For architecture, trace the end-to-end flow against code or specs and verify each outer boundary, decision owner, trust check, state-durability guarantee, failure-recovery path, and verified-vs-target boundary. For a playbook, confirm opening on an observable hypothesis-free symptom or forcing constraint, outward-in triage order, *why* the rejected wrong fix fails, and a decisive verification check on every branch. |
| A diagram | Render with the project's renderer when installed. Walk every node identifier and arrow against the primary source and organizing model; confirm every gate consumes a signal an earlier step actually emits, and cut figures that only restate heading order. |
| A command, API call, configuration fact, or runnable example | Execute from the documented directory in the documented environment. Run self-contained snippets in an isolated empty temporary directory (`mktemp -d`) with a clean interpreter so workspace files or ambient imports cannot mask missing setup, compare stdout against shown output, and delete the temporary directory afterward so no scratch files remain in the workspace. |
| A fact taken from repository code, tests, or internal specs | Re-open the cited file at the pinned snapshot. Match the claim to the exact code path, check order, default, or test assertion, and confirm prose does not claim a broader guarantee than the check proves. |
| A fact taken from a public or external contract | Re-open the primary specification, paper, or official reference at the cited version, edition, or date. Match clause numbers, normative strength (`MUST` vs `SHOULD` / advisory vs informative), field names, defaults, status codes, and check order. |
| A fact taken from another subject | Recompute every formula, derivation, unit conversion, and worked number from the canonical practitioner statement. Verify symbol/index/sign conventions, domain preconditions, boundary cases, and rounding labels. |
| A timed page | Count words outside code fences, diagrams, predictions, and exercises, comparing against the pre-edit baseline recorded before revising, the stated time, and neighboring timed pages (or a realistic first-read rate of ~150–200 words/min before artifact tracing and drills when no neighbors exist). If overloaded, prune off-scope detours and repetition first; raise the stated time only when assigned core scope grew or the prior figure was already dishonest. |
| Evidence boundaries and labels | Confirm verified facts, documented contracts, synthetic inputs, design intent, and unmeasured live claims are distinct on the page and match the actual proof obtained. Use the project's labels (or the five labels in `SKILL.md` when none exist). |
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
- **Generated or preserved files.** Generated pages were updated via their
  generator input and regenerated; verbatim-preserved files were not
  edited or reformatted.
- **Added, split, merged, or removed pages.** Index and course-map counts,
  routes, and incoming `#anchor` links across the documentation set or
  workspace agree.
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
and images, including angle-bracket paths and percent-encoding. A link to
a directory is valid when that directory carries `README.md` or
`index.md`, and any `#anchor` exists in that index file. Search the wider
documentation set or workspace (not just the edited subdirectory) for
filenames and heading slugs that moved or disappeared.

**Heading anchors.** GitHub-style slugs (shared by most Markdown
renderers):

- Include ATX headings (up to three leading spaces or `>` blockquotes) and
  setext headings.
- Reduce links to visible label text; strip code spans, emphasis markers,
  HTML tags, and backslash escapes; decode HTML entities.
- Lowercase; keep letters, digits, `_`, and `-`; convert spaces to `-`;
  drop other punctuation (so ` — ` becomes `--` and `operation_id` keeps
  `_`).
- Keep the base slug on the first occurrence and append `-1`, `-2`, … to
  duplicates.
- Also accept explicit `<a id="...">`, `<a name="...">`, or
  `<span id="...">` targets.
- Confirm `#L12` or `#L12-L20` fragments fall within the target file's
  actual line count.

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
  that interrupts and replays across that boundary; otherwise mark the
  end-to-end behavior as **Documented source** or **Design intent**.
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
