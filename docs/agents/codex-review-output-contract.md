<!-- markdownlint-disable MD013 -->

# Codex Review Output Contract

Use this document when prompting or wrapping `codex review` for a bounded
working-diff, commit, or branch review. The goal is to keep the review useful
without dumping massive raw output into chat, PRs, trackers, or handoffs.

This contract is inspired by the reviewer role definition, but it is not the
same packet. The native reviewer subagent owns full PR verdict packets. The
`codex review` helper is usually used on local working directory changes,
single commits, or branch diffs, so its output must be smaller and target-aware.

## Headless Instruction-Read Adaptation

The repo helper may review a target worktree whose branch does not yet contain
the current reviewer instructions. Before collecting evidence, it must resolve
the checkout that owns the helper and require the review model to read the
canonical reviewer role and workflow references directly from that checkout. A
pasted prompt, excerpt, memory, or prior summary does not satisfy a required
direct read. If any mandatory file is unreadable, the helper must fail closed
before invoking review.

Do not prepend process prose to the final packet. The reviewer role owns review
judgment; this contract owns compact final serialization.

## Required Prompt Add-On

Append this instruction to any bounded `codex review` prompt or wrapper when
the tool supports custom instructions. If the tool does not support inline
context for the selected target mode, run the plain review and then manually
filter the output through this contract before reporting it.

```text
Return a compact review packet, not a raw transcript.

Target shape:
- target mode: <uncommitted | staged | commit | branch/base diff | PR branch>
- base/head or commit: <exact ref or Pending Verification>
- stated intent source: <user request | PR body | factual handoff | Pending Verification>

Output shape:
- Verdict: PASS | PASS_WITH_FINDINGS | BLOCKED | FAIL
- Review target: <mode and exact ref reviewed>
- Scope basis: <changed-file inventory, commit, or base...head>
- Confidence: HIGH | MEDIUM | LOW, with one short reason
- Findings:
  - list only material, reachable, evidenced, actionable findings
  - each finding must include severity, file:line, problem, evidence, and fix shape
  - omit weak style preferences, speculative risks, and generic checklist items
- Accepted reviewer findings: <actionable items to fix, or "none">
- Rejected reviewer findings: <item plus one-line reason, or "none">
- Validation or proof gaps: <exact command/artifact needed, or "none">
- Files/tests to rerun: <focused commands and working directory, or "none">
- Residual risk: <only risks not rising to findings, or "none">

Hard limits:
- Do not emit full diffs, long code excerpts, broad file inventories, or repeated boilerplate.
- Do not include private chain-of-thought, local machine paths, secrets, tokens, or raw logs.
- Do not mention internal model/tool labels in public-ready text.
- Prefer under 120 lines. If more detail is needed, save raw output to tmp/ and summarize.
```

## Target Adaptation

Use the exact review target in the packet. Do not let a clean worktree produce
an empty `--uncommitted` review when the intended target is a pushed branch or
commit.

- **Uncommitted or staged changes:** review the local patch and name whether
  staged, unstaged, or both were included.
- **Single commit:** review only that commit and name the commit SHA.
- **Branch or PR branch:** review `base...HEAD` using the real PR base when an
  open PR exists. Name the base ref and head SHA.
- **Follow-up patch after review comments:** review the current head after the
  fix. Treat prior review output as stale when the fix changed code.

## Parent Filtering Rules

The parent agent must not paste raw `codex review` output by default. After the
review returns:

1. Verify each accepted finding against current source before changing code.
2. Reject speculative or overbroad findings with a one-line reason.
3. Fix accepted findings in the smallest ownership boundary.
4. Rerun focused validation for any code change.
5. Rerun `codex review` when the fix changes behavior, data safety, SQL,
   migrations, auth, infra, workflow permissions, generated contracts, or other
   material review surface.
6. For documentation-only or clearly mechanical review-comment fixes, skip
   expensive reruns unless the comment changes the behavior contract or the
   user explicitly asks.

## Reporting To The User

Report the compact result, not the raw transcript:

```text
Review:
- target: <target>
- verdict: <verdict>
- accepted findings: <count and one-line summary>
- rejected findings: <count and one-line summary>
- validation rerun: <commands/results>
- remaining gaps: <Pending Verification or none>
```

If raw output is unusually large, say so and point to the saved `tmp/` artifact
when one exists. Do not paste a 10k-line review into the conversation.
