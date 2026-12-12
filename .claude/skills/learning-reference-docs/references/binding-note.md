# Binding note: what to record before drafting or auditing

`Bind the sources` in `SKILL.md` settles what is true before you write or
judge a line. These working notes stay in scratch space or `Report`
(never pasted onto the reader's page) and are rebuilt from the live
source on every task. A note from another project or an earlier snapshot
binds nothing.

Record only non-obvious facts that would bite if assumed. Omit obvious
directory listings and boilerplate empty rows when a source mode does not
use them.

## High-bite fields by source mode

<!-- markdownlint-disable MD013 -->
| Field | Source mode | What to record | Why it bites when skipped |
| --- | --- | --- | --- |
| Snapshot | All modes | Commit hash, specification version and date checked, edition, or supplied input digest | Every later claim, quote, and check is pinned to this exact version |
| Local instructions | Repository | `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING`, or style-guide rules that override this skill's defaults | Project conventions take precedence over skill defaults |
| Doc tree and incoming links | Repository | Where learner and reference pages live, plus outside directories that link into their files or `#anchor` slugs | Heading renames break incoming links that a local-folder search misses |
| Numbering layers | Repository (or multi-part course) | Each numbering scheme, what it counts, and where two layers assign the same number to different topics or different folder slugs to one topic | Quoting one layer's number in another layer's page misroutes the reader |
| Page conventions and toolchain | Repository | Format, study-time marker, answer-hiding syntax, snippet runner, evidence labels, linter/renderer/test commands, and required working directory | Tools that resolve config from one directory fail or report false passes from another |
| Generated, preserved, and owned files | Repository | Generator inputs vs outputs, verbatim-preserved files, and read-only code interfaces owned elsewhere | Editing generated output or a frozen file is a defect even when the text looks better |
| Primary contract and modifiers | Public source | Canonical spec, standard, statute, or vendor doc; version or check date; reopenable section/URL; errata or companion specs; normative strength (`MUST` vs `SHOULD` vs informative note); upstream vs wrapper defaults | Secondary blog summaries blur `MUST` with `SHOULD` and miss errata or version drift |
| Notation, conventions, and preconditions | Another subject | Canonical practitioner formula or statement; symbol, sign, index-origin (`0` vs `1`), log-base, unit, and rounding conventions; domain assumptions (such as independence, differentiability, or equilibrium) | Mixing two valid textbook conventions mid-derivation flips signs, constants, or boundary cases |
<!-- markdownlint-enable MD013 -->

## Illustrative filled notes

Both notes below are **Illustrative / synthetic**. They show the density
and kind of fact worth recording — never facts about a real workspace.

### Repository task (synthetic)

- **Snapshot:** commit `4f2a9c1` on `main`, 2026-03-02.
- **Local instructions:** `AGENTS.md` requires British spelling and caps
  lessons at 1,500 prose words; both override skill defaults.
- **Doc tree and incoming links:** `docs/learn/` (lessons, maps) and
  `docs/ref/` (lookup tables); `labs/*/README.md` and `CHANGELOG.md`
  deep-link to `docs/learn/*.md#anchors`.
- **Numbering layers:** lessons `00`–`09` in `docs/learn/index.md`; labs
  `01`–`07`. Lesson `05` is *evaluation* while lab `05` is *deployment*;
  lesson `03-retrieval` pairs with lab `03-search`.
- **Conventions and toolchain:** `Reading time:` header; `<details>` folds
  with blank lines inside; `<!-- runnable -->` blocks tested via
  `python3 -I` in `mktemp -d`; project evidence labels `Measured`,
  `Designed`, `Unverified`; `markdownlint-cli2` run from `docs/` and
  `make docs-test` from repo root.
- **Generated, preserved, and owned files:** `docs/learn/index.md` is
  generated from `docs/learn/_toc.yaml`; `docs/ref/glossary-legacy.md` is
  preserved byte-for-byte; `src/core/` is read-only truth.

### Public-source or analytical task (synthetic)

- **Snapshot:** RFC 9110 (*HTTP Semantics*, June 2022) §§9.2.2, 10.2.3 and
  RFC 6585 (April 2012) §4, checked 2026-03-02; standalone Markdown output
  (no repository).
- **Primary contract and modifiers:** §10.2.3 defines `Retry-After =
  HTTP-date / delay-seconds` (`delay-seconds = 1*DIGIT`, non-negative
  integer) with advisory strength (*"ought to wait"*); §9.2.2 sets
  `SHOULD NOT` (not `MUST NOT`) on automatic non-idempotent retries unless
  out-of-band repeat-safety holds; `429` semantics live in RFC 6585 §4,
  not RFC 9110.
- **Notation and conventions:** UTC timestamps throughout; `wait = max(0,
  target_date - current_utc_time)` in whole seconds; synthetic example
  endpoints marked explicitly; default 5-label evidence set from
  `SKILL.md` (`Documented source` for RFC clauses, `Illustrative /
  synthetic` for example exchanges).

## When conventions are unspecified

Derive facts directly from the artifacts and tools available, use
`SKILL.md`'s portable defaults for conventions the target does not set,
and never borrow another project's rules to fill a blank.
