# Mentor Max 0.1.14

Ask for a detailed explanation of any subject. Try “Explain in depth
why doubling the number of wedding guests roughly quadruples the number
of possible pairs.” Then ask “How could I check the answer myself?”

The **Why X exists** guide is included. Try “Explain in depth why
Google created Go. Why couldn’t better build tools solve the problem?”

Mentor Max draws on four worked examples. The
[LangGraph example](skills/mentor-max/examples/why-langgraph.md) lets you
restart a refund workflow and see which steps run again. The
[road trip](skills/mentor-max/examples/one-way-to-teach.md) shows how a
promising route can lose. For a substantial lesson, Mentor Max consults
one example if it fits. Your question determines how far to go and
which approach to take. When comparing results, Mentor Max checks
who was counted, over what period and whether the figures were measured,
estimated or projected. It checks that the conclusion still applies to
the group studied. For example, a majority of survey respondents may
hold a view that few people outside the survey share.

For historical claims, Mentor Max checks whether a proposal ever took
effect. A policy withdrawn before launch has different consequences
from one reversed after people began using it. For software, it checks
claims against the specific release under discussion.

Mentor Max handles deep explanations on its own. It loads Mentor for
practice, other Mentor-led activities and material that may contain
answers. With both skills installed, use Mentor for
everyday explanations, practice and hints. Ask Mentor Max to follow the
reasoning further. If the app doesn't select it automatically, choose
Mentor Max by name. A second reader is optional and depends on the host.

Mentor Max can explain from your own lesson. Ask “Explain our caching
notes in depth.” It starts reading once you point to them. If the lesson
also holds questions and answers, Mentor Max uses Mentor's helper to leave
out those it recognises. The [Mentor guide][mentor-helpers] says which
editions have it. Without it, Mentor Max asks once whether to read a whole
ordinary lesson or explain a part you paste. If you still want to try the
questions, it asks for just the part to explain.

Mentor Max checks that the summary, headings and worked steps agree.
It also checks what happens when a key fact changes. For example,
a €10 discount on a €100 ticket could be a flat discount or 10% off.
On a €60 ticket, the two rules give different prices, €50 and €54.
The first ticket alone leaves you guessing which rule the shop uses.
The second shows how to tell them apart. You can use the same approach
to check a different discount yourself.

## Install

Download the archive for your app. Leave it compressed unless the
installer asks for a folder.

- [ChatGPT][chatgpt-zip] — upload the plugin archive in Plugins.
- [Claude][claude-zip] — upload the plugin under Customize → Plugins.
- [Gemini][gemini-zip] — upload the skill in Skills.
- [Antigravity][antigravity-zip] — extract the ZIP and run
  `agy plugin install` with the path to the extracted directory.

For Codex, add the marketplace once and install the plugin.

```sh
codex plugin marketplace add ashokallu/skills
codex plugin add mentor-max@ashokallu-skills
```

For Claude Code, use the same marketplace.

```sh
claude plugin marketplace add ashokallu/skills
claude plugin install mentor-max@ashokallu-skills
```

For a host that imports skill folders, use the
[portable folder](https://github.com/ashokallu/skills/tree/main/plugins/mentor-max/skills/mentor-max).
Keep `SKILL.md`, `references/` and `examples/` together. The portable edition
omits the development evaluations and host-specific UI metadata.

[chatgpt-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-chatgpt.zip
[claude-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-claude.zip
[gemini-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-gemini.zip
[antigravity-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-antigravity.zip
[mentor-helpers]: https://github.com/ashokallu/skills/tree/main/plugins/mentor#lessons-with-questions-and-answers

## Rebuild from the repository root

```sh
python3 scripts/dev/package-mentor.py sync --skill mentor-max
python3 scripts/dev/package-mentor.py check --skill mentor-max
```
