<!-- markdownlint-disable MD013 -->
<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->

# Documentation governance house rules

This file defines **documentation governance** for the repository: ownership,
quality bar, review gates, and maintenance expectations.

It does **not** define the low-level schema for instruction files.
Instruction-file schema, naming, examples, validation, and migration live in
`.github/instructions/HOUSERULES.md`.

## Ownership boundaries

### Governance ownership

- `.github/documentation/house-rules.md` (this file) owns:
  - Documentation quality standards
  - Review and verification expectations
  - Role boundaries and accountability
- `.github/instructions/HOUSERULES.md` owns:
  - Canonical instruction filename convention
  - Instruction-file template and syntax requirements
  - Instruction-file migration policy

### Authoring responsibilities

- **Implementation docs**: owned by the agent/team changing behavior.
- **Doc-only requests**: owned by the current agent through the
  instruction-maintenance workflow.
- **Instruction-file changes**: governed by `HOUSERULES.md`; reviewed against
  this file's quality and verification bar.

## Documentation quality bar

All repository docs must meet these standards before merge.

### 1. Audience and doc type are explicit

- State intended audience.
- Keep one primary Diátaxis type per file (Tutorial, How-to, Explanation,
  Reference).
- If mixed content is required, split files and cross-link.

### 2. Verify before asserting

- Validate file paths and commands against the repository.
- If a claim cannot be verified, mark it `Pending Verification` and explain the
  blocker.
- Prefer source links over copied code excerpts.
- Citation style by doc type:
  - Default docs: use `path/to/file:line` when a precise location is needed.
  - Instruction docs in `.github/instructions/`: use durable citations from
    `.github/instructions/HOUSERULES.md` (`path/to/file.ext :: SymbolOrMethod`
    with heading/token fallback) and avoid line-number citations.

### 3. Metadata and freshness are maintained

- Include (or update) a `Last verified` header in edited Markdown files:

  ```markdown
  <!-- Last verified: YYYY-MM-DD against repo instructions -->
  ```

- When behavior changes, update related documentation in the same change or
  document why it is deferred.

### 4. Linting is mandatory

- Run `markdownlint-cli2` on every changed Markdown file.
- Fix violations or document why suppression is needed.

## Instruction docs in this governance model

Instruction files are still documentation artifacts, so they must satisfy this
governance bar.

- Scope/format details for instruction files are maintained in
  `.github/instructions/HOUSERULES.md`.
- Citation format for instruction files is explicitly governed by
  `.github/instructions/HOUSERULES.md` and is the exception to the default
  `path:line` preference in this file.
- Conflicts between instruction files must be resolved at review time.
- Instruction examples must be project-relevant and avoid unrelated stacks.

## Prohibited governance anti-patterns

- Monolithic "do everything" docs with mixed concerns and no clear audience.
- Conflicting guidance between global docs and scoped docs.
- Rules with no examples, no verification path, or unclear ownership.
- Merging documentation changes without lint or freshness metadata updates.

## Reviewer checklist for documentation governance

- [ ] Audience and Diátaxis type are clear.
- [ ] Ownership boundary is clear (especially for instruction docs).
- [ ] Assertions are verified or explicitly marked `Pending Verification`.
- [ ] `Last verified` metadata is present and current.
- [ ] `markdownlint-cli2` ran for changed Markdown files.
- [ ] No conflicting guidance with `.github/instructions/HOUSERULES.md`.

## Change maintenance expectations

- Keep this file focused on governance only.
- Do not add instruction filename rules or schema details here.
- If instruction standards change, update
  `.github/instructions/HOUSERULES.md` first, then reconcile this file only if
  governance policy changes.
