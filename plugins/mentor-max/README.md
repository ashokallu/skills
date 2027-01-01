# Mentor Max 0.1.7

Ask for a detailed explanation of any subject. Try “Explain in depth
why doubling the number of wedding guests roughly quadruples the number
of possible pairs.” Then ask “How could I check the answer myself?”

The **Why X exists** guide is included. Try “Explain in depth why
Google created Go. Why couldn’t better build tools solve the problem?”

In the [optional airline example](skills/mentor-max/references/why-ndc.md),
the same booking reveals how a missing discount can change which
airline wins the sale. Mentor Max can follow a case like this or choose
a different approach to suit your question.

Mentor Max works on its own. With both skills installed, use Mentor for
everyday explanations, practice and hints. Ask Mentor Max to follow the
reasoning further. If the app doesn't select it automatically, choose
Mentor Max by name. A second reader is optional and depends on the host.

Version 0.1.7 can explain from your own lesson. Ask “Explain our caching
notes in depth.” It starts reading once you point to them. If the lesson
also holds questions and answers, Mentor Max uses Mentor's helper to leave
out those it recognises. The [Mentor guide][mentor-helpers] says which
editions have it. Without it, Mentor Max asks once whether to read a whole
ordinary lesson or explain a part you paste. If you still want to try the
questions, it asks for just the part to explain.

It also checks that the summary, headings and worked steps of a long
explanation agree with each other before you see it.

## Install

Download the archive for your app. Leave it compressed unless the
installer asks for a folder.

- [ChatGPT](https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-chatgpt.zip) — upload the plugin archive in Plugins.
- [Claude](https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-claude.zip) — upload the plugin under Customize → Plugins.
- [Gemini](https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-gemini.zip) — upload the skill in Skills.
- [Antigravity](https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-max-antigravity.zip) — extract the ZIP and run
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
Keep `SKILL.md` and the whole `references/` folder together. The portable edition
omits the development evaluations and host-specific UI metadata.

[mentor-helpers]: https://github.com/ashokallu/skills/tree/main/plugins/mentor#lessons-with-questions-and-answers

## Rebuild from the repository root

```sh
python3 scripts/dev/package-mentor.py sync --skill mentor-max
python3 scripts/dev/package-mentor.py check --skill mentor-max
```
