<!-- markdownlint-disable MD013 MD060 -->
<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->

# Instruction file schema and naming house rules

This is the canonical standard for authoring and reviewing instruction files in
`.github/instructions/`.

## Scope ownership

- This file owns instruction-file:
  - Naming convention
  - Schema/template
  - Validation checklist
  - Migration policy
- Documentation governance quality bar is owned by
  `.github/documentation/house-rules.md`.

## Productivity and context requirements

Instruction files should help an agent get oriented quickly, not just restate
policy.

- Front-load file relationship and read order when another instruction file is
  the natural companion.
- Add quick-start guidance when the area has multiple entry points, common
  detours, or expensive mistakes.
- Make command surfaces explicit. If one command mirrors CI and another is a
  broader local hygiene task that mutates files, say so.
- Prefer current-state guidance over invented uniformity. If the repo has mixed
  naming, explicit exceptions, or split workflow surfaces, document that shape
  and tell the reader how to extend it safely.
- Avoid brittle inventory facts unless they are central to the task. Counts,
  version tables, and "all files do X" claims should either cite a source of
  truth or be omitted.

## Durable citations for instruction files

Instruction files in `.github/instructions/` must use stable citations that
survive routine edits.

### Citation policy

- Prefer `path + symbol` references for code:
  - Format: ``path/to/file.ext :: SymbolOrMethod``
  - Example:
    - `backend/internal/content/rest_service.go :: (*RESTService).RegisterRoutes`
    - `backend/internal/shared/ginmiddleware/etag.go :: (*ETagHandler).WithETag`
- Discourage `path:line` references in instruction files; line numbers drift and
  silently stale the guidance.
- If no stable symbol exists, use heading/section + unique token fallback:
  - Format: ``path/to/file.md :: "Section Heading" :: token "unique phrase"``
  - Example:
    - `docs/local-development.md :: "## Local URLs" :: token "health-check"`
- In a standalone template repository without application source, label
  illustrative `path :: Symbol` references as `Example:` rather than
  `Evidence:`, and replace them with verified live anchors upon adoption.

### Reviewer enforcement

- Reject new/updated instruction docs that use line-number citations for core
  guidance unless there is no practical symbol or heading fallback.
- Verify citations by checking symbol, heading, or token existence (for example,
  via repository search), not by trusting historical line offsets.

## Canonical naming convention

All new instruction files must follow:

`.github/instructions/<domain>-<topic>.instructions.md`

Rules:

- Lowercase only
- Kebab-case segments only
- One domain and one topic per file
- No mixed separators (`_`, `.`, camelCase) in `<domain>` or `<topic>`

### Valid filename examples

- `.github/instructions/backend-service-api.instructions.md`
- `.github/instructions/frontend-nextjs-pages.instructions.md`
- `.github/instructions/frontend-tailwind-components.instructions.md`
- `.github/instructions/e2e-playwright-tests.instructions.md`
- `.github/instructions/infrastructure-terraform.instructions.md`
- `.github/instructions/backend-typescript-sdk.instructions.md`

### Invalid filename examples

- `.github/instructions/terraform.infrastructure.instructions.md`
  - Invalid: reversed order and mixed separator
- `.github/instructions/backend_service_api.instructions.md`
  - Invalid: underscores
- `.github/instructions/frontendNextjs.instructions.md`
  - Invalid: camelCase and missing domain-topic split
- `.github/instructions/playwright-tests.md`
  - Invalid: missing `.instructions.md` suffix

## Required instruction-file template

Each instruction file must include these sections in order.

| Order | Section | Requirement |
|---|---|---|
| 1 | Purpose | 1-3 sentences describing what the instruction governs and why. |
| 2 | Scope | `applyTo` glob(s) in frontmatter and explicit path targeting in prose. |
| 3 | Read this with / Quick start | Required when the file complements another instruction or the area has multiple common entry points. |
| 4 | Required conventions | Clear Do/Don't rules using imperative language. |
| 5 | Current-state gotchas | Required when live repo exceptions or split workflows would mislead an agent. |
| 6 | Stack-specific examples | Use only examples from stacks the project actually uses (the files here cover Go, Next.js/Tailwind, Playwright, Terraform, and TypeScript). |
| 7 | Verification checklist | Concrete checks reviewers can execute. |
| 8 | Change and maintenance metadata | `Last verified` date and update expectations. |

### Canonical file skeleton

```markdown
---
description: One-sentence summary of the instruction file
applyTo: 'glob/pattern/**/*.ext, optional/second/glob/**'
---

<!-- Last verified: YYYY-MM-DD against repo instructions -->

# <Domain> <Topic> instructions

## Purpose

## Scope

## Read this with / Quick start

## Required conventions

### Do

### Don't

## Current-state gotchas

## Stack-specific examples

## Verification checklist

## Change and maintenance metadata
```

## Frontmatter requirements

- `description`: required, one clear sentence.
- `applyTo`: required unless the file is intentionally manual-only.
  - Use a comma-separated string.
  - Do not use YAML arrays.

### `applyTo` examples for this repo

Adjust each glob to the discovered directory layout.

- Go backend modules: `'backend/internal/**/*.go'`
- Go API services: `'backend/services/**/*.go'`
- Next.js/TypeScript UI: `'app/**/*.ts, app/**/*.tsx'`
- Tailwind-heavy components: `'app/components/**/*.tsx'`
- Playwright tests: `'e2e/**/*.spec.ts, e2e/**/*.ts'`
- Terraform: `'infrastructure/**/*.tf, infrastructure/**/*.tfvars, infrastructure/**/*.hcl'`

## Current-state rule

Instruction files must describe the current repository, not the repository the
author wishes existed.

- If the codebase has deliberate exceptions, document them and explain how to
  extend them safely.
- If naming is historically inconsistent, tell the reader to follow the
  surrounding package or module instead of silently normalizing it in docs.
- If CI and local helper commands differ in behavior, call out which one is the
  closest reproduction surface and which one is the broader convenience task.

## Valid and invalid instruction snippet examples

### Valid snippet example

```instructions
---
description: Standards for Go content datasource modules.
applyTo: 'backend/internal/content/**/*.go'
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->

# Backend content datasource instructions

## Purpose

Keep datasource, controller, and REST service boundaries explicit for Go content modules.

## Scope

- Applies to `backend/internal/content/`.
- Out of scope: `app/` frontend code.

## Required conventions

### Do

- Return domain sentinel errors from datasource boundaries.
- Keep HTTP translation in REST service layer.

### Don't

- Don't return Gin HTTP status codes from datasource methods.

## Stack-specific examples

- Go: map `types.ErrNotFound` to `404` in REST layer only.
- TypeScript: keep requester typing in `app/api/*` clients, not in Go services.

## Verification checklist

- [ ] Confirm `go test ./backend/internal/content/...` passes.
- [ ] Confirm error mapping exists only in REST handlers.

## Change and maintenance metadata

- Update `Last verified` on every substantive edit.
```

### Invalid snippet example

```instructions
# Generic coding tips

- Be clean.
- Use best practices.
- Add unit tests if needed.
- Use any web framework you prefer.
```

Why invalid:

- Missing frontmatter and `applyTo`.
- Missing required sections.
- Vague, unenforceable rules.
- Not project-stack-specific.

## Migration policy

Legacy instruction filenames may remain temporarily, but each must map to a
canonical target name.

### Required migration behavior

- New files must use canonical naming immediately.
- Existing legacy files may stay until touched by a real content update.
- On next substantive edit, rename to canonical form in the same change.
- Add/update references so reviewers can locate the canonical replacement.

### Example legacy mapping

- Legacy name (non-authoritative naming):
  - `.github/instructions/terraform.infrastructure.instructions.md`
- Canonical replacement name:
  - `.github/instructions/infrastructure-terraform.instructions.md`

Note:

- Do not treat `terraform.infrastructure.instructions.md` as authoritative naming.
- Do not modify a legacy file solely for naming cleanup unless doing an
  instruction maintenance pass.

## Prohibited anti-patterns

- Monolithic mixed-concern instruction files (multiple domains jammed together).
- Conflicting rules between global and scoped instruction files.
- Vague rules without enforceable examples.
- Examples from unrelated stacks/frameworks.
- Missing verification checklist.
- Missing or stale `Last verified` metadata.

## Reviewer checklist

- [ ] Filename follows `.github/instructions/<domain>-<topic>.instructions.md`.
- [ ] `description` and `applyTo` are present and valid.
- [ ] Required sections exist and are in canonical order.
- [ ] Companion files or read order are called out when another instruction file is needed for the same task.
- [ ] Quick-start guidance exists when the area has multiple entry points or common high-cost mistakes.
- [ ] Do/Don't conventions are specific and enforceable.
- [ ] The file describes current repo reality, including exceptions or mixed patterns that matter to implementation.
- [ ] Examples use only stacks present in the project.
- [ ] Valid/invalid examples are present when introducing new conventions.
- [ ] Migration notes are included for any legacy filename touched.
- [ ] `Last verified` is updated.
- [ ] Guidance does not conflict with `.github/documentation/house-rules.md`.
