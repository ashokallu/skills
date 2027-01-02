# Mentor

Learn a subject at your own pace. Ask for an intuitive explanation,
a detailed proof, a worked example, a small hint or a practice session.
Choose how much you want to work out independently.

Mentor **0.3.12** is available for Codex,
ChatGPT, Claude, Gemini Apps and Google Antigravity.

Try “Why do we still need libraries when so many books are online?”
The **Why X exists** guide helps Mentor explore the need, the
alternatives and what would change without them. It gives earlier
solutions a fair hearing and separates the reasons people created
something from the reasons others later adopted it. Ask who paid for
the old arrangement and who took on extra work when it changed.
When someone says an older tool couldn’t do the job, Mentor checks
whether the task was impossible, costly or simply hard to do well.

When comparing options, Mentor can work through the decision with you.
Suppose you need a checked bag. A €180 fare plus a €20 bag beats a €205
bundle that includes the bag. Raise the bag fee to €30 and the bundle
wins. You can work out the break-even fee for another flight by taking
the difference between the fares.

For a substantial lesson, Mentor consults one of four examples when it
fits. See why [a refund approval](skills/mentor/examples/why-langgraph.md)
needs more than a chat history or how [two walls](skills/mentor/examples/two-walls.md)
help prove a shortcut works. Mentor can take a different approach for
your question. It keeps these examples closed for hints and blind practice.

## Install

| Platform | Installation |
| --- | --- |
| ChatGPT Web | [Download ChatGPT ZIP][chatgpt-zip] |
| Codex | [Plugin marketplace](#codex) |
| Claude Code | [Plugin marketplace](#claude-code) |
| Claude apps | [Download Claude ZIP][claude-zip] |
| Gemini Apps, including mobile | [Download Gemini ZIP][gemini-zip] |
| Google Antigravity | [Download Antigravity ZIP][antigravity-zip] |

To learn from your own course files, check
[which editions can leave out a lesson's answers](#lessons-with-questions-and-answers)
first.

### ChatGPT Web

Download the [ChatGPT plugin ZIP][chatgpt-zip]. Keep it compressed.
Open [ChatGPT Plugins](https://chatgpt.com/plugins) and select **Add** →
**Upload plugin archive** → choose the ZIP → **Add plugin**.

### Codex

Run these commands in a terminal with a
[plugin-capable Codex CLI][codex-docs].

```sh
codex plugin marketplace add ashokallu/skills
codex plugin add mentor@ashokallu-skills
```

Start a new session and ask to use `$mentor`.

### Claude Code

Add the [marketplace][claude-code-docs] and install the plugin.

```sh
claude plugin marketplace add ashokallu/skills
claude plugin install mentor@ashokallu-skills
```

Start a new session and invoke
`/mentor:mentor`.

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
4. Select `mentor-gemini.zip` and choose **Upload**.
5. Review the imported skill and choose **Create**.

To use it on your phone, open the Gemini mobile app with the same
Google account. Ask Gemini to use Mentor, or select it
from the skill picker.

Skill availability depends on your account and rollout. See
[Google's import instructions][gemini-import] and
[skill management guide][gemini-docs].

### Google Antigravity

Download the [Antigravity plugin ZIP][antigravity-zip] and extract it
into a directory. Run these commands from the download directory.

```sh
unzip mentor-antigravity.zip -d mentor
agy plugin install ./mentor
agy plugin list
```

If you already have this repository checked out, install directly
from its root instead.

```sh
agy plugin install ./plugins/mentor
```

Open Antigravity and invoke `/mentor`.
See the [Antigravity plugin guide][antigravity-docs].

## Try it

- Explain fractions using something I can picture. No quiz.
- Teach me why a neural network needs an activation function.
- Explain Dijkstra's algorithm with a funny example I can remember.
- Walk me through this proof and show where my reasoning goes wrong.
- Give me one small hint. Leave the next step to me.
- Quiz me one question at a time and wait for each answer.
- Run a blind mock interview. Save feedback until I finish.
- Teach me this from our primer. I haven't tried its questions yet.

You can change the pace, depth or style as you go.

## Lessons with questions and answers

A lesson often ends with questions, and their answers may sit on the same
page. Your app may show you everything Mentor reads. So Mentor uses a small
Python helper to read the lesson without the questions and answers that it
recognises. For example, it can teach a primer and leave out its "Check
yourself" part. It can also find the lesson from a course README without
showing the rest of that page.

The helper recognises English headings and labels such as "Answer". It
can miss an answer that nothing marks. It can also leave out ordinary text.
Mentor then says which part it couldn't see.

| Edition | Has the Python helpers |
| --- | --- |
| Claude Code and Antigravity plugins | Yes |
| Codex plugin | Included. Not yet confirmed to run there |
| Claude ZIP and Antigravity ZIP | Yes |
| ChatGPT ZIP and Gemini ZIP | No |
| [Original full skill][full-skill] | Yes |

The helpers need Python 3 and permission to run commands. They open your
files only to read them. Ordinary teaching needs neither.

**Without the helpers,** Mentor asks you once about an ordinary lesson. It
can read the whole page, where the answers may show, or you can paste
the part you want explained. If you still want to try the questions, or
the course says to leave the page until later, paste just that part.
For a drill or mock, paste just the question and its setup, or ask for a
fresh one.

Some apps copy a plugin to your account and may leave out its Python files.
If Mentor says that it has no helper, it carries on as described above.

A second reader who checks an answer depends on your app and permissions.
No edition includes the evaluation files or host-specific skill metadata,
except the original full skill.

## Maintainer packaging

The canonical source lives in `.agents/skills/mentor/`.
Edit it there. The plugin's `skills/mentor/` directory is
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

The generated directory holds the Markdown instructions, references,
examples and two Python helpers. All three marketplaces install from it.

- The Claude and Antigravity archives hold their own plugin manifest and
  the same `skills/mentor/` directory, helpers included.
- The ChatGPT archive holds `.codex-plugin/plugin.json`, the plugin README
  and only the Markdown files under `skills/mentor/`.
- The Gemini archive places `SKILL.md`, `references/` and `examples/`
  directly at its root, without the helpers.

Both commands fail if either helper is missing or another script appears.
They fail if a page names a helper that its edition lacks and `SKILL.md`
doesn't say what to do without it. They also fail if the manifests and
`SKILL.md` give different versions. Run the packaging tests after changing
the script.

```sh
python3 scripts/dev/test_package_mentor.py
```

[chatgpt-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-chatgpt.zip
[claude-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-claude.zip
[gemini-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-gemini.zip
[antigravity-zip]: https://raw.githubusercontent.com/ashokallu/skills/main/dist/mentor-antigravity.zip
[full-skill]: https://github.com/ashokallu/skills/tree/main/.agents/skills/mentor
[codex-docs]: https://developers.openai.com/plugins/build/plugins
[claude-code-docs]: https://code.claude.com/docs/en/plugin-marketplaces
[claude-app-docs]: https://support.claude.com/en/articles/13837440-use-plugins-in-cowork
[gemini-import]: https://support.google.com/gemini/answer/18977944?hl=en
[gemini-docs]: https://support.google.com/gemini/answer/17094296?hl=en
[antigravity-docs]: https://antigravity.google/docs/build-plugins/
