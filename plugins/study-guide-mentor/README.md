# Study Guide Mentor

Learn a subject at your own pace. Ask for an intuitive explanation,
a detailed proof, a worked example, a small hint or a practice session.
Choose how much you want to work out independently.

Version **3.14.0** packages Study Guide Mentor v3.14 for Codex,
ChatGPT, Claude, Gemini Apps and Google Antigravity.

## Install

| Platform | Installation |
| --- | --- |
| ChatGPT Web | [Download ChatGPT ZIP][chatgpt-zip] |
| Codex | [Plugin marketplace](#codex) |
| Claude Code | [Plugin marketplace](#claude-code) |
| Claude apps | [Download Claude ZIP][claude-zip] |
| Gemini Apps, including mobile | [Download Gemini ZIP][gemini-zip] |
| Google Antigravity | [Download Antigravity ZIP][antigravity-zip] |

### ChatGPT Web

Download the [ChatGPT plugin ZIP][chatgpt-zip]. Keep it compressed.
Open [ChatGPT Plugins](https://chatgpt.com/plugins) and select **Add** →
**Upload plugin archive** → choose the ZIP → **Add plugin**.

### Codex

Run these commands in a terminal with a
[plugin-capable Codex CLI][codex-docs].

```sh
codex plugin marketplace add ashokallu/skills
codex plugin add study-guide-mentor@ashokallu-skills
```

Start a new session and ask to use `$study-guide-mentor`.

### Claude Code

Add the [marketplace][claude-code-docs] and install the plugin.

```sh
claude plugin marketplace add ashokallu/skills
claude plugin install study-guide-mentor@ashokallu-skills
```

Start a new session and invoke
`/study-guide-mentor:study-guide-mentor`.

### Claude apps

1. Download the [Claude plugin ZIP][claude-zip].
2. Open Claude's customization settings and find Plugins.
3. Choose the custom plugin upload option and select the ZIP.
4. Enable the plugin and start a new conversation.

See [Claude's plugin installation guide][claude-app-docs] for account
availability and organization restrictions.

### Gemini Apps and mobile

1. Download the [Gemini skill ZIP][gemini-zip]. Keep it compressed.
2. Open [Gemini on the web](https://gemini.google.com/) in a browser.
3. Open **Skills**, then choose **Create → Upload**.
4. Select `study-guide-mentor-gemini.zip` and choose **Upload**.
5. Review the imported skill and choose **Create**.

To use it on your phone, open the Gemini mobile app with the same
Google account. Ask Gemini to use Study Guide Mentor, or select it
from the skill picker.

Skill availability depends on your account and rollout. See
[Google's import instructions][gemini-import] and
[skill management guide][gemini-docs].

### Google Antigravity

Download the [Antigravity plugin ZIP][antigravity-zip] and extract it
into a directory. Run these commands from the download directory.

```sh
unzip study-guide-mentor-antigravity.zip -d study-guide-mentor
agy plugin install ./study-guide-mentor
agy plugin list
```

If you already have this repository checked out, install directly
from its root instead.

```sh
agy plugin install ./plugins/study-guide-mentor
```

Open Antigravity and invoke `/study-guide-mentor`.
See the [Antigravity plugin guide][antigravity-docs].

## Try it

- Explain fractions using something I can picture. No quiz.
- Teach me why a neural network needs an activation function.
- Explain Dijkstra's algorithm with a funny example I can remember.
- Walk me through this proof and show where my reasoning goes wrong.
- Give me one small hint. Leave the next step to me.
- Quiz me one question at a time and wait for each answer.
- Run a blind mock interview. Save feedback until I finish.

You can change the pace, depth or style as you go.

## Portable edition and protected exercises

The portable edition contains the original teaching instructions,
references and examples. It requires no Python installation for
ordinary teaching.

The portable packages omit executable scripts, evaluation files and
host-specific skill metadata. Independent verification depends on the
host's capabilities and your permissions.

When a study file contains hidden answers or future questions, the
mentor needs its safe-reading helpers to isolate the permitted part.
Without those helpers, it should leave the file closed. Paste just the
question and necessary setup, or ask for a fresh exercise.

The [original full skill][full-skill] includes the Python helpers for
protected reading and attempt fingerprints. Use that edition in an
environment that supports local skills and permits running the helpers
when you need those features.

## Maintainer packaging

The canonical source lives in `.agents/skills/study-guide-mentor/`.
Edit it there. The plugin's `skills/study-guide-mentor/` directory is
generated.

From the repository root, run the following commands with Python 3.9
or newer.

```sh
python3 scripts/dev/package-mentor.py sync
python3 scripts/dev/package-mentor.py check
```

`sync` replaces the generated skill directory and builds four ZIPs
under `dist/`. `check` compares the packaged files and reproducible
archives directly with the canonical source without writing anything.

The ChatGPT archive includes `.codex-plugin/plugin.json`, the plugin
README and the same 22 Markdown files under `skills/study-guide-mentor/`.
The Claude and Antigravity archives include their respective plugin
manifest and `skills/study-guide-mentor/` directory. The Gemini archive
places `SKILL.md`, `references/` and `examples/` directly at its root.

[chatgpt-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/study-guide-mentor-chatgpt.zip
[claude-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/study-guide-mentor-claude.zip
[gemini-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/study-guide-mentor-gemini.zip
[antigravity-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/study-guide-mentor-antigravity.zip
[full-skill]: https://github.com/ashokallu/skills/tree/main/.agents/skills/study-guide-mentor
[codex-docs]: https://developers.openai.com/plugins/build/plugins
[claude-code-docs]: https://code.claude.com/docs/en/plugin-marketplaces
[claude-app-docs]: https://support.claude.com/en/articles/13837440-use-plugins-in-cowork
[gemini-import]: https://support.google.com/gemini/answer/18977944?hl=en
[gemini-docs]: https://support.google.com/gemini/answer/17094296?hl=en
[antigravity-docs]: https://antigravity.google/docs/build-plugins/
