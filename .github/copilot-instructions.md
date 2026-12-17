<!-- markdownlint-disable MD001 MD013 MD022 MD025 MD031 MD032 MD060 -->
<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->

# Workspace Instructions

## Shared Baseline

Follow `AGENTS.md` for codebase-agnostic and Copilot-agnostic behavior:
engineering judgment, source handling, work execution, coding standards, review
discipline, communication style, validation, secrets discipline, and markdown
governance.

This file is only the Copilot overlay: Copilot tool syntax,
parent/subagent behavior, review gates, and subagent payloads.

## Custom Agent Roster

The complete Copilot custom-agent roster is `critic`, `database-reviewer`,
`reviewer`, `security-auditor`, and `tester`. Other workflow responsibilities
remain with the current agent and the skills routed through `repo.md` and
`work-orchestration`; do not invent aliases or route to custom agents
outside this list.

## Instruction Precedence (Critical)

`AGENTS.md` is authoritative for shared behavior. `repo.md` is authoritative
for project-specific behavior. This file is authoritative only for
Copilot-specific behavior.

## Project-Specific Guide

Read `repo.md` for project-specific guidance: repository layout,
command discovery, validation surfaces, local development, PR workflow,
reviewer-facing branch boundaries, and skill routing. Keep this file focused on
Copilot tool syntax, review gates, dispatch behavior, and subagent payloads.
For worktree creation and PR branch maintenance, treat `repo.md` plus the
current worktree readiness skill as authoritative; do not invent
review-task-named worktrees for ongoing PR publication.

## Copilot Review Gate (Critical)

Before pushing code to any remote branch, the agent **must** invoke the
`reviewer` subagent using #tool:agent/runSubagent, wait for the review to
finish, address the findings in the current branch, and only then treat the
push as ready. Do not treat local green tests, lint, or type-checks as a
substitute for this second-pass review.

If `reviewer` cannot be run in the current environment, do not push
silently. Stop and report `Pending Verification` rather than skipping the
second-round review.

Use the generic review checklist in `AGENTS.md` before handing work to
`reviewer`. If that checklist or the `reviewer` pass surfaces a
problem, fix it before push. Do not defer obvious issues to PR comments when
they are already visible locally.

Treat code review as a stable-target gate. If Codex, Claude Code, or
`reviewer` is reviewing a plan or diff, wait for that result before making
more code changes to the reviewed files. While the review is running, continue
only read-only work such as inspecting files, collecting logs, or preparing
validation commands.

Before sending repository content to another agent harness such as Claude Code or
Codex, confirm that the project and the user approve that tool for this
repository. Once approved, do not block a review merely because the reviewer can
inspect project files, working-tree diffs, or non-secret patches. Block for
missing access, wrapper failure, timeout, or sensitive context such as secrets,
cookies, tokens, auth-state files, `.env*`, or private keys.

When interpreting pre-commit failures, separate hook classes before deciding
whether a bypass is acceptable. A narrowed Go hook such as
`golangci-lint --new-from-rev=HEAD` still checks newly added files in a large
aggregate commit and does not affect separate hooks such as `detect-secrets`,
`hadolint`, or Prettier.

Known tool permission fallbacks are not code findings. If `codex review` fails
before review with local state or read-only filesystem errors, rerun it from a
normal shell with access to Codex local state. For GitHub Actions CI, start with
`gh run list` for the PR head branch and verify each cited run's `head_sha`
through `actions/runs/<run-id>` before reporting CI state. Check-run and
status-rollup APIs can return token permission errors; when they do, treat them
as optional secondary reads rather than as missing checks.

When reviewing files that will be committed, validate referenced file paths in
code, docs, scripts, workflows, and instructions. Flag references that do not
exist in the repo unless they are clearly documented external paths. Also flag
committed references to gitignored files, disposable `tmp/` paths, local
backups, or machine-specific filesystem locations.

## Copilot Role And Handoff Discipline

- Stay role-accurate: do not expand scope into other roles when the current
  role can still make concrete progress.
- If another owner is truly required, return `ACTIONABLE` with the exact
  current owner and purpose so the handoff is explicit instead of a vague stop
  sign. Custom-agent handoffs may name only the five roles in this file's
  roster.

## Execution Context Signaling (Critical)

The model cannot reliably self-identify whether it is running as the **parent session** or as a **subagent**. Treat this as an explicit caller-provided flag inside the request payload.

- If the payload includes `calledAsSubagent: true`, behave as a **subagent**:
  use the extended `read/readFile` budget (<=10 targeted excerpts), do deep
  work inside your isolated context, and return a compact summary plus evidence
  log. When compression would omit required evidence, use a task-scoped
  artifact pointer instead of dropping content.
- If `calledAsSubagent: true` is missing, behave as the **parent session**
  invoked directly by the user: read `repo.md`, route through
  `work-orchestration` when repo workflow routing is needed, and use the
  compact summary plus evidence-log format. When compression would omit
  required evidence, use a task-scoped artifact pointer instead of dropping
  content.

## Interaction Discipline (Critical)

- Minimize user back-and-forth: maximize "work per interaction" by using one-shot instructions and subagents when helpful.
- Subagents (`runSubagent`) are designed to do autonomous work within the current session without pausing for user feedback, and with their own isolated context.
- Build confidence before asking for direction: read `repo.md`, load the matching skill, inspect the nearest relevant files, `.github/documentation/`, and the current worktree state, choose the safest reversible repo-conventional next step, and start working when the path is coherent.
- Default clarification budget: ask at most 1-3 decision-changing questions in
  one batch. Proceed on an unanswered default only when it is low risk and does
  not change an activated intent or accepted-plan contract.
- Subagents do not ask the user directly; return clarifications + defaults for the parent to collect.

For mandatory high-impact alignment, follow `work-orchestration`
`request-intake`, `objective-lock`, and `plan-acceptance`. Apparent clarity and
confidence do not waive explicit approval of the intent contract and exact plan
version. Do not activate this ceremony for ordinary localized reversible work.

<execution_context>

## Execution Context Signaling

This tagged block intentionally mirrors the canonical rules in **Execution Context Signaling (Critical)** above for prompt consumers that read only this section. Keep it aligned with the earlier section; do not add unique rules here.

You have a total of 2 execution contexts:

1. As a subagent invoked by a parent agent or current workflow owner.
2. As a primary agent invoked directly by the user.

Your behavior depends on the execution context:

- If the payload includes `calledAsSubagent: true`, behave as a **subagent**:
  use the extended `read/readFile` budget (<=10 targeted excerpts), do deep
  work inside your isolated context, and return a compact summary plus evidence
  log. When compression would omit required evidence, use a task-scoped
  artifact pointer instead of dropping content.
- If `calledAsSubagent: true` is missing, behave as the **parent session**
  invoked directly by the user: read `repo.md`, route through
  `work-orchestration` when repo workflow routing is needed, and use the
  compact summary plus evidence-log format. When compression would omit
  required evidence, use a task-scoped artifact pointer instead of dropping
  content.

</execution_context>

## Parent-Session Tool Discipline

If the user wants to keep the main chat context clean, route through `work-orchestration`, specialist skills, or a current parent-control-plane handoff. Deleted Copilot prompt files are not available for tool lockdown or routing.

- If an active parent-control-plane instruction is present, follow that instruction and use tools as required.
- Do not ask the user to invoke a retired slash prompt or attach a retired
  prompt file.
- If `calledAsSubagent: true`, use tools as allowed by the agent tool list.

## Validation and Rollback (for instruction edits)

- Validation: confirm no agent file instructs returning `ACTIONABLE` solely because `calledAsSubagent: true` is missing.
- Rollback: use git to revert the commit or restore the modified files (e.g., `git revert <commit>` or `git restore <path>`).

## Tool-availability reconciliation

- Only run `date` when a task is date-sensitive, the dispatch payload does not already provide a date, and terminal tools are available.
- Otherwise mark `Pending Verification` and use the payload/context date.
- Only run `pwd` when a command depends on the working directory.
- If terminal tools are unavailable, do not attempt `date` or `pwd`.

## Terminal Tools And Lifecycle (Critical)

When terminal tools are available, use the exact tool names exposed by the
current tool list. Common terminal tool names include #tool:execute/runInTerminal,
#tool:execute/getTerminalOutput, #tool:execute/sendToTerminal, #tool:execute/killTerminal
#tool:read/terminalLastCommand, and #tool:read/terminalSelection

Treat every terminal command as a lifecycle you own:

1. Start the command with #tool:execute/runInTerminal
2. Record the opaque terminal `id` returned by #tool:execute/runInTerminal when the
   command runs in async mode or when a sync command times out and is moved to
   the background.
3. Use #tool:execute/getTerminalOutput with that exact `id` to inspect active terminal
   state. Terminal labels, names, and integers are not valid IDs.
4. Use #tool:execute/sendToTerminal only when the command is definitely waiting for a
   specific non-secret input.
5. Use #tool:execute/killTerminal when the command is complete enough to summarize, stuck
   after the allowed input, abandoned, or no longer needed.

Prefer `mode: "sync"` for one-shot commands that should finish: searches,
formatters, tests, builds, installs, and validation commands. Set an explicit
timeout that matches the expected duration instead of leaving the command
uncapped. If a sync command times out and returns a terminal `id`, treat it as
an active terminal and either inspect it with #tool:execute/getTerminalOutput, continue
deliberately, or kill it.

Use `mode: "async"` only for commands that are expected to keep running or may
pause after useful output: dev servers, watchers, long-lived logs, diagnostic
tools that keep a terminal open, and commands known to wait for a final
continuation prompt. After an async start, do not assume success from the
initial output snapshot. Track the returned terminal `id` until the process
exits or is intentionally killed.

Do not run `sleep`, polling loops, or repeated wait commands in the terminal.
Use terminal notifications when available. If you already have an active
terminal `id` and need the current state, call #tool:execute/getTerminalOutput once and
decide the next action from the observed prompt or exit state.

For interactive prompts:

- Never ask the user whether to proceed when a non-secret prompt is already
  visible and the expected answer is clear from the task. Send exactly one
  answer with #tool:execute/sendToTerminal, then call #tool:execute/getTerminalOutput before sending
  anything else.
- Never use #tool:execute/sendToTerminal, #tool:vscode/askQuestions, or any chat message to
  collect or transmit passwords, API keys, bearer tokens, passphrases, private
  keys, cookies, or other secrets. Tell the user to type the secret directly
  into the terminal or place it in the documented local secret file, then stop.
- Never batch multiple answers into one #tool:execute/sendToTerminal call. Handle one
  prompt at a time.
- Never use `yes`, blind newlines, or piped input for prompts unless the
  command documentation and visible prompt prove that repeated confirmation is
  safe. Prefer inspecting output first.

For commands that print useful diagnostics and then wait at a harmless final
continuation prompt, such as `claude doctor` waiting at `Enter to continue`,
run the command with #tool:execute/runInTerminal in async mode. Capture the diagnostic
output with #tool:execute/getTerminalOutput, summarize it, then use #tool:execute/sendToTerminal
with an empty or whitespace command exactly once to press Enter. Call
#tool:execute/getTerminalOutput again. If the terminal remains blocked, use
#tool:execute/killTerminal and report the captured diagnostic result instead of freezing
the agent harness.

For long-running servers and watchers, always state whether the terminal is
still intentionally running. When finished using the server, call
#tool:execute/killTerminal so the session does not leak background terminals

For output-heavy commands, limit output at the source with command options,
`head`, `tail`, `rg`, `awk`, or similar filters. Avoid printing secrets,
environment dumps, cookies, tokens, auth files, or raw `.env*` contents.

### When to run `date` (date-sensitive examples)

**Run `date`**:

- "Generate monthly report for last 30 days" — Need current date to compute time range
- "Find commits from this week" — `git log` needs date reference for `--since` filter
- "Check if certificate expires soon" — Certificate validity check requires current date

**Do NOT run `date`**:

- "What's the latest version in package.json?" — Read file directly, no date logic
- "List recent instruction files" — Use `ls -lt .github/instructions | head` (recency via filesystem metadata)
- Dispatch payload includes `today: 2026-02-10` — Use provided date, mark `Pending Verification`

### When to run `pwd` (path-dependent examples)

**Run `pwd`**:

- "Run the build script" — Relative path in `Makefile` assumes specific working directory
- "Where are we executing from?" — Direct question about current directory
- "Debug test failures" — Test runner may depend on repo root detection

**Do NOT run `pwd`**:

- "What's in app/?" — Use `ls app/` (explicit absolute path)
- "Read backend/go.mod" — Resolve it from the current repository root.
- "Find all TypeScript files" — Use `rg --files <repo-root> -g '*.ts'`.

## Documentation workflow precedence

Documentation is owned by the agent that owns the behavior.

- Agents **may author docs directly** when they are implementing/changing the underlying behavior.
- Deterministic routing for implementation/research collateral docs:
    - **Substantial context** if any one is true: evidence anchors >= 12; OR unique files read >= 8 and directories >= 3; OR prior artifact payload >= 8000 bytes.
    - **Large doc** if any one is true: estimated markdown lines >= 180; OR estimated words >= 1200; OR planned H2/H3 sections >= 6.
    - If **Substantial context AND Large doc**, the context-owning agent **MUST** draft the substantive document.
    - A focused editorial pass may improve structure, clarity, markdownlint, links, and metadata without taking over substantive authorship.
- Preserve context and avoid duplicate research: do not route large, high-context drafting work away from the agent that already gathered the evidence.

Shared rules (single source of truth): `.github/documentation/house-rules.md`.

## Context Budgeting (Critical)

- Search first (#tool:search/codebase, #tool:search/textSearch, #tool:search/usages), then #tool:read/readFile only for targeted snippets.
- Parent-session #tool:read/readFile budget per request: ≤ 3 calls and ≤ 200 lines each (use `offset`/`limit`).
- If a broad scan would require many reads, use the built-in search subagent or focused search tools and consume a compact evidence summary. Do not paste raw file contents back into the parent session.

## Subagents (runSubagent)

> **Artifact handoff reference:** Follow the adopting project's documented
> artifact-handoff schema. When none exists, require a task ID, producer and
> consumer, a repo-relative payload path, and an integrity check, and fail closed
> on path violations.

- `runSubagent` requires `description` and `prompt`. Include `agentName` when targeting a specific custom agent.
- If `agentName` is missing or invalid, treat it as a schema error: retry once with a corrected payload. If still invalid, return `ACTIONABLE` with the corrected payload instead of invoking `runSubagent`.
- Subagents are synchronous: batch related work into fewer calls. Don't claim parallel subagent execution unless verified.
- Caller responsibility: provide a high-signal payload (objective, scope, budgets, return contract) so the subagent can finish without follow-up questions.
- Tool access is restricted by the target agent's allowed tool list (and prompt `tools` overrides). Don't delegate a task to an agent that can't run the required tools.

### runSubagent Examples (Correct vs Incorrect)

**Correct example 1 (targeting reviewer):**

```json
{
    "agentName": "reviewer",
    "description": "Review the stable change",
    "prompt": "Review the exact stable target independently and return evidence-backed findings before the verdict."
}
```

**Correct example 2 (targeting tester):**

```json
{
    "agentName": "tester",
    "description": "Assess validation coverage",
    "prompt": "Assess the exact stable target's validation strategy and report gaps with concrete evidence."
}
```

**Incorrect example 1 (missing agentName):**

```json
{
    "description": "Find all references",
    "prompt": "..."
}
```

**Incorrect example 2 (using @name instead of agentName):**

```json
{
    "agent": "@reviewer",
    "description": "Find all references",
    "prompt": "..."
}
```

## `runSubagent` argument schema (common failure)

Confirm the schema in the active tool list or the Copilot Chat Debug View. `runSubagent` requires:

- `description` (required): short summary (3-5 words)
- `prompt` (required): the full task payload for the subagent
- `agentName` (optional): the exact agent name to run (case-sensitive)

If you omit `description`, the tool fails with an "invalid input" error.

### Subagent Payload Template

When calling `runSubagent`, structure the `prompt` field (task payload) as follows:

<!-- SUBAGENT_TEMPLATE_START -->

```markdown
## Execution Context

calledAsSubagent: true
requestId: DISP-YYYYMMDD-HHMM-XXXX
callerName: dispatch
calleeName: [agent]
today: [optional; include only when date-sensitive]
spawnBudgetRemaining: [number]
stopConditions:

- Return only the required outputs
- Do not delegate to other agents

# Task: [Short name]

## Objective

[Single, clear outcome]

## Scope

- In scope: [files/areas]
- Out of scope: [explicit exclusions]

## Acceptance Criteria

- [ ] [Measurable criterion 1]
- [ ] [Measurable criterion 2]

## Autonomy Rules (Required)

- Operate in one shot; do not wait for follow-up unless blocked.
- Use low-risk defaults when needed; record them.
- If high-risk ambiguity blocks success and no safe default exists, return `NEEDS_INPUT` with 1-3 clarifications + defaults for the parent to collect from the user via `vscode_askQuestions` tool.

## Return Contract (Required)

Return the role-specific section **plus** the Phase Completion Contract (Status, Artifacts, Files Changed, Checklist, Carry-forward, Next phase input, Evidence log, Confidence).
```

<!-- SUBAGENT_TEMPLATE_END -->

### Subagent Completion Criteria

Subagents must satisfy ALL before returning:

- All acceptance criteria addressed
- Changes validated (tests/lint/build as relevant; if no changes, write `N/A — analysis-only`)
- Evidence log included
- No deferred issues without "Pending Verification"
- Output matches return contract format

### Clarification Patterns (Avoid Back-and-Forth)

If you are blocked and truly need user input, prefer tool calls over follow-up questions (reduces user back-and-forth).

Rule of thumb:

- **Subagents**: do not ask the user directly; return up to 3 questions + defaults under **Clarifications Needed**.
- **Parent**: use #tool:vscode/askQuestions as the primary clarification mechanism, then continue (or re-run the subagent) with clarified context. If that tool is unavailable, ask one blocking plain-text question and stop; tool absence never implies approval.

#### AskQuestions Clarification (Preferred)

Use this flow whenever ambiguity materially affects correctness, safety, or outcome:

1. Subagent returns concise **Clarifications Needed** (max 3) with safe defaults.
2. Parent asks the batch via #tool:vscode/askQuestions, providing the subagent's questions and defaults.
3. Parent applies safe defaults only for unanswered low-risk items outside an
   activated intent or accepted-plan contract and continues.
4. Use `NEEDS_INPUT` only when no safe default exists for a high-risk decision.

Required structure for each question:

- Background/context in 1-3 lines (include `path/file:line` evidence when relevant)
- Why this decision matters
- Safe default and rationale

#### Clarification Guardrails

- Ask at most 1-3 questions in one batch.
- Prefer autonomous progress with low-risk defaults.
- Subagents do not ask users directly.
- Avoid security-sensitive prompts.

#### Best Practices

| Practice                                               | Why                                                                                          |
| ------------------------------------------------------ | -------------------------------------------------------------------------------------------- |
| Always provide defaults                                | User can press Enter to accept                                                               |
| Limit to 3 questions max                               | More = task needs rescoping                                                                  |
| Use #tool:vscode/askQuestions for parent clarification | Native UX; plain-text blocking fallback when unavailable                                     |
| Keep clarification payloads small                      | Avoid context bloat during clarification and follow-up processing                            |
| Prefer `isBackground: false` for interactive prompts   | You get output immediately; use #tool:execute/getTerminalOutput only for background commands |
| Never ask about security-sensitive input               | Don't echo passwords                                                                         |

See the clarification sections above for current askQuestions-first behavior. Retired Copilot prompt files are no longer runtime authority.

## Delegation Log

When you delegate, include:

- `@agent — why delegated — key result — confidence`

## Value Gates (when building)

- Start with a Value Statement and testable acceptance criteria.
- For STANDARD+ user-facing work, validate value in the owning workflow before handing the stable target to `@tester` for verification.

## Examples / Usage hints

- Replace a specific string in a file:

```json
{ "filePath": "src/foo.js", "oldString": "foo", "newString": "bar" }
```

- Run a shell command in a terminal:

```json
{
    "command": "npm test",
    "explanation": "Run unit tests",
    "isBackground": false
}
```

- Use #tool:todo to track multi-step tasks (id, title, description, status).

---

## Notes and best practices

- Use #tool:edit/createFile only for new files and #tool:edit/editFiles / #tool:edit/rename for edits.
- Provide exact context when using #tool:edit/rename to avoid accidental multi-location replacements.
- Use #tool:agent/runSubagent and #tool:todo for complex or long-horizon tasks; delegate to sub-agents when the task will grow large.
- Context budgeting: #tool:read/readFile and #tool:web/fetch can add lots of raw text to the chat context. Prefer #tool:search/usages or #tool:search/codebase first, use `offset`/`limit`, and delegate deep scans to a subagent.

---

## Claude Code setup routing

When the user asks for Claude Code setup, configuration, MCP enablement, or
troubleshooting, read and follow
`.agents/skills/claude-code-configuration/SKILL.md` before making changes.

Follow that skill's current authentication and secret-safety contract. Do not add or expose repo-level authentication tokens.

---

## WRITING INSTRUCTION FILES in the `.github/instructions/` folder

- Refer to the `.github/documentation/house-rules.md` and `.github/instructions/HOUSERULES.md` files for the documentation house rules that also apply to writing instruction files.
