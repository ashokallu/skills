# Binding note: what to record before drafting or auditing

`Bind the sources` in `SKILL.md` settles what is true before you write or
judge a line. Keep the evidence in working notes or the report.

Reuse a prior check only when the artifact and relevant dependencies
match by revision or digest and the claim, context and assumptions still
apply. Record the original locator and what you compared. An unchanged
lesson alone says nothing about its sources. Reopen changed, disputed,
mutable or high-impact contracts. If you cannot verify the match, follow
the skill's rules for unavailable evidence. Rerun affected tests on the
final text.

Record the facts that affect a decision or check. Skip irrelevant fields.

## Fields by source mode

<!-- markdownlint-disable MD013 -->
| Field | Source mode | What to record | What could go wrong |
| --- | --- | --- | --- |
| Snapshot | All modes | Commit plus any local input changes, specification version and date checked, edition, or supplied input digest | Every later claim, quote, and check is pinned to this exact version |
| Local instructions | Repository | `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING`, or style-guide rules that override this skill's defaults | Project conventions take precedence over skill defaults |
| Doc tree and incoming links | Repository | Where learner and reference pages live, plus outside directories that link into their files or `#anchor` slugs | Heading renames break incoming links that a local-folder search misses |
| Numbering layers | Repository (or multi-part course) | Each numbering scheme, what it counts, and where two layers assign the same number to different topics or different folder slugs to one topic | Quoting one layer's number in another layer's page misroutes the reader |
| Page conventions and toolchain | Repository | Format, study-time marker, answer-hiding syntax, snippet runner, evidence labels, linter/renderer/test commands, and required working directory | Tools that resolve config from one directory fail or report false passes from another |
| Generated, preserved, and owned files | Repository | Generator inputs vs outputs, verbatim-preserved files, and read-only code interfaces owned elsewhere | Editing generated output or a frozen file is a defect even when the text looks better |
| Primary contract and modifiers | Public source | Canonical spec, standard, statute, or vendor doc; version or check date; reopenable section/URL; errata or companion specs; normative strength (`MUST` vs `SHOULD` vs informative note); upstream vs wrapper defaults | Secondary blog summaries blur `MUST` with `SHOULD` and miss errata or version drift |
| Notation, conventions, and preconditions | Another subject | Canonical practitioner formula or statement; symbol, sign, index-origin (`0` vs `1`), log-base, unit, and rounding conventions; domain assumptions (such as independence, differentiability, or equilibrium) | Mixing two valid textbook conventions mid-derivation flips signs, constants, or boundary cases |
| Interpretation | Another subject | Exact passage or observation, context, competing readings and limits | A plausible inference gets reported as a fact |
<!-- markdownlint-enable MD013 -->

## Illustrative filled notes

These examples use invented tasks. Bind the actual sources afresh.

### Repository task (synthetic)

- **Snapshot:** commit `4f2a9c1` on `main`, 2026-03-02.
- **Local instructions:** `AGENTS.md` requires British spelling and caps
  lessons at 1,500 prose words.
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

### Public source (standalone lesson)

- **Source.** RFC 9110 (*HTTP Semantics*, June 2022), §§9.2.2 and
  10.2.3. The first governs automatic retries and the second gives
  the waiting advice and value grammar for `Retry-After`.
- **Decision.** A wait alone cannot justify replay. Check both exceptions
  to the client's `SHOULD NOT` for a non-idempotent method in §9.2.2.
  The [worked pass](worked-pass.md) supplies synthetic exchanges and a
  client policy. Neither establishes a deployed service's behavior.

### Another subject (standalone reference)

- **Supplied exercise, version 1.** “Average speed equals total distance
  divided by elapsed time. Travel 6 km in 20 minutes, then rest for 10
  minutes. Find average speed for the whole trip in km/h.”
- **Convention and check.** Elapsed time includes the stop. Convert
  `(20 + 10) / 60 = 0.5` hours, then compute `6 / 0.5 = 12` km/h. Using
  moving time alone gives `6 / (20 / 60) = 18` km/h and answers a
  different question. No repository or external source is needed.

## When conventions are unspecified

Derive facts directly from the artifacts and tools available, use
`SKILL.md`'s portable defaults for conventions the target does not set,
and never borrow another project's rules to fill a blank.
