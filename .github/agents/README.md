<!-- markdownlint-disable MD013 -->
<!-- Last verified: 2026-12-17 against .github/agents -->

# Copilot Custom Agents

The Copilot harness intentionally exposes only the specialist roles shared by
all three repository harnesses:

- `critic`
- `database-reviewer`
- `reviewer`
- `security-auditor`
- `tester`

## Authoritative references

- Custom agents (concepts + profile format): <https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-custom-agents>
- Custom agents configuration reference: <https://docs.github.com/en/copilot/reference/custom-agents-configuration>
- VS Code custom agents (handoffs, file structure, tool scoping): <https://code.visualstudio.com/docs/copilot/customization/custom-agents>
- VS Code prompt files (historical reference only; repo prompt workflows are retired): <https://code.visualstudio.com/docs/copilot/customization/prompt-files>
- VS Code custom instructions (persistent rules via instruction files): <https://code.visualstudio.com/docs/copilot/customization/custom-instructions>
- VS Code prompt engineering guide: <https://code.visualstudio.com/docs/copilot/guides/prompt-engineering-guide>
- VS Code context engineering guide: <https://code.visualstudio.com/docs/copilot/guides/context-engineering-guide>
- Assistant best practices: <https://docs.github.com/en/copilot/get-started/best-practices>
- VS Code docs repo (GitHub source; often ahead of the website, useful for Insiders): <https://github.com/microsoft/vscode-docs/tree/main/docs/copilot>

## Design principles for "good agents"

1. **One job per agent**: crisp responsibilities + explicit non-goals.
2. **Short files win**: keep agent profiles small to preserve context budget for the actual task.
3. **Guardrails beat personas**: prevent common failure modes (loops, overreach, hallucinated certainty).
4. **Evidence over confidence**: commands run, files changed, links cited, and "Pending Verification" when needed.
5. **Handoffs, not heroics**: coordinate across agents (plan → implement → review → release) instead of one mega-agent doing everything.

## Tool scoping (don't skip this)

- This roster is `target: vscode` and uses **VS Code tool names/tool sets** (see the tools table in <https://code.visualstudio.com/docs/copilot/reference/copilot-vscode-features>).
- For agents that run on GitHub.com Copilot coding agent, use `target: github-copilot` and follow the tool alias rules in <https://docs.github.com/en/copilot/reference/custom-agents-configuration>.
- Prefer **tool sets** (`search`, `edit`, `runCommands`, `runTasks`) plus a few specific tools (`readFile`, `codebase`, `usages`, `changes`, `problems`, `testFailure`).
- The shared roster must work **without MCP servers** because organization policies may disable them. Use built-in VS Code tools plus verified repository-local CLI commands.
- If MCP is available, extend tool lists with `server/*` tools only where useful; keep MCP optional and avoid hard dependencies.

## Handoffs and tool mentions

- Use `handoffs:` in agent frontmatter to create one-click workflow transitions between agents (planning → implementation → review → verification). See <https://code.visualstudio.com/docs/copilot/customization/custom-agents>.
- In agent bodies, reference tools with #tool:<tool-name> when you need the model to use a specific tool. See <https://code.visualstudio.com/docs/copilot/customization/custom-agents>.

## How to steer agents (what actually works)

When you want high-quality results, provide:

- **Objective**: "what does success look like?"
- **Constraints**: language/framework versions, performance/security constraints, "don't touch X".
- **Context**: files/symbols/logs, reproduction steps, screenshots/video for UI issues.
- **Output format**: tables/checklists/specs/tests as needed.

If an agent starts looping or going broad:

- Narrow the scope: "only touch these files", "only fix the failing test", "do not refactor".
- Ask for an explicit plan/checklist first.
- Provide the missing constraint or the authoritative source to follow.

All other planning, implementation, diagnosis, validation, documentation,
browser, source-handling, repository-editing, and publication work remains
owned by the current agent and the skills routed from `repo.md` and
`work-orchestration`. Do not add compatibility aliases or substitute
custom agents for those workflow lanes.

The shared delivery path is: challenge plans with `critic`, assess validation
with `tester`, inspect stable changes with `reviewer`, use
`security-auditor` for security-sensitive consequences, and use
`database-reviewer` when database applicability requires an independent
verdict. Capture recurring workflow lessons in the owning instructions or
skills instead of creating another general-purpose custom agent.

Runtime-specific agents may still exist under `.codex/agents/` or
`.claude/agents/`; they do not expand this Copilot roster. A future shared-role
change must update the applicable harness definitions and the exact-roster
check (for example `scripts/dev/check-agent-instruction-routing.sh` when present) together.

## Adding a new agent

1. Confirm that the role is a durable specialist shared by all three harnesses; workflow lanes and runtime-specific roles do not belong in this roster.
2. Add the applicable definitions under `.github/agents/`, `.codex/agents/`, and `.claude/agents/`, preserving each runtime's frontmatter and tool model.
3. Keep the role small and concrete: one mission, explicit boundaries, workflow, and response format.
4. Update any exact-roster check the project maintains (for example `scripts/dev/check-agent-instruction-routing.sh` when present) and any intentional handoffs.
5. Run the routing check, applicable agent or skill evaluations, Markdown validation, and a stale-reference scan before review.
