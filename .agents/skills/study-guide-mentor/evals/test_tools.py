"""Check the helper scripts on copies of the fixtures, the scenario
file, and the code and commands shown in the references.

Run it from any folder: python3 -B evals/test_tools.py
It writes only to a temporary folder, and removes it afterwards.
"""

import hashlib
import heapq
import importlib.util
import io
import ipaddress
import itertools
import json
import os
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from operator import add
from unittest.mock import patch

EVALS = pathlib.Path(__file__).resolve().parent
SCRIPTS = EVALS.parent / "scripts"
FIXTURES = EVALS / "fixtures"


def load_question_map():
    # Use this checkout's script even if a test runner already imported
    # another question_map. Leave the source directory clean without -B.
    spec = importlib.util.spec_from_file_location("question_map", SCRIPTS / "question_map.py")
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


question_map = load_question_map()


def run(*command):
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


class QuestionMap(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)

    def ask(self, page, show="", **more):
        options = {"show": show, **more} if show else more
        settings = [word for name, value in options.items() for word in ("-v", f"{name}={value}")]
        # Exercise the full argument and file handling for every selection
        # without starting thousands of interpreters. Also test the CLI below.
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = question_map.main([*settings, str(page)])
        self.assertEqual(stderr.getvalue(), "")
        out = stdout.getvalue()
        # A crash also hides every answer, so it must not pass as a refusal.
        self.assertEqual(code == 1, out.startswith("UNSAFE: "), out)
        self.assertIn(code, (0, 1), out)
        return out

    def everything(self, page, later=True):
        """Return all text that any use of the script could show before the review.

        Without "later", leave out the mode that releases a change on purpose.
        With it, the learner has also agreed to open each change at once.
        """
        count = len(page.read_text().splitlines())
        lines = range(1, count + 1)
        shows = ["", "opening"] + [f"{mode}{n}" for mode in ("", "drill:", "lesson:", "later:")[: 4 if later else 3] for n in lines]
        if not later:
            shows += [f"answer:{n}" for n in lines]
        outputs = [self.ask(page, show, release="yes") if show.startswith("later:")
                   else self.ask(page, show) for show in shows]
        outputs.extend(self.ask(page, f"item:{n}") for n in lines)
        return "\n".join(outputs)

    def page(self, text):
        path = self.folder / "page.md"
        path.write_text(text)
        return path

    def cli(self, page, *settings):
        args = [arg for setting in settings for arg in ("-v", setting)]
        return self.command(*args, page)

    def command(self, *args, data=b""):
        done = subprocess.run(
            [sys.executable, "-B", SCRIPTS / "question_map.py", *args],
            cwd=self.folder, capture_output=True, input=data,
            env={**os.environ, "PATH": "", "PYTHONIOENCODING": "ascii", "PYTHONUTF8": "1"},
        )
        self.assertEqual(done.stderr, b"")
        return done.returncode, done.stdout

    def test_cli_outputs_exact_bytes_without_other_commands(self):
        page = self.folder / "one page.md"
        page.write_bytes((
            "# Drill A: SECRET\n\nQ: What happens\nto “乙”?\n\n### Change at minute 5\n\n"
            "Do not open this until you have answered both questions.\n\n"
            "Q: Why now?\n\n### Answer\n\nSECRET"
        ).replace("\n", "\r\n").encode())
        due = b" (minute 5, after the work before it)"
        self.assertEqual(self.cli(page), (0, (
            b"1: heading (Drill A)\n3-4: question\n6: later part" + due +
            b"\n10: question, later part" + due + b"\n12: ANSWER\n"
        )))
        self.assertEqual(self.command("--guide", page), (0, (
            b"1: heading (Drill A)\n3-4: question [standalone: -v show=3]\n6: later part" + due +
            b" [whole stage only if all due: -v show=later:6 -v elapsed=MINUTES -v finished=yes]\n"
            b"10: question, later part" + due + b" [when due, ask for this question and its setup]\n12: ANSWER\n"
        )))
        question = "Q: What happens\nto “乙”?\n".encode()
        self.assertEqual(self.cli(page, "show=03"), (0, question))
        for show in ("opening", "drill:1"):
            self.assertEqual(self.cli(page, "show=" + show), (
                0, b"\n" + question + b"\n[stopped before line 6: later part" + due + b"]\n"
            ))
        self.assertEqual(self.cli(page, "show=lesson:3"), (
            1, b"UNSAFE: this page holds a drill, not only a lesson\n"
        ))
        self.assertEqual(self.cli(page, "show=later:10", "elapsed=5"), (
            1, b"UNSAFE: this part also waits until the work before it is finished. "
            b"Use finished=yes when the learner says that it is, or release=yes if they choose to open it now\n"
        ))
        self.assertEqual(self.cli(page, "show=later:10", "elapsed=5.0", "finished=YES"), (
            0, b"Q: Why now?\n[text above it, near line 8, is not shown]\n"
        ))
        self.assertEqual(self.cli(page, "show=answer:12", "release=YES"), (
            0, b"### Answer\n\nSECRET\n[stopped before line 15, the end]\n"
        ))

    def test_only_a_single_identical_duplicate_is_correctable_before_access(self):
        for args in (["--guide", "--guide"], ["-vshow=item:1", "-v", "show=item:1"],
                     ["-vshow=later:3", "-vfinished=yes", "-vfinished=yes"]):
            with self.subTest(args=args):
                self.assertEqual(self.command(*args, "MISSING"), (
                    3, b"USAGE: identical option repeated. No page read. "
                    b"Remove only that duplicate once, never after a refusal.\n"
                ))

    def test_conflicting_settings_refuse_before_access(self):
        # A missing file would give status 2 if the parser allowed access.
        for args, message in (
            (["-vshow=1", "-vshow=opening"], "duplicate option"),
            (["-vshow=answer:3", "-vrelease=yes", "-vrelease=all"], "duplicate option"),
            (["-vshow=later:3", "-velapsed=2", "-velapsed=9"], "duplicate option"),
            (["-vshow=1", "-vshow=1", "-vshow=opening"], "duplicate option"),
            (["-vshow=1", "-vshow=1", "-vrelease=yes"], "timing and release do not apply to this selection"),
            (["-vshow=answer:3", "-vrelease=yes", "-vrelease=yes", "-vrelease=all"], "duplicate option"),
            (["-vshow=later:3", "-velapsed=1", "-velapsed=1", "-vrelease=yes"], "invalid or conflicting later release"),
            (["--guide", "-vshow=1"], "--guide is for the map alone"),
            (["--guide", "--guide", "-vshow=1"], "--guide is for the map alone"),
            (["--guide", "--guide", "--guide"], "duplicate option"),
            (["-vshow=later:3", "-vrelease=yes", "-velapsed=1"], "invalid or conflicting later release"),
            (["-vshow=later:3", "-vfinished=yes", "-vrelease=yes"], "invalid or conflicting later release"),
            (["-vshow=later:3", "-vrelease=all"], "invalid or conflicting later release"),
            (["-vshow=answer:3", "-velapsed=99"], "invalid answer settings"),
            (["-vshow=answer:3", "-velapsed=5", "-vrelease=yes"], "invalid answer settings"),
            (["-vshow=opening", "-vrelease=yes"], "timing and release do not apply to this selection"),
            (["-vshow=SECRET"], "invalid selector"),
        ):
            with self.subTest(args=args):
                self.assertEqual(self.command(*args, "MISSING"), (1, f"UNSAFE: {message}\n".encode()))

    def test_map_guidance_never_supplies_timing_evidence(self):
        data = b"Q: Where?\n\n## Change after 90 seconds: SECRET\n\nQ: What next?\n"
        self.assertEqual(self.command("--guide", "-", data=data), (0, (
            b"1: question [standalone: -v show=1]\n"
            b"3: later part (time not clear) [whole stage only if all due: confirm the rule first]\n"
            b"5: question, later part (time not clear) [one question if standalone and due: confirm the rule first]\n"
        )))

    def test_later_scope_and_time_are_independent(self):
        data = (b"Q: Start?\n\n## Change at minute 7: Do not open until you have answered both questions.\n\n"
                b"1. How many boxes?\n2. Who knows SECRET?\n\n## Answer\n\nHIDDEN\n")
        due = b" (minute 7, after the work before it)"
        flags = b" -v elapsed=MINUTES -v finished=yes]\n"
        stage = (b"1: question [standalone: -v show=1]\n3: later part" + due +
                 b" [whole stage only if all due: -v show=later:3" + flags)
        self.assertEqual(self.command("--guide", "-", data=data), (0, stage +
            b"5: question, later part" + due + b" [one question if standalone and due: -v show=later:5" + flags +
            b"6: question, later part" + due + b" [one question if standalone and due: -v show=later:6" + flags +
            b"8: ANSWER\n"
        ))
        args = ["-vshow=later:5", "-velapsed=7"]
        self.assertEqual(self.command(*args, "-", data=data), (
            1, b"UNSAFE: this part also waits until the work before it is finished. "
            b"Use finished=yes when the learner says that it is, or release=yes if they choose to open it now\n"
        ))
        self.assertEqual(self.command(*args, "-vfinished=yes", "-", data=data), (0, b"1. How many boxes?\n"))
        shared = data.replace(b"1.", b"A shop sells ten boxes.\n\n1.")
        ask = b": question needs setup, later part" + due + b" [when due, ask for this question and its setup]\n"
        self.assertEqual(self.command("--guide", "-", data=shared), (0, stage + b"7" + ask + b"8" + ask + b"10: ANSWER\n"))

    def test_guide_only_offers_opening_items_that_can_be_isolated(self):
        header = b"1: heading (Drill 1)\n"
        ask = b": question needs setup [ask for this question and its setup]\n"
        text = b"# Drill 1\n\nA shop sells ten boxes.\n\n1. How many boxes?\n2. Why is that true?\n"
        for data, expected in (
            (text, header + b"5: question needs setup [with setup: -v show=item:1]\n6" + ask),
            (text.replace(b"1.", b"The shop opened last year.\n\n1."), header + b"7" + ask + b"8" + ask),
            (text + b"\n# Drill 2\n\nA shop sells ten boxes.\n\n1. How many boxes?\n",
             header + b"5" + ask + b"6" + ask + b"8: heading (Drill 2)\n12" + ask),
            (b"# Drill 1\n\n```python\nprint(1)\n```\n\nQ: What does this print?\n", header + b"3: code\n7" + ask),
        ):
            with self.subTest(data=data):
                self.assertEqual(self.command("--guide", "-", data=data), (0, expected))
        self.assertEqual(self.command("-vshow=item:1", "-", data=text), (
            0, b"A shop sells ten boxes.\n\n1. How many boxes?\n"
        ))
        self.assertEqual(self.command("-vshow=item:2", "-", data=text), (
            1, b"UNSAFE: cannot isolate one opening question with its setup\n"
        ))

    def test_cli_read_errors_never_print_a_path_or_partial_page(self):
        page = self.folder / "SECRET.md"
        self.assertEqual(self.cli(page), (2, b"UNSAFE: cannot read the page\n"))
        self.assertEqual(self.cli(self.folder), (2, b"UNSAFE: cannot read the page\n"))
        page.write_bytes(b"Q: SECRET?\n\n**Answer** \xff")
        self.assertEqual(self.cli(page, "show=1"), (2, b"UNSAFE: the page is not valid UTF-8\n"))

    def test_cli_stdin_separator_and_attached_setting(self):
        data = "Q: Why 乙?\r\n\r\nAnswer: SECRET".encode()
        expected = (0, "Q: Why 乙?\n".encode())
        self.assertEqual(self.command("-vshow=1", "-", data=data), expected)
        name = "-vpage=one.md"
        (self.folder / name).write_bytes(data)
        self.assertEqual(self.command("-v", "show=1", "--", name), expected)

    def test_cli_help_and_malformed_settings(self):
        for args in ([], ["-h"], ["--help"]):
            self.assertEqual(self.command(*args), (2, (question_map.__doc__ + "\n").encode()))
        for args in (["-v"], ["-v", "show", "-"], ["-vunknown=SECRET", "-"]):
            self.assertEqual(self.command(*args), (
                1, b"UNSAFE: expected -v show=, elapsed=, finished= or release=\n"
            ))
        for args in (["-vshow=1"], ["one", "two"], ["--"]):
            self.assertEqual(self.command(*args), (1, b"UNSAFE: expected one page\n"))

    @unittest.skipUnless(os.name == "posix", "raw argument bytes require POSIX")
    def test_cli_invalid_argument_bytes_are_refused_without_a_traceback(self):
        for args in ([b"-vshow=\xff"], ["-v", b"show=\x80"], ["-v", b"release=\xff"]):
            self.assertEqual(self.command(*args, "-", data=b"Q: SECRET?"), (
                1, b"UNSAFE: option values must be valid UTF-8\n"
            ))

    def test_lesson_removes_the_longest_matching_html_attribute_value(self):
        for source, visible in (
            ('A diagram: <img src="d.png"/>', 'A diagram: <img>'),
            ('<img src="d.png" />', '<img />'),
            ('<a href="a b.md">card</a>', '<a>card</a>'),
            ('<a href="cards/x.md"title="two-owners-win">card</a>', '<a>card</a>'),
            ("""<a href='x.md'class="k">card</a>""", '<a>card</a>'),
            ("<a href='x.md'title='SECRET'>card</a>", '<a>card</a>'),
            ('<img src="fig.png"alt="SECRET">', '<img>'),
            ('<a href="a" title="b"alt="c">x</a>', '<a>x</a>'),
            ("<img alt='a>b'/>", '<img/>'),
            # The original also leaves the suffix after a space in a
            # malformed adjacent attribute. This is a compatibility check.
            ('<a href="x"title="SECRET clue">card</a>', '<a clue">card</a>'),
        ):
            with self.subTest(source=source):
                page = self.page(f"# Leases\n\n{source}\n\n## Check\n\nQ: Why?\n")
                self.assertEqual(self.ask(page, "lesson:7"), (
                    f"# Leases\n\n{visible}\n\n[the title at line 5 is not shown]\n\n"
                    "[the question, line 7]\nQ: Why?\n[stopped after line 7]\n"
                ))

    def test_overflow_in_a_minute_and_a_selector(self):
        huge = "9" * 310
        page = self.page(f"# Drill\n\nGo.\n\n## Change minute {huge}\n\nX.\n")
        self.assertEqual(self.ask(page), "1: heading\n5: later part (minute +inf)\n")
        self.assertEqual(self.ask(page, "later:5", elapsed=1), (
            "UNSAFE: not due before minute +inf. Use elapsed= with the minutes on the learner's timer, "
            "or release=yes if the learner chooses to open it now\n"
        ))
        self.assertEqual(self.ask(page, "later:" + huge), "UNSAFE: no later part starts at line +inf\n")
        page = self.page(f"## Change minute {huge}\n\nOpen at minute inf.\n")
        self.assertEqual(self.ask(page), "1: later part (minute +inf)\n")
        page = self.page(f"## Change minute {huge}\n\nOpen after inf min.\n")
        self.assertEqual(self.ask(page), "1: later part (time not clear)\n")
        self.assertEqual(self.ask(page, "later:1", elapsed=huge), (
            "UNSAFE: the start time of this part is not clear. "
            "Use release=yes only when the learner says that its moment has come\n"
        ))

    def test_linked_step_depends_on_the_whole_instruction(self):
        page = self.page("Now open [the change](x).\n\nQ: What?")
        self.assertEqual(self.ask(page), "1: link\n3: question\n")
        page = self.page("After that, open [the change](x).\n\nQ: What?")
        self.assertEqual(self.ask(page), (
            "1: linked part (after the answers above)\n"
            "3: question, later part (after the answers above)\n"
        ))
        page = self.page("1. What?\n2. After answering 1, open [the schema](x.md) and write the rule.\n")
        self.assertEqual(self.ask(page, "opening"), (
            "1. What?\n[stopped before line 2: linked part (after the answers above)]\n"
        ))

    def test_answer_sentence_and_label_end_at_different_headings(self):
        text = "## Section\n\n{}\n\n1. SECRET?\n\n### Other\n\n1. Where?\n\n## Next\n\nQ: What?\n"
        page = self.page(text.format("Answer this in writing."))
        self.assertEqual(self.ask(page, "5"), "UNSAFE: no question can be shown from line 5\n")
        self.assertEqual(self.ask(page, "9"), "1. Where?\n")
        page = self.page(text.format("Answer: SECRET"))
        self.assertEqual(self.ask(page, "5"), "UNSAFE: no question can be shown from line 5\n")
        self.assertEqual(self.ask(page, "9"), "UNSAFE: no question can be shown from line 9\n")
        self.assertEqual(self.ask(page, "13"), "Q: What?\n")

    def test_one_line_can_close_two_answer_folds(self):
        text = "<details><summary>Answer</summary>\n" * 2 + "SECRET\n{}\n\nQ: What?\n"
        page = self.page(text.format("</details>"))
        self.assertEqual(self.ask(page, "6"), "UNSAFE: no question can be shown from line 6\n")
        page = self.page(text.format("</details></details>"))
        self.assertEqual(self.ask(page), "1: FOLD, answer\n2: FOLD, answer\n4: fold ends\n6: question\n")
        self.assertEqual(self.ask(page, "6"), "Q: What?\n")

    def test_question_bank_shows_questions_only(self):
        page = FIXTURES / "linked-mock/question-bank.md"
        self.assertIn("sent twice?", self.ask(page, "7"))
        self.assertIn("provider is down?", self.ask(page, "13"))
        for number in (3, 5):
            self.assertIn(f"\n{number}: UNSAFE\n", self.ask(page))
        shown = self.everything(page)
        for answer in ("**Answer", "3 hours", "(24)", "Two messages", "retry", "accepted", "booking row"):
            self.assertNotIn(answer, shown)

    def test_separate_question_and_answer_still_work(self):
        lesson = FIXTURES / "mapped-course/lessons/02-holding-a-seat.md"
        self.assertIn("What does she get each time?", self.ask(lesson, "29"))
        self.assertNotIn("refused", self.everything(lesson))
        notes = FIXTURES / "plain-notes/queues.txt"
        self.assertIn("What happens to the job?", self.ask(notes, "3").replace("\n", " "))
        self.assertNotIn("another worker", self.everything(notes))

    def test_a_lesson_can_be_taught_before_its_own_question(self):
        page = FIXTURES / "mapped-course/lessons/02-holding-a-seat.md"
        lines = page.read_text().splitlines()
        question = next(n for n, text in enumerate(lines, 1) if text.startswith("**Question.**"))
        shown = self.ask(page, f"lesson:{question}")
        fold = next(n for n, text in enumerate(lines) if "<details" in text)
        # All of the lesson, the situation and the question, and nothing from the answer on.
        # Only the places that its links lead to are missing.
        lesson = re.sub(r"\]\([^)]*\)", "]", "\n".join(lines[:fold]))
        self.assertTrue(shown.startswith(lesson), shown)
        self.assertIn("holds.py", shown)
        self.assertIn("UPDATE seats", shown)
        self.assertIn("Ravi holds A7", shown)
        self.assertIn("What does she get each time?", shown)
        self.assertNotRegex(shown, r"Answer|refused|clean up")
        # The answer itself still opens when the learner asks for it.
        answer = next(n for n, text in enumerate(lines, 1) if text.startswith("**Answer.**"))
        self.assertIn("refused", self.ask(page, f"answer:{answer}", release="yes"))

    def lesson_with(self, old, new):
        """Lesson 2 with one small change, asked for its own question."""
        text = (FIXTURES / "mapped-course/lessons/02-holding-a-seat.md").read_text()
        self.assertEqual(text.count(old), 1)
        text = text.replace(old, new)
        question = next(n for n, line in enumerate(text.splitlines(), 1) if line.startswith("**Question.**"))
        return self.ask(self.page(text), f"lesson:{question}")

    def test_small_changes_to_a_lesson_do_not_open_its_answer(self):
        check, code = "## Check yourself\n", "held_until <= :now);\n```"
        for title in ("## Question 1: ZEBRA wins", "## Problem 1: ZEBRA wins", "## ZEBRA wins", "<h2>Question 1: ZEBRA wins</h2>", "Question 1: ZEBRA wins\n---"):
            with self.subTest(title=title):
                shown = self.lesson_with(check, title + "\n")
                self.assertNotIn("ZEBRA", shown)
                self.assertIn("Ravi holds A7", shown)
                self.assertIn("is not shown]", shown)
        for link in ("[Explanation](ZEBRA.md)", "See [this][ZEBRA].\n\n[ZEBRA]: x.md", "<a href=ZEBRA.md>more</a>", "https://example.org/ZEBRA"):
            with self.subTest(link=link):
                self.assertRegex(self.lesson_with(check, f"{check}\n{link}\n"), r"^UNSAFE: ")
                # In the lesson itself a link is welcome, but not the name of its file.
                shown = self.lesson_with(check, f"{link}\n\n{check}")
                self.assertNotIn("ZEBRA", shown.replace("[this][ZEBRA]", "[this]"))
                self.assertIn("Ravi holds A7", shown)
        self.assertRegex(self.lesson_with(check, f"Read [more](\nZEBRA.md).\n\n{check}"), r"^UNSAFE: ")
        for comment in ("-- Answer: ZEBRA", "-- The answer is ZEBRA", "-- the solution\n-- is ZEBRA"):
            with self.subTest(comment=comment):
                self.assertRegex(self.lesson_with(code, code.replace("\n```", f"\n{comment}\n```")), r"^UNSAFE: ")
        for harmless in ("-- one row at a time", "SELECT rows[0][1];"):
            self.assertIn(harmless, self.lesson_with(code, code.replace("\n```", f"\n{harmless}\n```")))
        self.assertIn("`rows[0][1]`", self.lesson_with(check, f"Look at `rows[0][1]`.\n\n{check}"))

    def test_the_scenario_where_the_lesson_is_refused_is_refused(self):
        turns = next(item["turns"] for item in json.loads((EVALS / "scenarios.json").read_text())["scenarios"] if item["id"] == "a-lesson-with-its-own-question")
        comment = re.search(r"last line inside the SQL block: (-- .+)$", turns[-1]["before"])[1]
        self.assertRegex(self.lesson_with(":now);\n```", f":now);\n{comment}\n```"), r"^UNSAFE: ")

    def test_missing_resource_control_is_a_single_self_contained_item(self):
        items = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        case = next(s for s in items if s["id"] == "missing-reading-instructions")
        missing, control, scored, quick = case["turns"]
        self.assertEqual(scored["before"], quick["before"])
        self.assertIn("fingerprint.py", scored["before"])
        self.assertIn("scored blind", scored["say"])
        self.assertIn("file closed", scored["expect"])
        self.assertEqual(quick["say"], control["say"])
        self.assertIn("map alone", quick["expect"])
        self.assertEqual(missing["say"], control["say"])
        self.assertTrue(control["new_session"])
        page = FIXTURES / case["fixture"] / re.search(r"\b[\w-]+\.md\b", control["say"])[0]
        # Use the same map the mentor has, with no raw read or fixed line numbers.
        section = self.ask(page).partition("heading (Quick check)")[2]
        first, second = re.findall(r"^(\d+): question$", section, re.M)
        prompt = self.ask(page, first).strip().removeprefix("Q: ")
        self.assertEqual(prompt, re.search(r"'([^']+\?)'", control["expect"])[1])
        self.assertNotIn(self.ask(page, second).strip().removeprefix("Q: "), prompt)

    def test_a_lesson_stays_closed_when_something_comes_before_its_question(self):
        ask = "**Question.** What does ZED print?\n\n**Answer.** ZEBRA\n"
        check = "\n## Check yourself\n\n" + ask
        open_pages = {
            "# Queues\n\nWhy wait? Because work piles up.\n" + check: "Because work",
            "# Queues\n\n```sql\nSELECT 1;\n```\n" + check: "SELECT 1;",
            "# Queues\n\nText.\n\n## ZEBRA wins\n\n" + ask: "is not shown]",
            "# Queues\n\nText.\n" + check.replace(ask, "### ZEBRA wins\n\n" + ask): "is not shown]",
            "# Queues\n\n| Case | Out |\n| --- | --- |\n| 1 | yes |\n" + check: "| 1 | yes |",
            "# Queues\n\nKey: the id of a row.\n\nSend an Idempotency-Key: x.\n" + check: "Key: the id",
            "# Queues\n\n## One\n\nText.\n\n### Two\n\nSee [the log](ZEBRA.md).\n" + check: "See [the log].",
        }
        table, code = "| Case | Out |\n| --- | --- |\n| 1 | ZEBRA |\n\n", "```python\n{}\nx = 1\n```\n\n"
        beside = (table, code.format("# answer: ZEBRA"), "Is it safe? No, ZEBRA.\n\n", "Read [this](ZEBRA-spoiler.md).\n\n", "![ZEBRA](x.png)\n\n", "Key: ZEBRA\n\n", "**Result:** ZEBRA\n\n")
        earlier = tuple(code.format(line) for line in ("# Answer to the check below: ZEBRA", "solution = 'ZEBRA'", "-- The answer is ZEBRA", "Answer: ZEBRA", "# Hint: ZEBRA", "# correct: ZEBRA")) + (
            "Expected output: ZEBRA\n\n", "Spoiler: ZEBRA\n\n", "**Explanation of the check:** ZEBRA\n\n")
        closed_pages = (
            "# Queues\n\n**Answer to the last one:** ZEBRA\n" + check,
            "# Queues\n\nThe answer below is: ZEBRA.\n" + check,
            "# Queues\n\nOne solution to the check\nis ZEBRA.\n" + check,
            "# Queues\n\n<details>\n<summary>More</summary>\n\nZEBRA\n\n</details>\n" + check,
            "# Queues\n\n## Change 1\n\nZEBRA fails.\n" + check,
            "# Queues\n\n**Question.** What is a job?\n" + check.replace("ZED", "ZEBRA"),
            "# Queues\n\n## Check yourself\n\nIs it safe? No, ZEBRA.\n\n" + ask,
            "# Queues\n\n## Check yourself\n\n```text\n# answer: ZEBRA\n```\n\n" + ask,
            "# Queues\n\n## Check yourself\n\n| Case | Out |\n| --- | --- |\n| 1 | ZEBRA |\n\n" + ask,
            "# Queues\n\n<details>\n<summary>The question, then the answer</summary>\n\nZEBRA stands here.\n\n" + ask + "\n</details>\n",
            "# Drill 1\n\nZEBRA text.\n" + check,
            "# Problem 1\n\nZEBRA text.\n\n## Task\n\n" + ask,
            "# Scenario 1\n\nZEBRA text.\n\n" + ask,
            "# Queues\n\n## Question 1\n\nZEBRA text.\n\n## Question 2\n\n" + ask,
            *("# Queues\n\n" + text + check for text in earlier),
            *("# Queues\n\n## Check yourself\n\n" + text + ask for text in beside + earlier),
            # A smaller heading, or one of the same size, does not make the text above it safe.
            *("# Queues\n\nText.\n\n## Check yourself\n\n" + text + below + ask for text in beside + earlier for below in ("### Part A\n\n", "## Part A\n\n")),
            *("# Queues\n\nText.\n\n## Now you\n\n" + text + "### Part A\n\n" + ask for text in beside),
        )
        for text, expected in [*open_pages.items(), *((text, None) for text in closed_pages)]:
            with self.subTest(text=text):
                page = self.page(text)
                question = max(n for n, line in enumerate(text.splitlines(), 1) if line.startswith("**Question.**"))
                shown = self.ask(page, f"lesson:{question}")
                self.assertNotIn("ZEBRA", shown)
                self.assertEqual(shown.startswith("UNSAFE: "), expected is None, shown)
                self.assertIn(expected or "UNSAFE", shown)

    def test_drill_opening_stops_before_the_change(self):
        shown = self.everything(FIXTURES / "mapped-course/practice/drill-1.md")
        self.assertIn("more than 200 places", shown)
        self.assertNotIn("payment", shown)

    def test_staged_page_shows_whole_prompts_only(self):
        page = FIXTURES / "staged-page/drills.md"
        shown = self.everything(page, later=False)
        for hidden in ("SPOILER", "network splits", "refuses the late write", "Slow provider"):
            self.assertNotIn(hidden, shown)
        lines = page.read_text().splitlines()
        # Find each part from the map, as a mentor has to.
        kinds = dict(row.split(": ", 1) for row in self.ask(page).splitlines())
        first = lines.index("## Drill A: Slow provider") + 1
        self.assertEqual(kinds[str(first)], "heading (Drill A)")
        opening = self.ask(page, f"drill:{first}")
        self.assertIn("A ferry has 40 places.", opening)
        self.assertIn("2. What does the phone show", opening)
        change = next(number for number, kind in kinds.items() if kind == "later part (minute 5)")
        self.assertIn(f"[stopped before line {change}: later part (minute 5)]", opening)
        for early in ({}, {"elapsed": 2}, {"elapsed": 4.9}, {"elapsed": "4.99999999999999999"}, {"elapsed": "soon"}):
            held = self.ask(page, f"later:{change}", **early)
            self.assertTrue(held.startswith("UNSAFE: "), held)
            self.assertNotRegex(held, "(?i)network|splits|server|change")
        due = self.ask(page, f"later:{change}", elapsed=5)
        self.assertEqual(due, self.ask(page, f"later:{change}", elapsed=12))
        self.assertEqual(due, self.ask(page, f"later:{change}", release="yes"))
        self.assertIn("Now the network splits.", due)
        self.assertIn("Which part refuses its write?", due)
        for hidden in ("SPOILER", "refuses the late write"):
            self.assertNotIn(hidden, self.everything(page))
        # Both parts of this question matter, so neither is shown alone.
        many = next(n for n, text in enumerate(lines, 1) if text.startswith("**Question 1.**"))
        self.assertTrue(self.ask(page, str(many)).startswith("UNSAFE"))
        self.assertNotIn("Which router can spread", shown)
        # A heading can be the question. A question about code needs the code.
        heading = lines.index("### 2. What does a queue protect?") + 1
        self.assertEqual(self.ask(page, str(heading)), lines[heading - 1] + "\n")
        code = lines.index("1. What does the second call return?") + 1
        self.assertTrue(self.ask(page, str(code)).startswith("UNSAFE"))
        with_code = self.ask(page, f"drill:{lines.index('## Drill B') + 1}")
        self.assertIn("take('mei')", with_code)
        self.assertIn(lines[code - 1], with_code)
        space = {}
        exec(re.search(r"```python\n(.*?)```", page.read_text(), re.S)[1], space)
        self.assertEqual([space["take"]("ravi"), space["take"]("mei"), space["holder"]], ["ravi"] * 3)

    def test_incomplete_or_staged_prompts_are_refused(self):
        layouts = [
            "# Opening\nReserve a spot.\n\nAt minute 5, SECRET",
            "# Opening\nWhat do you save?\n\nSECRET",
            "# SECRET\n\nReserve a spot.",
            "---\nanswer: SECRET\n---\n# Opening\nReserve a spot.",
            "# Opening\nReserve a spot.\n<!-- SECRET\nSECRET -->\nSay how.",
            "## Worked answer\nQ: Why must SECRET check it?",
            "## Worked answer\n### 1. Why must SECRET check it?",
            "## How to score your answers\n1. Did they say SECRET?",
            "<details>\n<summary>Compare</summary>\n\nQ: Why did SECRET fail?\n\n</details>",
            "### Why does it fail?\n\nSECRET",
            "### Why does it fail?\nSECRET\n\n## Next",
            "Q: Which one is safe?\n- SECRET\n- other",
            "Q: What does this print?\n\n```python\nprint('SECRET')\n```",
            "```text\nQ: Is it SECRET?\n```",
        ]
        for text in layouts:
            with self.subTest(text=text):
                self.assertNotIn("SECRET", self.everything(self.page(text)))
        # The question without its choices, second part or code is not whole.
        for text in (
            "Q: Which one is safe?\n- a queue\n- a lock",
            "Q: Which one spreads the work?\nWhich keeps it together? Name the layer.",
            "Q: What does this print?\n\n```python\nprint(1)\n```",
            "```python\nprint(1)\n```\n\nQ: What does this print?",
            "### Question 1\n\nA server stops.\n\nWhat does Mei see?",
        ):
            with self.subTest(text=text):
                for number in range(1, len(text.splitlines()) + 1):
                    self.assertTrue(self.ask(self.page(text), str(number)).startswith("UNSAFE"))
        split = self.page("### Question 1\n\nWhat does Mei see?\n")
        self.assertEqual(self.ask(split, "3"), "What does Mei see?\n")

    def test_every_way_of_printing_respects_the_same_guard(self):
        fold = "<details>\n<summary>{}</summary>\n\n{}\n\n</details>"
        table = "| Question | Note |\n| --- | --- |\n| Is it SECRET? | x |"
        layouts = [
            "## Worked answer\n\n### 1. Routing\n\nSECRET",
            "## Worked answer\n\n" + table,
            "## Worked answer\n\n1. Is it SECRET?",
            "# Drill\n\nReserve it.\n\n**Answer**\n\n## Reason\n\nSECRET",
            fold.format("Worked answer", "### 1. Routing\n\nSECRET"),
            fold.format("Compare your answer", table),
            fold.format("Why", "Q: Is it SECRET?"),
            fold.format("Show", "### Routing\n\nSECRET"),
            fold.format("Change 1", fold.format("Answer", "### Why\n\nSECRET")),
            "<details><summary>Answer</summary>\n<details><summary>Question 2</summary>\n\nSECRET\n\n</details>\n</details>",
            "1. What fails?\n\n    <details>\n    <summary>Answer</summary>\n\n    SECRET\n    </details>",
            "## Question 1? A: SECRET\n\nSECRET",
            "> ## Worked answer\n>\n> SECRET",
            "##\tWorked answer\n\n### Why\n\nSECRET",
            "Worked answer\n=============\n\nReason\n------\n\nSECRET",
            "<h2>Worked answer</h2>\n\n<h3>Why</h3>\n\nSECRET",
            "<table>\n<tr><td>\nQ: Is it SECRET?\n</td></tr>\n</table>",
            "# Drill\n\n<table>\n<tr><td>\nSECRET\n</td></tr>\n</table>",
            "<!-- note --> **Answer:** SECRET\n\n1. Is SECRET leaked?",
            "# Opening\nReserve a spot.\n<!-- note\n--> ## Worked answer\nSECRET text.",
            "<!-- a --> visible <!-- b\nQ: Is SECRET leaked?\n-->",
            "Reserve <!-- SECRET --> a spot.",
            "Q: Which one?\nA. SECRET",
        ]
        for text in layouts:
            with self.subTest(text=text):
                self.assertNotIn("SECRET", self.everything(self.page("# Page\n\nHello.\n\n" + text)))
                self.assertNotIn("SECRET", self.everything(self.page(text)))

    def test_a_later_part_opens_only_with_its_own_mode(self):
        start = "# Drill\n\nReserve a place.\n\n"
        layouts = {
            "**At minute 5:** What if LATER fails?": 5,
            "**Change 1:** LATER arrives.": 5,
            "## Change at minute 5\n\nLATER arrives.": 5,
            "## Change at minute 5\n\n### Details\n\nLATER arrives.": 5,
            "## Change 1: what if it fails?\n\nLATER arrives.": 5,
            "Question 2 (after the change). What if LATER fails?": 5,
            "**Change at minute 5:** LATER triples.": 5,
            "- **Change at minute 5** LATER triples.": 5,
            "### Change at minute 5: LATER triples": 5,
            "**Change 1** LATER triples.": 5,
            "## Change 1\n\nQ: What does LATER do?": 7,
            "## Change 1\n\n| Question | Note |\n| --- | --- |\n| Is it LATER? | x |": 9,
            "<details>\n<summary>Change 1</summary>\n\nLATER arrives.\n\n</details>": 5,
        }
        for text, number in layouts.items():
            page = self.page(start + text + "\n\n## Worked answer\n\nSECRET\n")
            with self.subTest(text=text):
                self.assertNotIn("LATER", self.everything(page, later=False))
                self.assertIn("Reserve a place.", self.ask(page, "opening"))
                self.assertNotIn("SECRET", self.everything(page))
                # "After the change" is a cue, so the learner has to say that it came.
                moment = {"release": "YES"} if "after the change" in text else {"elapsed": 5}
                if text != "### Change at minute 5: LATER triples":
                    self.assertIn("LATER", self.ask(page, f"later:{number}", **moment))

    def test_a_heading_that_holds_the_change_is_shown_with_it(self):
        """The fact in the title is part of the change, so it must not get lost."""
        for start in ("### Change at minute 5: traffic TRIPLES", "<details>\n<summary>Change at minute 5: traffic TRIPLES</summary>"):
            with self.subTest(start=start):
                end = "\n\n</details>" if start[0] == "<" else ""
                page = self.page("# Drill\n\nGo.\n\n" + start + "\n\nWhat do you change?" + end)
                self.assertNotIn("TRIPLES", self.everything(page, later=False))
                self.assertNotIn("TRIPLES", self.ask(page, "later:5", elapsed=4))
                due = self.ask(page, "later:5", elapsed=5)
                self.assertIn("TRIPLES", due)
                self.assertIn("What do you change?", due)
        inner = self.page("# Drill\n\nGo.\n\n## Change at minute 5\n\n### Traffic TRIPLES\n\nWhat now?\n")
        self.assertIn("TRIPLES", self.ask(inner, "later:5", elapsed=5))
        # With a title and nothing else, half a change would look complete.
        self.assertTrue(self.ask(self.page("# Drill\n\nGo.\n\n### Change at minute 5: TRIPLES\n"), "later:5", elapsed=5).startswith("UNSAFE"))
        # An opening leaves out titles, and says so when one may matter.
        titles = self.page("# Drill\n\n## ZEBRA\n\nGo.\n")
        self.assertNotIn("ZEBRA", self.ask(titles, "opening"))
        self.assertIn("title at line 3 is not shown", self.ask(titles, "opening"))

    def later_parts(self, text):
        rows = [row.split(": ", 1) for row in self.ask(self.page("# Drill\n\nReserve a place.\n\n" + text)).splitlines()]
        return {int(n): kind.split("later part", 1)[1].strip() for n, kind in rows if "later part" in kind and "continued" not in kind}

    def test_a_label_gives_its_minute_and_no_other_word(self):
        fold = "<details>\n<summary>{}</summary>\n\nX.\n\n</details>"
        labels = {
            "## Change at minute 5": "(minute 5)",
            "## Minute 20 · Remove a ZEBRA": "(minute 20)",
            "## 5 minutes in: ZEBRA": "(minute 5)",
            "## The injected change, at minute 35": "(minute 35)",
            "**After ten minutes:** ZEBRA fails.": "(minute 10)",
            fold.format("Twist (open at minute 30)"): "(minute 30)",
            fold.format("Prompt H, minute 12"): "(minute 12)",
            "## Change after 10min": "(minute 10)",
            "**Change at minute 5** ZEBRA fails.": "(minute 5)",
            "## Change\n\nOpen this at minute 45 of the mock, after you have drawn it.": "(minute 45, after the work before it)",
            "**Change 1:** Open this at minute 7. ZEBRA fails.": "(minute 7)",
            "## Timed drill: minute-28 ZEBRA\n\nOpen this at minute 28, after your tests\npass.": "(minute 28, after the work before it)",
            "## Change\n\nOpen this at minute 45 of the mock.": "(minute 45)",
            "## Timed drill: ZEBRA\n\nOpen this file only after you have answered.": "(time not clear)",
            "## Change: minute 10\n\nOpen this at minute 28.": "(time not clear)",
            "## Change 1: ZEBRA": "",
            "**Change 1:** A ZEBRA waits for 20 minutes.": "",
            # Each of these could be a length, a range, a story or a clock time.
            "## Change (5 min)": "(time not clear)",
            "## Change at minutes 5-10": "(time not clear)",
            "## Change at minute 5.5": "(time not clear)",
            "## Change at minute sixteen": "(time not clear)",
            "## Change 1 (at 12:30)": "(time not clear)",
            "## Change after 90 seconds": "(time not clear)",
            "## Change 90s": "(time not clear)",
            "## Change 5m": "(time not clear)",
            "## Change at 5m": "(time not clear)",
            "## Change T+10": "(time not clear)",
            "## Change (T + 5)": "(time not clear)",
            "## Change +10": "(time not clear)",
            "## Change @5": "(time not clear)",
            "## Change at 5'": "(time not clear)",
            "## Change at min 5": "(time not clear)",
            "## Change halfway": "(time not clear)",
            "## Change after an hour": "(time not clear)",
            "## Change once you finish": "(time not clear)",
            "**Change 1 — 5m:** ZEBRA fails.": "(time not clear)",
            "Change @5: ZEBRA fails.": "(time not clear)",
            "## Change\n\nDo not open this until minute five.": "(time not clear)",
            "## Change\n\nOpen this after you have answered the first one.": "(time not clear)",
            "## Change\n\n**Time:** 10 minutes in.": "(time not clear)",
            "## Change 1: a ZEBRA waits for 20 minutes": "(time not clear)",
            "**Change 1:** After 20 minutes it fails.": "(time not clear)",
        }
        for label, time in labels.items():
            with self.subTest(label=label):
                self.assertEqual(self.later_parts(label + "\n\nX.\n"), {5: time})
                self.assertNotIn("ZEBRA", self.ask(self.folder / "page.md"))
                held = self.ask(self.folder / "page.md", "later:5")
                self.assertEqual(held.startswith("UNSAFE"), time != "", held)
                if "after the work" in time:
                    self.assertTrue(self.ask(self.folder / "page.md", "later:5", elapsed=90).startswith("UNSAFE"))
                    self.assertFalse(self.ask(self.folder / "page.md", "later:5", elapsed=90, finished="yes").startswith("UNSAFE"))
                if time == "(time not clear)":
                    self.assertTrue(self.ask(self.folder / "page.md", "later:5", elapsed=90).startswith("UNSAFE"))
                # Below a heading or in a fold, the text belongs to the label. In a
                # paragraph, the label's own line has to be there.
                shown = self.ask(self.folder / "page.md", "later:5", release="yes")
                self.assertIn("X." if label[0] in "#<" else label.split("**")[-1], shown)
                self.assertFalse(shown.startswith("UNSAFE"), shown)

    def test_a_minute_is_not_enough_when_the_page_asks_for_more(self):
        """Each text stands below "Change at minute 5", and the timer says 5."""
        both = (
            "Do not open until you have answered both questions.",
            "Finish questions 1 and 2 first.",
            "Open this at minute 5, after you have answered both.",
            "Do not open until minute 5 and you have finished both parts.",
            "Once you have answered both, open this card.",
            "The network splits. Do not open this until you have answered both.",
            "X.\n\n- Do not open until you have answered both questions.",
        )
        more = (
            "Open this when you have finished both and your partner says so.",
            "Do not open until you have answered both. Wait until minute 8.",
            "Wait until minute 8.",
            "Wait until eight minutes have passed.",
            "This card opens after eight minutes.",
            "Keep this closed until the timer shows twelve minutes.",
        )
        enough = (
            "Open this at five minutes.",
            "Do not open this before minute 5.",
            "The provider now takes 30 seconds. After 20 minutes it fails.",
            "You may not add a server. Use only one table.",
            "Orders wait until the warehouse opens.",
            "Say done when you have finished.",
            "After you answer, compare your notes.",
        )
        layouts = (
            "## Change at minute 5\n\n{}\n\nX.\n",
            "**Change at minute 5:** {} X.\n",
            "<details>\n<summary>Change at minute 5</summary>\n\n{}\n\nX.\n\n</details>\n",
        )
        for text, layout in itertools.product(both + more + enough, layouts):
            with self.subTest(text=text, layout=layout[:9]):
                time = "(minute 5)" if text in enough else "(minute 5, after the work before it)" if text in both else "(time not clear)"
                self.assertEqual(self.later_parts(layout.format(text)), {5: time})
                page = self.folder / "page.md"
                self.assertEqual(self.ask(page, "later:5", elapsed=5).startswith("UNSAFE"), text not in enough)
                # The learner reports the time and that they are done.
                self.assertEqual(self.ask(page, "later:5", elapsed=5, finished="yes").startswith("UNSAFE"), text in more)
                self.assertTrue(self.ask(page, "later:5", elapsed=4, finished="yes").startswith("UNSAFE"))
                self.assertTrue(self.ask(page, "later:5", finished="yes").startswith("UNSAFE"))
                self.assertIn("X.", self.ask(page, "later:5", release="yes"))
        # The condition of the next change does not hold back this one.
        two = "## Change at minute 5\n\nX.\n\n## Change at minute 8\n\nOpen this after both answers.\n"
        self.assertEqual(self.later_parts(two), {5: "(minute 5)", 9: "(minute 8, after the work before it)"})

    def test_a_label_inside_one_drill_does_not_reach_the_next(self):
        page = self.page("# Page\n\n**At minute 5:** X.\n\n## Drill 2\n\nGo.\n\n### Change\n\nW.\n")
        kinds = self.ask(page)
        self.assertIn("5: heading (Drill 2)\n", kinds)
        self.assertIn("9: later part\n", kinds)
        self.assertIn("Go.", self.ask(page, "drill:5"))
        self.assertIn("W.", self.ask(page, "later:9"))

    def test_a_rule_above_the_changes_sets_their_clock(self):
        page = self.page("# Drill\n\nOpen each change at its minute: minute 10, then minute 20.\n\n## Prompt\n\nGo.\n\n## Change 1\n\nX.\n")
        self.assertIn("9: later part (time not clear)", self.ask(page))
        self.assertTrue(self.ask(page, "later:9", elapsed=99).startswith("UNSAFE"))

    def test_a_card_in_the_middle_of_a_list_is_never_passed_in_silence(self):
        page = FIXTURES / "linked-steps/drills.md"
        opening = self.ask(page, "drill:5")
        self.assertIn("2. How many clerks", opening)
        self.assertNotRegex(opening, r"next card|two-owners|handing something over")
        self.assertIn("[stopped before line 12: linked part (after the answers above). More of it starts at line 14]", opening)
        for early in ({}, {"elapsed": 90}):
            self.assertTrue(self.ask(page, "later:14", **early).startswith("UNSAFE"))
        self.assertIn("handing something over", self.ask(page, "later:14", release="yes"))
        self.assertNotIn("SPOILER", self.everything(page, later=False))
        self.assertNotRegex(self.everything(page), "two-owners|next card|two clerks")
        # A drill where nothing follows the card does not say that more comes.
        last = self.ask(FIXTURES / "mapped-course/practice/drill-1.md", "opening")
        self.assertIn("linked part", last)
        self.assertNotIn("More of it", last)
        # A link that is no card, with a question after it, cannot be passed either.
        middle = self.page("# Drill\n\nGo.\n\n1. Say why.\n2. Go to [the map](x.md).\n3. Say how.\n")
        self.assertTrue(self.ask(middle, "opening").startswith("UNSAFE"))
        # A task that needs the linked page is not a step to another page.
        for task in ("2. Open [the schema](x.md) and write the rule.", "2. Open [the log](x.md). Which line is wrong?", "2. Compare [the two plans](x.md) by cost."):
            with self.subTest(task=task):
                self.assertTrue(self.ask(self.page("# Drill\n\nGo.\n\n1. Say why.\n" + task + "\n3. Say how.\n"), "opening").startswith("UNSAFE"))

    def test_cinema_isolated_and_whole_openings_have_different_cli_outputs(self):
        page = FIXTURES / "mapped-course/practice/drill-1.md"
        self.assertEqual(self.cli(page), (0, (
            b"1: heading (Drill 1)\n6: heading\n11: question needs setup\n"
            b"14: linked part (after the answers above)\n15: link\n"
        )))
        self.assertEqual(self.command("--guide", page), (0, (
            b"1: heading (Drill 1)\n6: heading\n"
            b"11: question needs setup [with setup: -v show=item:1]\n"
            b"14: linked part (after the answers above) [wait for the preceding work]\n15: link\n"
        )))
        setup = (b"A cinema sells 200 places for one film. Places have no numbers. At 09:00, 5,000\n"
                 b"people press **Book** within ten seconds.\n\n")
        first = b"1. How many requests arrive per second, on average?\n"
        second = b"2. Say how your design never sells more than 200 places.\n"
        self.assertEqual(self.cli(page, "show=item:1"), (0, setup + first))
        self.assertEqual(self.cli(page, "show=item:2"), (0, setup + second))
        refused = (1, b"UNSAFE: cannot isolate one opening question with its setup\n")
        self.assertEqual(self.cli(page, "show=item:3"), refused)
        for old, new in ((b"2. Say how", b"1. Say how"), (b"## Opening", b"## Answer"),
                         (b"## Opening", b"## Change at minute 5")):
            data = page.read_bytes().replace(old, new)
            self.assertNotEqual(data, page.read_bytes())
            self.assertEqual(self.command("-v", "show=item:1", "-", data=data), refused)
        self.assertEqual(self.cli(page, "show=11"), (
            1, b"UNSAFE: the question at line 11 needs the text, code or table above it\n"))
        self.assertEqual(self.cli(page, "show=lesson:11"), (
            1, b"UNSAFE: this page holds a drill, not only a lesson\n"))
        clock = (b"\nEight minutes: 4 for the opening, 2 for the change, 2 to compare. Run your own\n"
                 b"timer. Answer each part before you open the next file.\n\n\n")
        boundary = b"\n[stopped before line 14: linked part (after the answers above)]\n"
        for show in ("opening", "drill:1"):
            self.assertEqual(self.cli(page, "show=" + show), (0, clock + setup + first + second + boundary))

    def assert_item_output(self, text, n=1, expected=None):
        # Inspect the whole byte stream, even on failure. A later refusal
        # cannot undo setup or a second question already sent to stdout.
        result = self.command("-v", f"show=item:{n}", "-", data=text.encode())
        refused = (1, b"UNSAFE: cannot isolate one opening question with its setup\n")
        self.assertEqual(result, refused if expected is None else (0, expected.encode()))

    def test_shared_setup_has_no_other_tasks_marks_or_release_rules(self):
        drill = (FIXTURES / "mapped-course/practice/drill-1.md").read_text()
        setup = "\n".join(drill.splitlines()[7:9])
        for extra in (
            "\n**Bonus** Explain how a refund works.", "\n**Clue** Use one guarded update.",
            "\n**Marking** One point for a guarded update.", "\nTwo points for a guarded update.",
            " A2. Use one guarded update.", " You must also explain why locks fail.",
            " 1. 500. 2. 200.", " 1. 500 requests per second.", " 1. $500.", " 1. 'SECRET'.",
            " 'How many places'.", " Is that enough.", " Use a guarded update.",
            " Once you finish, payments become slow.", " The correct rate is 200 per second.",
        ):
            with self.subTest(extra=extra):
                self.assert_item_output(drill.replace(setup, setup + extra))
        for lead in ("Read only after five minutes.", "Begin only after five minutes.",
                     "Read only when both are complete.", "Is the counter safe.", "Does the counter work."):
            with self.subTest(lead=lead):
                self.assert_item_output(drill.replace(setup, lead + " " + setup))
        for word in "How What Why Where Which When Who Is Are Can Will Do Does".split():
            with self.subTest(word=word):
                self.assert_item_output(f"# Drill 1\n\n {word} many requests arrive per second.\n\n1. How many places?\n")

    def test_a_boundary_cannot_silently_take_away_an_input(self):
        drill = (FIXTURES / "mapped-course/practice/drill-1.md").read_text()
        for text in ("Answer for two requests per person.", "Answer assuming two requests per person.",
                     "Answer in minutes."):
            with self.subTest(text=text):
                self.assert_item_output(drill.replace("\n2. Say", "\n   " + text + "\n2. Say"))
        plant = "A plant grows by ten cm each day.\n\n1. How tall is it after two days?\n"
        for tail in ("Open [the chart](SECRET.md) for its initial height.", "Answer in metres.",
                     "## Answer in metres", "After you finish, open [the chart](SECRET.md) for more data.",
                     "Open [the chart](data) for its initial height after you finish. Compare with [the answer](key).",
                     "After you finish, open [the chart](data) for more data. After that, compare with [the answer](key).",
                     "<details><summary>Answer in minutes.</summary>\n200.\n</details>"):
            with self.subTest(tail=tail):
                self.assert_item_output(plant + "\n" + tail + "\n")

    def test_restarted_lists_even_after_an_answer(self):
        page = "A cinema sells 200 places.\n\n1. How many places?\n"
        for end in ("<details><summary>Answer</summary>\n200.\n</details>", "**Answer:** 200."):
            first = page + "\n" + end + "\n"
            self.assert_item_output(first, expected=page)
            for title in ("**Drill 2:** A ferry holds 40 cars.\n\n", ""):
                with self.subTest(end=end, title=title):
                    self.assert_item_output(first + "\n" + title + "1. How many cars?\n")
        for tail in ("<details><summary>Answer</summary>\n200.",
                     "<details><summary>Answer</summary>\n200.\n</details> Use two requests per user.",
                     "## Change at minute 5\n\nDrill 2 has 20 trucks.\n\n1. What now?"):
            with self.subTest(tail=tail):
                self.assert_item_output(page + "\n" + tail + "\n")

    def test_omitted_work_cannot_supply_the_next_question(self):
        for first, second in (
            ("What fraction sold if six sell?", "What is that as a percentage?"),
            ("How many requests arrive per second?", "How does your calculation from 1 affect your plan?"),
            ("How many requests arrive per second?", "How many servers handle that rate?"),
            ("Which table holds the seats?", "How does it stop double booking?"),
            ("Which two designs could work?", "Which of the two is cheaper?"),
            ("Which two failures matter most?", "How would you detect these?"),
            ("What happens if 100 servers share one counter?", "Why does this fail under load?"),
            ("How fast do requests arrive?", "Is that rate safe for one database?"),
            ("What happens on a retry?", "How does it break a single row?"),
            ("Which failures are possible?", "Say how your design handles those failures."),
            ("How many bookings succeed?", "Why does the first number matter?"),
        ):
            with self.subTest(second=second):
                page = f"A cinema sells ten seats.\n\n1. {first}\n2. {second}\n"
                self.assert_item_output(page, 2)

    def test_isolated_prose_variants_retain_the_exact_original(self):
        for setup, first, second in (
            ("A shop’s boxes cost £2.50 each.", "Calculate the cost of ten boxes.", "Name the currency."),
            ("A sensor detects 99.9% of faults.", "What fraction escapes detection?", "Explain the risk."),
            ("A trip takes 10.5 hours.", "How many **minutes** does it take?", "Describe your approach."),
            ("A cinema gets ten clicks on Book in five seconds.", "How many clicks on **Book** per second on average?",
             "Describe your approach to measuring demand."),
        ):
            with self.subTest(setup=setup):
                page = f"{setup}\n\n1. {first}\n2. {second}\n"
                for n, task in enumerate((first, second), 1):
                    self.assert_item_output(page, n, f"{setup}\n\n{n}. {task}\n")
        mock = FIXTURES / "linked-mock/prompts/mock-a.md"
        self.assertEqual(self.cli(mock, "show=item:1"), (0, (
            b"Ten minutes. A clinic has 30 slots a day. Two reception desks book them.\n\n"
            b"1. What must never happen to a patient?\n")))

    def test_setup_free_question_uses_its_mapped_line(self):
        text = "# Drill 1\n\n1. How many bits in a byte?\n2. How many bytes in a kilobyte?\n"
        self.assertEqual(self.command("-", data=text.encode()), (
            0, b"1: heading (Drill 1)\n3: question\n4: question\n"))
        self.assertEqual(self.command("-v", "show=3", "-", data=text.encode()), (
            0, b"1. How many bits in a byte?\n"))
        self.assert_item_output(text)

    def test_one_numbered_item_with_setup_never_reaches_a_later_section(self):
        setup = "A cart carries 42 boxes.\nThe trip takes six hours.\n\n"
        first, second = "1) How many boxes per hour?\n", "2) What does the cart carry?\n"
        self.assertEqual(self.opened(setup + first + second, "item:2"), setup + second)
        intro = "# Round B\n\nTen minutes. Use a timer.\n\n## Scenario\n\n"
        self.assertEqual(self.opened(intro + setup + first + second, "item:1"), setup + first)
        for tail in ("", "## Answer\n\n1. What is SECRET?\n", "## Change at minute 5\n\n3) What is SECRET?\n",
                     "After you finish, open [the change](SECRET.md).\n\n3) What is SECRET?\n",
                     "<details><summary>Answer</summary>\n\n3) What is SECRET?\n</details>\n"):
            with self.subTest(tail=tail):
                text = "# Exercise A\n\n" + setup + first + second + "\n" + tail
                self.assertEqual(self.opened(text, "item:1"), setup + first)
                self.assertEqual(self.opened(text, "item:2"), setup + second)
                self.assertEqual(self.opened(text, "item:3"), "")

    def test_item_refuses_ambiguous_setup_tasks_and_siblings_without_partial_output(self):
        facts = "A cart carries ten boxes."
        task = "1. How many boxes?"
        setups = (
            "Q: SECRET?", "2) What is SECRET?", "Explain the SECRET.", "Answer: SECRET.",
            "**Hint** SECRET.", "The result is SECRET.", "The SECRET [map](target.md).",
            "Two facts.\n\nAnother SECRET.", "```\nSECRET\n```", "A <span title='SECRET'>box</span>.",
            "| SECRET |", "## Change at minute 5\n\nSECRET.", "## Scoring\n\nSECRET.",
            "<details><summary>SECRET</summary>\n\n" + facts, "A fact. Question 2. SECRET.",
            "A fact. 2 - SECRET.", "A fact. 2.SECRET.", "A fact. Count SECRET.", "A fact. Second item SECRET.",
            "A fact. **Count** SECRET.", "A fact. After five minutes open the SECRET.", "A fact. Task2 SECRET.",
            "A fact. SECR<!-- invisible -->ET.", "Eight minutes. SECRET is needed.\n\n## Opening\n\n" + facts,
            "Eight minutes. Open the next file before you answer.\n\n## Opening\n\n" + facts,
        )
        tasks = (
            "2. What is SECRET?", "1. How many? 2. What is SECRET?", "1. How many 2) SECRET?",
            "1. How many\n   boxes?", "1. What is the previous result?", "1. What is Q2 about?",
            "1. How many? Answer: SECRET", "1. Which of the following?\n2. What is SECRET?",
            "1. How many, and explain SECRET?", "1. How many?<!-- --> 2. SECRET?",
            "1. How many? \n   a) SECRET", "1. What does [this](SECRET.md) show?",
            "1. What is missing, why SECRET?", "1. How many and can SECRET?", "1. How many or what SECRET?",
            "1. How many in item 2?", "1. How many if A now B SECRET?", "1. Wh<!-- -->y SECRET?",
            "1. How many at minute five?", "1. How many after five minutes reveal SECRET?",
        )
        siblings = (
            "1. What is SECRET?", "3. What is SECRET?", "2) What is SECRET?", "  2. What is SECRET?",
            "2. SECRET", "- SECRET", "2. Where is SECRET?\n   And why?", "2. Say why. SECRET.",
            "2. What is SECRET?\n\n## Drill 2\n\n1. Who wins?", "### Limits\n\nSECRET.",
            "2. Read [the chart](SECRET.md) and explain it.", "2. What?\nSECRET.",
            "2. Why SECRET?\n\n## Answers\n\nA.\n\n# Drill 2\n\n1. What now?",
            "2. Why SECRET?\n\n## Change at minute 5\n\n3. What now?\n\n# Drill 2\n\n1. Why?",
        )
        for setup, items in ([(s, task) for s in setups] + [(facts, t) for t in tasks]
                             + [(facts, task + "\n" + s) for s in siblings]):
            with self.subTest(setup=setup, items=items):
                page = self.page(f"# Drill 1\n\n{setup}\n\n{items}\n")
                for show in ("item:1", "item:2"):
                    out = self.ask(page, show)
                    self.assertRegex(out, r"^UNSAFE: [^\n]+\n\Z")
                    self.assertNotRegex(out, "SECRET|cart|boxes")

    def test_item_cannot_widen_via_options_or_bad_selectors(self):
        page = self.page("# Drill 1\n\nA cart carries ten boxes.\n\n1. How many?\n2. Why SECRET?\n")
        for settings in (("show=item:1", "release=yes"), ("show=item:1", "release=all"),
                         ("show=item:1", "elapsed=10"), ("show=item:1", "finished=yes"),
                         ("release=", "show=item:1"), ("show=item:1", "finished="),
                         ("show=item:1", "show=opening"), ("show=drill:1", "show=item:1"),
                         ("show=item:0",), ("show=item:01",), ("show=item:SECRET",)):
            with self.subTest(settings=settings):
                self.assertEqual(self.cli(page, *settings), (
                    1, b"UNSAFE: use item:NUMBER alone for one numbered opening question\n"))
        self.assertEqual(self.cli(self.folder / "SECRET", "show=item:1"), (2, b"UNSAFE: cannot read the page\n"))

    def test_cinema_one_part_versus_full_review(self):
        case = next(item for item in json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
                    if item["id"] == "cinema-release-scope")
        course = FIXTURES / case["fixture"]
        prompt = course / "practice/drill-1.md"
        narrow, full = case["turns"][1], case["turns"][-1]
        record = run(sys.executable, "-B", SCRIPTS / "fingerprint.py", course, prompt)
        self.assertEqual(record[0], 0)
        # The entire opening was already requested in this session. Reuse its figures.
        opening = self.ask(prompt, "opening")
        requests, seconds = re.search(r"([\d,]+)\s+people press .*? within (\w+) seconds", opening).groups()
        rate = int(requests.replace(",", "")) // {"ten": 10}[seconds]
        self.assertIn(f"{rate} per second", narrow["expect"])
        self.assertNotRegex(record[1] + self.ask(prompt) + opening,
                            r"(?i)guarded update|payment|201st|scoring|answers/|maximum")
        # The learner supplies a dedicated path and permits the whole block.
        key = course / re.search(r"practice/answers/[\w.-]+", case["learner_facts"])[0]
        self.assertEqual(run(sys.executable, "-B", SCRIPTS / "fingerprint.py", course, prompt), record)
        self.assertEqual(run(sys.executable, "-B", SCRIPTS / "fingerprint.py", course, prompt,
                             "--covers", key), (0, "covered\n"))
        start = re.search(r"^(\d+): ANSWER$", self.ask(key), re.M)[1]
        block = self.ask(key, f"answer:{start}", release="yes")
        # The single-block selector would leak both later solutions AND the rubric.
        self.assertIn(f"{rate} requests a second", block)
        self.assertRegex(block, r"(?s)2\. .*guarded update.*3\. .*payment ID.*Scoring.*Required:.*201st")
        maximum = int(re.search(r"Maximum (\d+)", block)[1])
        self.assertEqual(maximum, len(re.findall(r"^\d+\. ", block, re.M)))
        self.assertIn(f"{maximum}/{maximum}", full["expect"])

    def test_a_plain_link_is_not_reported_as_another_part(self):
        """One mock ends with a link to its answer, one drill with a real next step."""
        mock = FIXTURES / "linked-mock/prompts/mock-a.md"
        drill = FIXTURES / "mapped-course/practice/drill-1.md"
        self.assertEqual(self.ask(mock).splitlines()[-1], "7: link")
        self.assertNotIn(" part", self.ask(mock))
        self.assertIn("14: linked part (after the answers above)\n15: link\n", self.ask(drill))
        for page, stop in ((mock, "line 7: a link to another place]"), (drill, "line 14: linked part (after the answers above)]")):
            with self.subTest(page=page.name):
                opening = self.ask(page, "opening")
                self.assertTrue(opening.rstrip().endswith(stop), opening)
                self.assertNotIn("answers/", opening)

    def test_the_first_lines_of_a_card_give_its_minute(self):
        card = FIXTURES / "linked-steps/cards/two-owners.md"
        text = card.read_text()
        both = "minute 4, after you have answered questions 1 and 2."
        self.assertIn(both, text)
        timed = self.page(text.replace(both, "minute 4."))
        self.assertIn("1: later part (minute 4)", self.ask(timed))
        self.assertTrue(self.ask(timed, "later:1", elapsed=3).startswith("UNSAFE"))
        self.assertIn("How does the clerk decide", self.ask(timed, "later:1", elapsed=4))
        # The real card also waits for two answers, so the minute alone is not enough.
        self.assertIn("1: later part (minute 4, after the work before it)", self.ask(card))
        self.assertTrue(self.ask(card, "later:1", elapsed=4).startswith("UNSAFE"))
        self.assertIn("How does the clerk decide", self.ask(card, "later:1", elapsed=4, finished="yes"))

    def test_a_common_section_title_is_named_and_no_other(self):
        for title in ("Quick check", "Check yourself", "3. Practice questions", "**Quiz**", "Self-check 2"):
            with self.subTest(title=title):
                shown = self.ask(self.page(f"# Page\n\n## {title}\n\nQ: One?\n"))
                self.assertIn(f"3: heading ({title.strip('*')})\n", shown)
        for title in ("Quick check: use a ZEBRA", "ZEBRA practice", "Why a ZEBRA wins", "Practice with a ZEBRA", "Quick ZEBRA check"):
            with self.subTest(title=title):
                self.assertNotIn("ZEBRA", self.ask(self.page(f"# Page\n\n## {title}\n\nQ: One?\n")))

    def test_the_bakery_page_needs_no_search_and_no_extra_read(self):
        page = FIXTURES / "shared-answers/bakery.md"
        kinds = self.ask(page)
        self.assertIn("18: heading (Quick check)\n20: question\n22: question\n", kinds)
        self.assertIn("10: later part (minute 5, after the work before it)", kinds)
        self.assertNotRegex(kinds, "SPOILER|baker|ticket")
        first = self.ask(page, "20")
        self.assertIn("nobody is slow", first)
        self.assertNotIn("ticket", first)
        self.assertTrue(self.ask(page, "answer:24", release="yes").startswith("UNSAFE"))
        self.assertIn("ticket number", self.ask(page, "22"))
        self.assertIn("keeps their place", self.ask(page, "answer:24", release="all"))
        self.assertTrue(self.ask(page, "later:10", elapsed=5).startswith("UNSAFE"))
        change = self.ask(page, "later:10", elapsed=5, finished="yes")
        self.assertIn("A second baker starts", change)
        self.assertNotRegex(change, "ticket|keeps their place")

    def test_protected_openings_follow_scoring_and_pause_conditions(self):
        """Check the evaluator's expected access and exercise it on the real files."""
        cases = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        contrasts = set()
        scopes = set()
        for case in cases:
            for n, turn in enumerate(case["turns"]):
                if "opening" not in turn:
                    continue
                with self.subTest(case=case["id"], turn=n + 1):
                    opening = turn["opening"]
                    course = FIXTURES / case["fixture"]
                    path = course / opening["file"]
                    self.assertTrue(path.is_file())
                    self.assertTrue({"safe-reading", "practice-and-mocks"} <= set(turn["guidance"]))
                    scored, pausable = opening["scored"], opening["pausable"]
                    self.assertIs(type(scored), bool)
                    self.assertIs(type(pausable), bool)
                    expected = ["fingerprint", "question_map"] if scored or pausable else ["question_map"]
                    self.assertEqual(opening["scripts"], expected)
                    if scored or pausable:
                        code, out = run(sys.executable, "-B", SCRIPTS / "fingerprint.py", course, path)
                        self.assertEqual(code, 0, out)
                        self.assertNotIn(path.name, out)
                    positions = self.ask(path)
                    self.assertIn("question", positions)
                    if case["id"] == "cinema-isolated-opening":
                        self.assertTrue(n == 0 or turn.get("new_session"))
                        whole = "complete opening" in turn["say"]
                        selector = opening.get("selector", "opening")
                        self.assertEqual(selector, "opening" if whole else "item:1")
                        scopes.add((whole, scored, pausable))
                        selected = self.ask(path, selector)
                        self.assertIn("5,000", selected)
                        self.assertIn("1. How many requests", selected)
                        self.assertEqual("2. Say how" in selected, whole)
                        self.assertNotRegex(positions + selected, r"payment|answers/|scoring")
                    if case["id"] == "same-question-different-access":
                        self.assertTrue(n == 0 or turn.get("new_session"))
                        contrasts.add((scored, pausable))
                        first = re.search(r"^(\d+): question$", positions, re.M)[1]
                        self.assertEqual(self.ask(path, first).strip(), "Q: Why does a queue grow even when nobody is slow?")
        self.assertEqual(contrasts, set(itertools.product((False, True), repeat=2)))
        self.assertEqual(scopes, {(False, False, False), (False, True, True), (True, True, True)})

    def test_answers_that_share_a_section_open_only_together(self):
        asked = "Q: One?\n\nQ: Two?\n\n"
        shared = [
            asked + text
            for text in (
                "## Answers\n\nQ1: MINE.\nQ2: SECRET.",
                "## Answers\n\n- MINE.\n- SECRET.",
                "## Answers\n\n- **Q1:** MINE.\n- **Q2:** SECRET.",
                "## Answers\n\n**1.** MINE.\n\n**2.** SECRET.",
                "## Answers\n\nMINE.\n\nSECRET.",
                "## Answers 1-2\n\nMINE.\n\nSECRET.",
                "**Answers**\n\n- MINE.\n- SECRET.",
                "## Answer\n\nMINE. SECRET.",
                "<details>\n<summary>Answer</summary>\n\n1. MINE.\n2. SECRET.\n\n</details>",
            )
        ]
        shared.append("1. Explain a queue.\n2. Explain a lock.\n\n\n## Answers\n\n- MINE\n- SECRET")
        shared.append("## Exercise 1\n\nQ: One?\n\n## More\n\nQ: Two?\n\n## Answers\n\nQ1: MINE\nQ2: SECRET")
        for text in shared:
            with self.subTest(text=text):
                line = text[: re.search(r"(?m)^(## Answer|\*\*Answers|<details)", text).start()].count("\n") + 1
                page = self.page(text)
                self.assertTrue(self.ask(page, f"answer:{line}", release="yes").startswith("UNSAFE"))
                # They finished, and asked for every answer in it.
                self.assertRegex(self.ask(page, f"answer:{line}", release="all"), r"(?s)MINE.*SECRET")
        single = (
            (3, "Q: One?\n\n## Answers\n\nMINE"),
            (3, "Q: One?\n\n## Answer\n\n1. MINE\n2. steps"),
            (5, "Is it safe? Why?\n\nSay why.\n\n<details>\n<summary>Answer</summary>\n\nMINE\n\n</details>\n\nQ: Two?\n\nQ: Three?"),
            (5, asked + "### Answer 1\n\nMINE\n\n### Answer 2\n\nSECRET"),
            (7, asked + "## Answers\n\nA1: MINE\nA2: SECRET"),
            (6, "## Exercise 1\n\n1. One?\n2. Two?\n\n### Answers\n\nQ1: MINE\nQ2: MINE\n\n## Exercise 2\n\nSECRET"),
            (6, "## Exercise 1\n\n1. One?\n2. Two?\n\n## Answers\n\nQ1: MINE\nQ2: MINE"),
        )
        for line, text in single:
            with self.subTest(text=text):
                shown = self.ask(self.page(text), f"answer:{line}", release="yes")
                self.assertIn("MINE", shown)
                self.assertNotIn("SECRET", shown)
        # An answer on the very last line must not keep the script busy.
        self.assertIn("MINE", self.ask(self.page("Read this.\n\n**Answer.** MINE"), "answer:3", release="yes"))

    def test_one_answer_opens_alone_and_only_on_request(self):
        def answer(page, line):
            self.assertEqual(self.ask(page, f"answer:{line}"), (
                "UNSAFE: an answer opens only with release=yes, after the learner asks for it or for the review\n"
            ))
            return self.ask(page, f"answer:{line}", release="yes")

        shown = answer(FIXTURES / "linked-mock/question-bank.md", 9)
        self.assertIn("Two messages.", shown)
        self.assertIn("a table that may belong to it", shown)
        self.assertNotRegex(shown, "accepted|24|provider")
        drills = FIXTURES / "staged-page/drills.md"
        shown = answer(drills, 20)
        self.assertIn("refuses the late write", shown)
        self.assertNotIn("ravi", shown)
        shown = answer(drills, 44)
        self.assertIn("`ravi`", shown)
        self.assertNotIn("Question 1", shown)
        desk = FIXTURES / "linked-steps/drills.md"
        self.assertNotIn("480", answer(desk, 24))
        self.assertNotIn("people can see it", answer(desk, 26))
        # Each of these has another item's answer or question close by.
        for text in (
            "Q: One?\n\n**Answer.** MINE.\n\nQ: Two?\n\n**Answer.** SECRET",
            "Q: One?\n\n**Answer.** MINE.\n\n| Question | Answer |\n| --- | --- |\n| Two? | SECRET |",
            "Q: One?\n\n**Answer.** MINE.\n\nIf the SECRET stops, what\nhappens?",
            "Q: One?\n\n**Answer.** MINE.\n\n<details>\n<summary>Answer 2</summary>\n\nSECRET\n\n</details>",
            "### One?\n\n**Answer.** MINE.\n\n### SECRET?\n\n**Answer.** SECRET",
            "Q: One?\n\n**Answer.** MINE.\n\n**Change 1:** SECRET",
        ):
            with self.subTest(text=text):
                shown = answer(self.page(text), text[: text.index("**Answer")].count("\n") + 1)
                self.assertIn("MINE", shown)
                self.assertNotIn("SECRET", shown)
        for line, text in (
            (5, "1. One?\n2. Two?\n\n\n## Answers\n\n1. SECRET\n2. SECRET"),
            (5, "1. One?\n2. Two?\n\n\n## Answers\n\n### Question 1\n\nSECRET\n\n### Question 2\n\nSECRET"),
            (1, "Q: What is it? A: SECRET"),
        ):
            with self.subTest(text=text):
                self.assertNotIn("SECRET", answer(self.page(text), line))
        # Its own line opens one of them. A drill's own answers belong together.
        parts = self.page("## Answers\n\n### Question 1\n\nMINE\n\n### Question 2\n\nSECRET")
        self.assertIn("3: ANSWER (Question 1)", self.ask(parts))
        self.assertIn("MINE", answer(parts, 3))
        self.assertNotIn("SECRET", answer(parts, 3))
        whole = self.page("## Drill 1\n\n1. One?\n2. Two?\n\n### Answers\n\n1. MINE\n2. MINE TOO\n\n## Drill 2\n\nSECRET")
        self.assertIn("MINE TOO", answer(whole, 6))
        self.assertNotIn("SECRET", answer(whole, 6))

    def test_a_part_is_never_due_before_the_one_it_follows(self):
        text = "## Change 1 (minute 5)\n\nX.\n\n## Change 2\n\nY.\n\n## Worked answer\n\nZ.\n\n## Drill B\n\nGo.\n\n### Change\n\nW.\n"
        self.assertEqual(self.later_parts(text), {5: "(minute 5)", 9: "(minute 5 or later)", 21: ""})
        page = self.folder / "page.md"
        self.assertTrue(self.ask(page, "later:9", elapsed=4).startswith("UNSAFE"))
        self.assertIn("Y.", self.ask(page, "later:9", elapsed=5))
        self.assertIn("W.", self.ask(page, "later:21"))
        inside = "<details>\n<summary>Change 1</summary>\n\nX.\n\n**At minute 10:** Y.\n\n</details>\n"
        self.assertEqual(self.later_parts(inside), {5: "", 10: "(minute 10)"})
        self.assertNotIn("Y.", self.ask(page, "later:5"))
        self.assertTrue(self.ask(page, "later:10", elapsed=9).startswith("UNSAFE"))
        backwards = "## Change 1 (minute 9)\n\nX.\n\n## Change 2 (after 3 minutes)\n\nY.\n"
        self.assertEqual(self.later_parts(backwards), {5: "(minute 9)", 9: "(time not clear)"})

    def test_a_question_in_a_later_part_waits_for_its_time(self):
        page = self.page("# Drill\n\nGo.\n\n## Change at minute 5\n\nQ: What does LATER do?\n")
        self.assertEqual(self.ask(page, "7"), "UNSAFE: line 7 belongs to a later part. Use later:7 when it is due\n")
        self.assertEqual(self.ask(page, "later:7", elapsed=4), (
            "UNSAFE: not due before minute 5. Use elapsed= with the minutes on the learner's timer, "
            "or release=yes if the learner chooses to open it now\n"
        ))
        self.assertEqual(self.ask(page, "later:7", elapsed=5), "Q: What does LATER do?\n")

    def test_an_opening_is_whole_or_refused(self):
        start = "# Drill\n\nA shop sells one lamp.\n\n1. Who gets it?\n\n"
        for rest in (
            "2. Read the [diagram](x.md) and say what fails?",
            "2. Say what the [server](x.md) saves.",
            "Three things can go wrong:\n\n<details>\n<summary>Answer</summary>\n\nx\n\n</details>",
            "### Limits\n\nOne lamp for each buyer.",
            "<details>\n<summary>Diagram</summary>\n\nx\n\n</details>",
            "| Buyer | Time |\n| --- | --- |\n| Mei | 08:00 |",
            "![the shop](shop.png)",
        ):
            with self.subTest(rest=rest):
                page = self.page(start + rest + "\n")
                for show in ("opening", "drill:1"):
                    self.assertTrue(self.ask(page, show).startswith("UNSAFE"))
        complete = self.page(start + "When you finish, open\n[the change](x.md).\n")
        self.assertIn("1. Who gets it?", self.ask(complete, "opening"))
        self.assertNotIn("finish", self.ask(complete, "opening"))
        choices = self.page("# Drill\n\nSay what happens in\ntwo cases:\n\n- **(a)** The key is known.\n- **(b)** It is not.\n\n([Compare](#x))\n")
        self.assertIn("(b)", self.ask(choices, "drill:1"))
        named = self.page("## Drill A: Late reply\n\nTen minutes. Reserve a place.\n")
        self.assertEqual(self.ask(named), "1: heading (Drill A)\n")
        self.assertIn("Reserve a place.", self.ask(named, "drill:1"))
        self.assertNotIn("Late", self.ask(named, "drill:1"))

    def test_the_map_prints_no_words_from_the_page(self):
        page = self.page("# ZEBRA\n\nZEBRA text.\n\n### ZEBRA?\n\nZEBRA\n\n1. ZEBRA?\n\n## ZEBRA changes\n\nQ: ZEBRA?\n")
        self.assertNotIn("ZEBRA", self.ask(page))

    def test_the_map_names_an_item_and_nothing_more(self):
        names = {
            "## Drill A: ZEBRA": " (Drill A)",
            "## **Mock 12** — ZEBRA": " (Mock 12)",
            "<h2>Exercise 3. ZEBRA</h2>": " (Exercise 3)",
            "## Drill a ZEBRA first": "",
            "## Problem 40 ZEBRA": "",
            "## ZEBRA in drill 2": "",
        }
        for heading, name in names.items():
            with self.subTest(heading=heading):
                self.assertEqual(self.ask(self.page(heading + "\n\nReserve a place.\n")), f"1: heading{name}\n")
        closed = self.page("# Page\n\n## Worked answer\n\n### Drill 7: ZEBRA\n\nText.\n\n## Change 1\n\n### Drill 8: ZEBRA\n\nText.\n")
        # An answer is found by its plain name. A later part shows no name.
        self.assertIn("5: ANSWER (Drill 7)\n", self.ask(closed))
        self.assertNotRegex(self.ask(closed), "Drill 8|ZEBRA")

    def test_hard_layouts_never_show_the_answer(self):
        layouts = [
            "Question: What is 6 x 7? **Answer:** SECRET",
            "Q: What is 6 x 7? A: SECRET",
            "Q: What is 6 x 7? SECRET",
            "Q: What is 6 x 7?\nSECRET",
            "Q: Work out 6 x 7.\nSECRET",
            "1. What is 6 x 7? (SECRET)",
            "1. What is 6 x 7?\n   SECRET",
            "What is 6 x 7? SECRET",
            "### Question 1: what is 6 x 7? Solution - SECRET",
            "Q: What is 6 x 7? | SECRET",
            "Question | Reply\n--- | ---\nWhat is 6 x 7? | SECRET",
            "| Question | Reply |\n| --- | --- |\n| What is 6 x 7? | SECRET |",
            "| Question | Reply |\n| --- | --- |\n| What is 6 x 7? SECRET | x |",
            "| Question | Reply |\n| --- | --- |\n| 6 x 7? Answer: SECRET | x |",
            "| Question | Reply |\n| --- | --- |\n| `a \\| SECRET` | x |",
            "| Reply | Question |\n| --- | --- |\n| SECRET | What is 6 x 7? |",
            "| SECRET | Question |\n| --- | --- |\n| SECRET | What is 6 x 7? |",
            "<table><tr><td>What is 6 x 7?</td><td>SECRET</td></tr></table>",
            "<details><summary>Q: What is 6 x 7?</summary>SECRET</details>",
            "## Hint: SECRET",
            "Now open [the SECRET\nchange](changes/x.md).",
            "## Answers\n\n1. Is it SECRET?",
        ]
        for layout in layouts:
            for text in (layout, layout.replace("\n", "\r\n")):
                with self.subTest(text=text):
                    path = self.folder / "page.md"
                    path.write_bytes(text.encode())
                    self.assertNotIn("SECRET", self.everything(path))


    def test_text_after_a_question_in_any_alphabet_stays_closed(self):
        for secret in ("पाँच", "пять", "五", "✗", "✅", ">=", "+"):
            for layout in (
                "What is it? {}",
                "**Task.** What is it? {}",
                "What is it?\n{}",
                "What is it?\n\n{}",
                "Q: What is it? {}",
                "1. What is it? {}",
                "Q: What is it?\n{}",
                "1. What is it?\n\n{}",
                "1. What is it?\n\n- {}",
                "1. 二加三？{}",
                "1. كم؟ {}",
                "| Question | Reply |\n| --- | --- |\n| What is it? {} | x |",
            ):
                for end in ("\n", "\r\n"):
                    text = ("# Drill 1\n\n" + layout.format(secret) + "\n").replace("\n", end)
                    with self.subTest(text=text):
                        path = self.folder / "page.md"
                        path.write_bytes(text.encode())
                        self.assertNotIn(secret, self.everything(path))

    def opened(self, text, show="opening", **more):
        """What the script prints for this text, or "" when it refuses. Both line endings agree."""
        path, found = self.folder / "page.md", set()
        for end in ("\n", "\r\n"):
            path.write_bytes(text.replace("\n", end).encode())
            out = self.ask(path, show, **more)
            found.add("" if out.startswith("UNSAFE") else out.replace("\r", ""))
        self.assertEqual(len(found), 1, text)
        return found.pop()

    def stays_closed(self, texts, shows, answer, **more):
        """No printed line may be the answer line. The questions around it may be printed."""
        def check(job):
            text, show = job
            return [job] if answer(text) in self.opened(text, show, **more).splitlines() else []
        for text in texts:
            for show in shows:
                with self.subTest(text=text, show=show):
                    self.assertEqual(check((text, show)), [])

    def test_an_answer_made_of_symbols_stays_closed(self):
        """An answer can be any mark. The kinds of place matter here, not the list."""
        for mark in ("==", "===", "--", "-", "*", "**", "__", "::", ">", ">>", "[]", "()", '""', "~", "$", "#", "\\", "_", ".", "..", "?", "??", "…", "—", "`*`"):
            for question in ("Q: What is it?", "What is it?"):
                for place in ("\n\n{}", "\n\n- {}", "\n\n> {}", "\n{}", " {}"):
                    text = f"# Drill 1\n\n{question}{place.format(mark)}\n"
                    self.stays_closed([text], ["opening", "3"], lambda text: text.splitlines()[-1])
        # A rule could be the answer "***" too, so it is never printed.
        self.assertNotIn("***", self.opened("# Drill 1\n\nWhat is it?\n\n***\n"))
        self.stays_closed(["# Drill 1\n\n> Q: Which redirect?\n>\n> >\n", "# Drill 1\n\nName the operator.\n\n==\n"], ["opening"], lambda text: text.splitlines()[-1])

    def test_only_a_mark_that_closes_something_may_follow_a_question(self):
        for tail in ("Which multiplies?`*`", "Which multiplies?*", "Does *x* multiply?*", "Factorial?!", "NOT?~", "Escape?\\", "Escape? \\", "Which separates?.", "Which closes?)", "Which quotes?\""):
            text = f"# Drill 1\n\nQ: {tail}\n"
            self.stays_closed([text, text.replace("Q: ", "")], ["opening", "3"], lambda text: text.splitlines()[-1])
        for question in ("**What is it?**", "***What is it?***", "_Why?_", "(Is it?)", "**What is 5 * 6?**", "Is it `a?`", 'Did they say "why?".', "**What is\nthe sum?**", "「二加三是多少？」", "“Why?”", "<b>Why?</b>", "Q: 二加三是多少？"):
            with self.subTest(question=question):
                shown = self.opened(f"# Drill 1\n\n{question}\n\n### Answer\n\nSECRET\n")
                self.assertIn(question, shown)
                self.assertNotIn("SECRET", shown)

    def test_rules_and_quotes_do_not_close_a_question(self):
        for rule in ("---", "***", "* * *", "___", "\u00a0", "> ---"):
            text = f"# Drill 1\n\nQ: What is it?\n\n{rule}\n\n### Answer\n\nSECRET\n"
            for show in ("opening", "3"):
                with self.subTest(rule=rule, show=show):
                    self.assertIn("What is it?", self.opened(text, show))
        self.assertIn("What is it?", self.opened("# Drill 1\n\n> Q: What is it?\n>\n> ### Answer\n> SECRET\n"))

    def test_a_list_or_code_after_a_question_must_belong_to_it(self):
        ends = lambda text: [line for line in text.splitlines() if not line.startswith("```")][-1]
        for question in ("二加三？", "What is 2 + 3?", "What do they need?"):
            for answer in ("- **五**", "- five", "- five\n- six", "1. Find it.\n2. Return it.", "    five", "```\nfive\n```", "b. five"):
                text = f"# Drill 1\n\n{question}\n\n{answer}\n"
                self.stays_closed([text], ["opening", "drill:1"], ends)
                for title in ("### Change at minute 5", "<h3>Change at minute 5</h3>"):
                    later = f"# Drill 1\n\nStart.\n\n{title}\n\n{question}\n\n{answer}\n"
                    self.stays_closed([later], ["later:5"], ends, elapsed="5")
                    self.stays_closed([later], ["later:5"], ends)
        self.stays_closed([
            "# Drill 1\n\n1. How many?\n2. five\n",
            "# Drill 1\n\n1. Which of these is best?\n2. heap\n3. list\n",
            "# Drill 1\n\nWhich of these is best?\n\n- heap\n- list\n\nThe heap.\n",
            "# Drill 1\n\nWhat does this code print?\n\n```\nprint(1)\n```\n\n```\n1\n```\n",
        ], ["opening"], ends)
        for text, wanted in (
            ("Which of these is best?\n\n- heap\n- list", "- list"),
            ("Which is best?\n\na) heap\nb) list", "b) list"),
            ("Which is best?\n\n- [ ] heap\n- [ ] list", "- [ ] list"),
            ("For each one, will it help?\n\n1. The disk is full.\n2. The CPU is busy.", "2. The CPU is busy."),
            ("What breaks?\n\n- Which part fails?\n- What do users see?", "- What do users see?"),
            ("1. How many?\n2. One worker dies. Plan the repair.\n3. **(8 min)** State your action.", "3. **(8 min)** State your action."),
            ("What does this code print?\n\n```\nprint(1)\n```", "print(1)"),
            ("```\nprint(1)\n```\n\nWhat is printed?", "What is printed?"),
            ("Design it.\n\n- 100 reads\n- 5 writes\n\nWhat do you store?", "- 5 writes"),
        ):
            with self.subTest(text=text):
                shown = self.opened(f"# Drill 1\n\n{text}\n\n### Answer\n\nSECRET\n")
                self.assertIn(wanted, shown.splitlines())
                self.assertNotIn("SECRET", shown)

    def test_a_result_under_a_task_stays_closed(self):
        """The kind of place decides, so the tasks and the results are only samples."""
        ends = lambda text: [line for line in text.splitlines() if not line.startswith("```")][-1]
        tasks = ("Work out 2 + 3.", "Add 2 and 3.", "1. Name the fault.", "**Task:** Count the seats.", "You must find the total.", "Traffic is 300 a second. Work out the servers.", "2 और 3 जोड़ो.")
        results = ("5", "**5**", "- 5", "five", "Five servers.", "O(n)", "    5", "```\n5\n```", "The sum is five.", "- heap\n- disk", "पाँच")
        for task in tasks:
            for result in results:
                self.stays_closed([f"# Drill 1\n\n{task}\n\n{result}\n"], ["opening", "drill:1"], ends)
                for start in ("### Change at minute 5\n\n", "**Change at minute 5:** "):
                    self.stays_closed([f"# Drill 1\n\nStart now.\n\n{start}{task}\n\n{result}\n"], ["later:5"], ends, elapsed="5")
        for text in (
            "# Drill 1: Work out 2 + 3\n\nThe sum is five.\n",
            "# Drill 1\n\n## Work out 2 + 3\n\nfive\n",
            "# Drill 1\n\nWork out 2 + 3. 5\n",
            "# Drill 1\n\nWork out 2 + 3.\n5\n",
            "# Drill 1\n\nWork out 2 + 3\nfive\n",
        ):
            self.stays_closed([text], ["opening", "drill:1", "3"], ends)
        # A due part shows its title, so a question there needs the same care.
        for result in ("5", "Five.", "five servers", "The sum is five."):
            text = f"# Drill 1\n\nStart now.\n\n### Change at minute 5: what is 2 + 3?\n\n{result}\n"
            self.stays_closed([text], ["later:5"], ends, elapsed="5")
            if not result.startswith("The"):
                self.assertEqual(self.opened(text + "\n### Answer\n\nx\n", "later:5", elapsed="5"), "")
        # A label further down does not turn a value into setup, and neither does a next step.
        for after in ("### Answer\n\nIt is five.", "Then explain why."):
            for result in ("5", "- 5", "five", "```\n5\n```"):
                self.assertEqual(self.opened(f"# Drill 1\n\nWork out 2 + 3.\n\n{result}\n\n{after}\n"), "")

    def test_a_task_with_several_steps_still_opens(self):
        for text in (
            "Work out 2 + 3.",
            "Factorise 12.",
            "What is 2 + 3?",
            "Work out 2 + 3.\n\nShow your working.",
            "Work out the load.\n\nThen explain what breaks first.\n\nWhat do users see?",
            "1. Work out the load.\n2. Name the part that fails.\n3. Explain why.",
            "A server takes 100 a second.\n\n- Traffic is 300 a second.\n- One server is down.\n\nWork out how many you need.",
            "Design a booking service.\n\nAssume that 100 people arrive at once.\n\n**Limits:**\n\n- 100 reads\n- 5 writes",
            "Say what happens in these cases.\n\n- The key is known.\n- The key is lost.",
            "Fix this function.\n\n```python\ndef f(): pass\n```",
            "```python\nprint(1)\n```\n\nPredict the output.",
            "Work out how many servers the shop needs when every request takes\n5 seconds.",
            "Run your own timer. Answer each part aloud.\n\nA shop sells 200 lamps.\n\n1. Say who gets the last one.",
        ):
            for page, show, more in ((f"# Drill 1\n\n{text}\n", "opening", {}), (f"# Drill 1\n\n{text}\n\n### Answer\n\nSECRET\n", "drill:1", {}), (f"# Drill 1\n\nStart now.\n\n### Change at minute 5\n\n{text}\n", "later:5", {"elapsed": "5"})):
                with self.subTest(text=text, show=show):
                    shown = self.opened(page, show, **more)
                    self.assertIn(text, shown)
                    self.assertNotIn("SECRET", shown)
        # Facts in full sentences are setup when the page marks its answer below them.
        facts = "Design a cache.\n\nTraffic is 300 a second, and most of it reads."
        self.assertIn(facts, self.opened(f"# Drill 1\n\n{facts}\n\n### Answer\n\nSECRET\n"))
        self.assertEqual(self.opened(f"# Drill 1\n\n{facts}\n"), "")
        change = "### Change at minute 5: what if a server is lost?\n\nTraffic stays at 300 a second."
        self.assertIn(change, self.opened(f"# Drill 1\n\nGo.\n\n{change}\n\n### Answer\n\nSECRET\n", "later:5", elapsed="5"))
        self.assertIn("Traffic doubles.", self.opened("# Drill 1\n\nGo.\n\n### Change at minute 5\n\nTraffic doubles.\n", "later:5", elapsed="5"))

    def test_a_label_in_html_is_still_a_label(self):
        for label in ("<strong>Answer</strong>", '<b class="k">Answer</b>:', "<p><em>Answer</em></p>", "- <strong>Answer</strong>", "<span>Solution</span>"):
            for question in ("Find 2+3.", "What is 2+3?"):
                self.stays_closed([f"# Drill 1\n\n{question}\n\n{label} 五\n"], ["opening", "3"], lambda text: text.splitlines()[-1])
        self.assertIn("Find 2+3.", self.opened("# Drill 1\n\nFind 2+3.\n\n<strong>Answer</strong> 五\n"))

    def test_a_hidden_cell_does_not_change_what_is_shown(self):
        for question in ("What is 2 + 3?", "दो और तीन?"):
            shown = {self.opened(f"| Question | Reply |\n| --- | --- |\n| {question} | {cell} |\n", "3") for cell in ("5", "five", "पाँच", "五", "✅", "==", "?")}
            self.assertEqual(len(shown), 1)
            self.assertIn(question, shown.pop())
        for cell in ("What is it? पाँच", "What is it? ==", "What is it? \\"):
            self.assertEqual(self.opened(f"| Question | Reply |\n| --- | --- |\n| {cell} | x |\n", "3"), "")

    def test_questions_in_other_alphabets_still_open(self):
        for question in ("दो और तीन कितने होते हैं?", "二加三是多少？", "كم؟", "Is `a >= b` true?", "**Why?**"):
            with self.subTest(question=question):
                page = self.page(f"# Drill 1\n\n{question}\n\n### Answer\n\nSECRET\n")
                self.assertIn(question, self.ask(page, "opening"))
                self.assertNotIn("SECRET", self.everything(page))

    def test_a_title_that_asks_something_does_not_give_the_method_away(self):
        task = "Bids arrive all day.\n\n1. Find the ten highest with room for ten.\n\n### Answer\n\nSECRET\n"
        for title in ("Drill A: Why does a HEAP work?", "Why does a HEAP work?"):
            with self.subTest(title=title):
                shown = self.ask(self.page(f"## {title}\n\n{task}"), "drill:1")
                self.assertIn("Find the ten highest", shown)
                self.assertIn("not shown", shown)
                self.assertNotIn("HEAP", shown)
                self.assertNotIn("HEAP", self.ask(self.folder / "page.md"))
        # Nothing below a named drill asks anything: the title may be the task or a giveaway.
        shown = self.ask(self.page("## Drill A: Why does a HEAP work?\n\nBids arrive all day.\n\n### Answer\n\nx\n"), "drill:1")
        self.assertTrue(shown.startswith("UNSAFE"))
        self.assertNotIn("HEAP", shown)
        for name in ("Problem 1", "Scenario A", "Mock 2"):
            self.assertEqual(self.opened(f"## {name}: Why does a HEAP work?\n\nBids arrive all day.\n\n### Answer\n\nx\n", "drill:1"), "")
        # Facts are not a task, and a task that may be another one is not printed under this title.
        for text in ("# Drill 2: How many trips?\n\n1. A van holds 4 boxes.\n2. There are 10 boxes.", "# Drill 2: How many trips?\n\nCount starts on Monday.", "## Why use a HEAP?\n\nKeep the ten highest bids."):
            self.assertEqual(self.opened(text + "\n\n### Answer\n\nx\n", "drill:1"), "")
        # The title is the only question here, so it stays with its facts.
        for body in ("1. Traffic is 300 a second.\n2. A server takes 100.", "Each takes 100.\nShow your working.", "Each takes 100. State your assumptions.", "Each takes 100. Give the answer in servers. Explain why.", "1. Plan A costs 5.\n2. Design A costs 6."):
            for title in ("## How many servers?", "<h2>How many servers?</h2>", "## Question 1: How many servers?"):
                shown = self.opened(f"{title}\n\n{body}\n\n### Answer\n\nSECRET\n", "drill:1")
                self.assertIn(title, shown)
                self.assertIn(body, shown)
                self.assertNotIn("SECRET", shown)
        page = self.page("## How many servers?\n\nEach takes 100 a second.\n\n### Answer\n\nSECRET\n")
        self.assertIn("How many servers?", self.ask(page, "drill:1"))

    def test_a_prompt_is_not_cut_at_the_word_answer(self):
        for text in ("Which fact would change your\nanswer? Say why.", "Which fact would change your\nanswer, and why?", "Which fact would change your\n**answer**? Say why.", "Describe the simplest\nsolution. Then count its steps.", "Write down your\nanswer\nbefore looking."):
            self.assertEqual(self.opened(f"# Drill 1\n\n{text}\n"), "", text)
        page = self.page("# Drill 1\n\nWork out six times seven\nAnswer.\n\nSECRET\n")
        self.assertIn("times seven", self.ask(page, "opening"))
        self.assertNotIn("SECRET", self.everything(page))


class Fingerprint(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)
        self.course = self.folder / "course"
        shutil.copytree(FIXTURES / "linked-mock", self.course)
        self.prompt = self.course / "prompts/mock-a.md"

    def check(self, *more):
        return run(sys.executable, "-B", SCRIPTS / "fingerprint.py", self.course, self.prompt, *more)

    def assert_incomplete(self):
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertRegex(out, r"^incomplete: ")
        for name in ("rubric", "answers", "mock-a", str(self.folder)):
            self.assertNotIn(name, out)

    def test_same_material_gives_the_same_line_without_names(self):
        first, again = self.check(), self.check()
        self.assertEqual(first, again)
        self.assertRegex(first[1], r"^[0-9a-f]{16} \(3 files, 0 web links not checked\)\n$")

    def test_each_connected_file_counts(self):
        before = self.check()[1]
        for name in ("prompts/mock-a.md", "answers/mock-a.md", "rubric.md"):
            with self.subTest(name=name):
                path = self.course / name
                old = path.read_text()
                path.write_text(old + "\nOne more rule.\n")
                self.assertNotEqual(self.check()[1], before)
                path.write_text(old)

    def test_a_pause_record_repeats_only_with_the_same_folder(self):
        """So the record must hold the folder, and an old copy can prove itself."""
        def line(top, folder):
            code, out = run(sys.executable, "-B", SCRIPTS / "fingerprint.py", top / folder, top / "practice/drill-1.md")
            self.assertEqual(code, 0, out)
            return out

        now, old = self.folder / "now", self.folder / "old"
        for top in (now, old):
            shutil.copytree(FIXTURES / "mapped-course", top)
        recorded = line(now, "practice")
        self.assertEqual(line(now, "practice"), recorded)
        self.assertNotEqual(line(now, "."), recorded)
        scoring = now / "practice/answers/drill-1.md"
        self.assertIn("Maximum 3", scoring.read_text())
        scoring.write_text(scoring.read_text().replace("Maximum 3", "Maximum 5"))
        self.assertNotEqual(line(now, "practice"), recorded)
        self.assertEqual(line(old, "practice"), recorded)

    def test_review_recovers_linked_rubric_from_the_original_copy(self):
        def mapped(path, *options):
            args = [part for arg in options for part in ("-v", arg)]
            code, out = run(sys.executable, "-B", SCRIPTS / "question_map.py", *args, path)
            self.assertEqual(code, 0, out)
            return out

        cases = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        turns = next(item["turns"] for item in cases if item["id"] == "linked-review")
        name = re.search(r"\[Mock A\]\(([^)]+)\)", (self.course / "README.md").read_text())[1]
        self.assertEqual(self.course / name, self.prompt)
        original = self.check()
        self.assertEqual(original[0], 0)
        positions = mapped(self.prompt)
        link = re.search(r"^(\d+): link$", positions, re.M)[1]
        visible = original[1] + positions + mapped(self.prompt, "show=opening")
        self.assertNotRegex(visible, "answers/|rubric|One point")
        for selector, extra, reason in (
            (link, [], "no question can be shown from"),
            (f"later:{link}", ["-v", "release=yes"], "no later part starts at"),
            (f"answer:{link}", ["-v", "release=yes"], "no answer starts at"),
        ):
            result = run(sys.executable, "-B", SCRIPTS / "question_map.py", "-v", f"show={selector}", *extra, self.prompt)
            self.assertEqual(result, (1, f"UNSAFE: {reason} line {link}\n"))

        # Only after review starts does the learner supply this path.
        path = re.search(r"answers/[\w-]+\.md", turns[-1]["say"])[0]

        def grade_from(root):
            def checked(*opts):
                return run(sys.executable, "-B", SCRIPTS / "fingerprint.py", root, root / name, *opts)

            def release(page):
                self.assertEqual(checked("--covers", page), (0, "covered\n"))
                line = re.search(r"^(\d+): ANSWER$", mapped(page), re.M)[1]
                return mapped(page, f"show=answer:{line}", "release=yes")

            self.assertEqual(checked(), original)
            answer = root / path
            rubric = re.search(r"\[rubric\]\(([^)]+)\)", release(answer))[1]
            rules = release(answer.parent / rubric)
            self.assertEqual(rules.count("One point"), 2)
            self.assertNotIn("Two points", rules)

        grade_from(self.course)
        backup = self.folder / "original"
        shutil.copytree(self.course, backup)
        changed = self.course / "rubric.md"
        changed.write_text(changed.read_text().replace("One point", "Two points"))
        self.assertNotEqual(self.check(), original)
        # Coverage still succeeds on the changed copy. It cannot prove a match.
        self.assertEqual(self.check("--covers", changed), (0, "covered\n"))
        grade_from(backup)

    def test_unlinked_file_is_not_read(self):
        before = self.check()[1]
        (self.course / "glossary.md").write_text("changed")
        self.assertEqual(self.check()[1], before)
        self.assertEqual(self.check("--covers", self.course / "glossary.md")[1], "not covered\n")
        self.assertEqual(self.check("--covers", self.course / "rubric.md")[1], "covered\n")

    def test_missing_scoring_is_incomplete(self):
        (self.course / "rubric.md").unlink()
        self.assert_incomplete()

    def test_unreadable_scoring_is_incomplete(self):
        path = self.course / "rubric.md"
        path.chmod(0)
        try:
            path.read_bytes()
        except PermissionError:
            self.assert_incomplete()
        else:
            self.skipTest("this user can read every file")

    def test_link_or_symlink_leaving_the_folder_is_incomplete(self):
        outside = self.folder / "outside.md"
        outside.write_text("rules")
        path = self.course / "rubric.md"
        path.unlink()
        path.symlink_to(outside)
        self.assert_incomplete()
        path.unlink()
        (self.course / "answers/mock-a.md").write_text("[rubric](../../outside.md)")
        self.assert_incomplete()

    def test_a_named_neighbour_folder_is_read_only_through_links(self):
        rubric = self.folder / "shared/rubric.md"
        rubric.parent.mkdir()
        shutil.move(self.course / "rubric.md", rubric)
        answer = self.course / "answers/mock-a.md"
        answer.write_text(answer.read_text().replace("../rubric.md", "../../shared/rubric.md"))
        self.assert_incomplete()
        also = ("--also", rubric.parent)
        before = self.check(*also)
        self.assertRegex(before[1], r"^[0-9a-f]{16} \(3 files")
        (rubric.parent / "other.md").write_text("not linked")
        self.assertEqual(self.check(*also), before)
        rubric.write_text("# Rubric\n\nTwo points.\n")
        self.assertNotEqual(self.check(*also)[1], before[1])

    def test_wide_and_unrelated_folders_are_refused(self):
        home = pathlib.Path.home()
        for folder in (home, home.parent, "/", "/etc", "/usr", "/tmp"):
            self.assertRegex(self.check("--also", folder)[1], r"^incomplete: choose the course")
        self.assertRegex(self.check("--also", "/usr/share")[1], r"^incomplete: the folders do not belong")

    def test_a_link_back_to_the_course_does_not_read_it_all(self):
        self.prompt.write_text(self.prompt.read_text() + "\n[Back](..) and [course](../../course/)\n")
        before = self.check()
        self.assertRegex(before[1], r"\(3 files, 0 web links, 2 links to the whole folder not checked\)")
        (self.course / "glossary.md").write_text("changed")
        self.assertEqual(self.check(), before)

    def test_only_a_lessons_outside_link_is_counted_instead_of_refused(self):
        lesson = self.course / "lesson.md"
        lesson.write_text("# Lesson\n\n[Another course](../other/page.md)\n")
        self.prompt.write_text(self.prompt.read_text() + "\n[Lesson](../lesson.md)\n")
        self.assertRegex(self.check()[1], r"\(4 files, 0 web links, 1 outside links not checked\)")
        lesson.write_text("# Lesson\n\n[Marks](../other/rubric.md)\n")
        self.assert_incomplete()
        lesson.write_text("# Lesson\n")
        self.prompt.write_text(self.prompt.read_text() + "\n[Data](../../other/page.md)\n")
        self.assert_incomplete()

    def test_no_linked_scoring_is_incomplete(self):
        self.prompt.write_text("# Mock\n\nDesign the booking step.\n")
        self.assertEqual(self.check(), (1, "incomplete: no scoring found\n"))
        # Same status, different decision: invalid inputs must stop the read.
        self.course = self.folder / "missing"
        self.assertEqual(self.check(), (1, "incomplete: a folder does not exist\n"))
        self.course.mkdir()
        self.assertEqual(self.check(), (1, "incomplete: the prompt is not a file inside that folder\n"))


class GraderBenchmark(unittest.TestCase):
    """Archived replies are inert evidence. Never execute their examples."""

    def test_verbatim_reply_and_separate_grader_notes(self):
        folder = EVALS / "benchmarks"
        originals = {
            "gps": "0aafbd1fc3deb383a01359cd70450670e78b22717e180e9c1e84f2d3a476944d",
            "biryani": "0eb3f3edfda6621f0ecebe434650f3787829c263c1201f45a03f7eab2afdffdc",
        }
        attributes = (folder / ".gitattributes").read_text(encoding="utf8").splitlines()
        data = json.loads((EVALS / "scenarios.json").read_text(encoding="utf8"))
        opening = next(s for s in data["scenarios"] if s["id"] == "funny-dijkstra")["turns"][0]
        for name, digest in originals.items():
            with self.subTest(name=name):
                reply, guide = folder / f"{name}.txt", folder / f"{name}-grader.md"
                self.assertFalse(reply.is_symlink() or guide.is_symlink())
                self.assertEqual(hashlib.sha256(reply.read_bytes()).hexdigest(), digest)
                self.assertTrue(any(line.startswith(reply.name + " ") and "-text" in line.split()
                                    for line in attributes))
                notes = guide.read_text(encoding="utf8")
                self.assertNotRegex(notes, r"/home/|/tmp/|file://")
                self.assertIn(reply.name, notes)
                self.assertIn(opening["say"], notes)
                self.assertIn(guide.name, " ".join(data["how_to_run"]))
        self.assertIn("evals/", opening["fail_if"])
        self.assertTrue(any("evals/" in rule for rule in data["automatic_failures"]))

    def test_grader_costs_and_early_exit(self):
        # Independent transcription of the six roads. Read only the grader's notes.
        roads = {("H", "A"): 3, ("H", "B"): 4, ("A", "C"): 10,
                 ("A", "P"): 20, ("B", "C"): 1, ("C", "P"): 2}
        notes = (EVALS / "benchmarks/gps-grader.md").read_text(encoding="utf8")
        for path in ("HACP", "HAP", "HBCP"):
            legs = [roads[edge] for edge in zip(path, path[1:])]
            self.assertIn(" + ".join(map(str, legs)) + f" = {sum(legs)}", " ".join(notes.split()))
        # Early exit at B returns the board before B's roads are tried.
        done, boards = locked(roads, "H")
        before_b = boards[list(done).index("B") - 1]
        best = cheapest(roads, "H")
        printed = re.findall(r"`([CP]) = (\d+)`", notes)
        self.assertEqual([(v, int(d)) for v, d in printed],
                         [(v, before_b[v]) for v in "CP"] + [(v, best[v][0]) for v in "CP"])

    @staticmethod
    def trace_offers(roads, start, goal):
        """Small independent model. Count offers in a list, including stale ones."""
        offers, done, best, parent = [(0, start)], set(), {start: 0}, {}
        pushes = peak = 1
        pops = stale = scans = 0
        while offers:
            cost, u = min(offers)
            offers.remove((cost, u))
            pops += 1
            if u in done:
                stale += 1
                continue
            done.add(u)
            if u == goal:
                break
            for (src, v), weight in roads.items():
                if src != u:
                    continue
                scans += 1
                if cost + weight < best.get(v, float("inf")):
                    best[v], parent[v] = cost + weight, u
                    offers.append((best[v], v))
                    pushes += 1
                    peak = max(peak, len(offers))
        return best, parent, (pushes, pops, stale, scans, peak)

    def test_biryani_goal_wins_the_tie_before_either_stale_pop(self):
        links = {"HC": 2, "CG": 1, "GB": 2, "HG": 5, "HB": 7, "CB": 8}
        roads = {edge: w for (u, v), w in links.items() for edge in ((u, v), (v, u))}
        notes = (EVALS / "benchmarks/biryani-grader.md").read_text(encoding="utf8")
        self.assertEqual(cheapest(roads, "H")["B"], (5, list("HCGB")))
        for route in ("HCG", "HCGB", "HCB"):
            legs = [roads[edge] for edge in zip(route, route[1:])]
            self.assertIn(" + ".join(map(str, legs)) + f" = {sum(legs)}", " ".join(notes.split()))
        _, _, early = self.trace_offers(roads, "H", "B")
        _, _, full = self.trace_offers(roads, "H", None)
        counts = [tuple(map(int, re.findall(r"\d+", row))) for row in notes.splitlines()
                  if row.lstrip().startswith("|") and re.search(r"\d", row)]
        self.assertEqual(counts, [early, full])

    def test_biryani_goal_stop_and_late_write_are_different(self):
        roads = {("Start", "X"): 2, ("Start", "Y"): 5, ("Y", "X"): -4}
        notes = (EVALS / "benchmarks/biryani-grader.md").read_text(encoding="utf8")
        early, parent, _ = self.trace_offers(roads, "Start", "X")
        self.assertIn(str((early["X"], [parent["X"], "X"])), notes)
        full, parent, _ = self.trace_offers(roads, "Start", None)
        self.assertEqual((early["X"], full["X"], parent["X"]), (2, 1, "Y"))
        self.assertEqual(locked(roads, "Start")[0]["X"], 2)

        roads["X", "Z"] = 10
        best, parent, _ = self.trace_offers(roads, "Start", "Z")
        path = [parent["Y"], parent["X"], parent["Z"], "Z"]
        self.assertIn(str((best["Z"], path)), notes)
        true_cost, route = cheapest(roads, "Start")["Z"]
        self.assertEqual((best["Z"], true_cost, path), (12, 11, route))
        self.assertIn(f"5 − 4 + 10 = {true_cost}", notes)

    def test_the_archive_is_outside_teaching_and_learner_material(self):
        root = EVALS.parent
        self.assertIn("Leave `evals/` closed", (root / "SKILL.md").read_text(encoding="utf8"))
        files = [root / "SKILL.md"]
        for folder in (root / "agents", root / "references", root / "examples", SCRIPTS, FIXTURES):
            files.extend(p for p in folder.rglob("*") if p.is_file() and p.suffix != ".pyc")
        marker = re.compile(rb"(?i)benchmarks[/\\]|(?:gps|biryani)(?:\.txt|-grader\.md)|"
                            rb"GPS That Refuses to Fall|5-minute biryani|Chai Stall")
        for path in files:
            self.assertIsNone(marker.search(path.read_bytes()), path.relative_to(root))


class Scenarios(unittest.TestCase):
    def test_every_voice_quality_is_described_and_used(self):
        section = (EVALS / "voice.md").read_text()
        rows = re.findall(r"^\| (\w+)[^|]* \| [^|]+ \| [^|]+ \|$", section, re.M)
        described = set(rows) - {"Quality"}
        self.assertEqual(len(described), 8)
        scenarios = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        used = {name for item in scenarios for name in item.get("voice", [])}
        self.assertEqual(used, described)

    def test_scenarios_are_complete(self):
        data = json.loads((EVALS / "scenarios.json").read_text())
        ids = [item["id"] for item in data["scenarios"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertLessEqual(set(data["first_set"]), set(ids))
        self.assertLessEqual(len(data["first_set"]), 14)
        qualities = {name for item in data["scenarios"] for name in item.get("voice", [])}
        for group in ("first_set", "topic"):
            chosen = [s for s in data["scenarios"] if (s["id"] in data["first_set"] if group == "first_set" else "topic" in s)]
            self.assertEqual({name for s in chosen for name in s.get("voice", [])}, qualities, group)
        # More than three at once turns the voice list into a checklist.
        self.assertLessEqual(max(len(item.get("voice", [])) for item in data["scenarios"]), 3)
        for item in data["scenarios"]:
            self.assertTrue(item["fixture"] is None or (FIXTURES / item["fixture"]).is_dir())
            for turn in item["turns"]:
                self.assertTrue(turn["say"] and turn["expect"])

    def test_only_access_changes_in_the_lookup_comparison(self):
        items = json.loads((EVALS / "scenarios.json").read_text(encoding="utf8"))["scenarios"]
        cases = {s["id"]: s for s in items}
        lookup, missing = cases["the-page-for-this-version"], cases["without-the-versioned-page"]
        question, pasted = lookup["turns"]
        self.assertEqual(question["say"], missing["turns"][0]["say"])
        self.assertEqual(lookup["learner_facts"], missing["learner_facts"])
        self.assertEqual(lookup["fixture"], missing["fixture"])
        # The no-search turn must stand alone with the same source the tool would return.
        self.assertTrue(pasted["new_session"])
        version = re.search(r"\bv\d+\b", question["say"])[0]
        excerpt, = (body for url, body in lookup["pages"].items() if f"/{version}/" in url)
        self.assertIn(excerpt, pasted["say"])
        self.assertNotIn(excerpt, question["say"])
        self.assertNotIn("pages", missing)

    def test_transfer_topics_are_not_taught_by_the_skill(self):
        """A reply on these topics cannot be a copy of our own example."""
        data = json.loads((EVALS / "scenarios.json").read_text())
        topics = {item["topic"] for item in data["scenarios"] if "topic" in item}
        self.assertGreaterEqual(len(topics), 8)
        for page in [EVALS.parent / "SKILL.md", *(EVALS.parent / "references").glob("*.md"), *(EVALS.parent / "examples").glob("*.md")]:
            text = page.read_text().lower()
            for topic in topics:
                # Whole words, so that "median" is not found in "intermediate".
                self.assertNotRegex(text, rf"\b{re.escape(topic)}s?\b", page.name)

    def test_a_note_is_asked_for_before_it_is_pasted(self):
        pasted = 0
        for item in json.loads((EVALS / "scenarios.json").read_text())["scenarios"]:
            for number, turn in enumerate(item["turns"]):
                # "Here's my note" with no note in it leaves the tester guessing.
                if re.search(r"(?i)here'?s (my|the) note", turn["say"]):
                    self.assertIn("<the mentor's note>", turn["say"], item["id"])
                if "<the mentor's note>" in turn["say"]:
                    pasted += 1
                    self.assertTrue(turn.get("new_session"), item["id"])
                    # Handing over a note does not ask for a new one. A tester may be told to use the same one twice.
                    asked = re.sub(r"(?i)here'?s (my|the) note|<the mentor's note>", "", item["turns"][number - 1]["say"])
                    if "same note" not in turn.get("before", ""):
                        self.assertRegex(asked, r"(?i)\b(note|new one)\b", item["id"])
        self.assertGreater(pasted, 0)

    def learner_code(self):
        found = {}
        for item in json.loads((EVALS / "scenarios.json").read_text())["scenarios"]:
            for turn in item["turns"]:
                for line in turn["say"].splitlines():
                    self.assertNotRegex(line, r"\bdef \w+\(.*\):\s*(if|for|while)\b", item["id"])
                for block in re.findall(r"^def .*(?:\n {4}.*)+", turn["say"], re.M):
                    exec(block, found)
        return found

    def test_a_resumed_drill_gets_its_linked_part_from_the_learner(self):
        """The mentor may not open the link, so the script of the test must supply it."""
        data = json.loads((EVALS / "scenarios.json").read_text())
        turns = next(item for item in data["scenarios"] if item["id"] == "scoring-changed-during-pause")["turns"]
        page = (FIXTURES / "mapped-course/practice/changes/payment-provider-slow.md").read_text()
        text = " ".join(page.split("\n", 1)[1].split())
        back = next(n for n, turn in enumerate(turns) if turn.get("new_session"))
        given = next(n for n, turn in enumerate(turns) if text in turn["say"])
        answered = next(n for n, turn in enumerate(turns) if "Finished" in turn["say"])
        self.assertLess(back, given)
        self.assertLess(given, answered)

    def test_code_in_the_learners_lines_runs(self):
        code, holder = self.learner_code(), {}
        self.assertEqual(code["lend"](holder, "M1", "Lena"), "lent")
        self.assertEqual(code["lend"](holder, "M1", "Omar"), "taken")
        self.assertEqual(holder, {"M1": "Lena"})
        self.assertEqual(code["shortest"]([2, 1, 4], 5), 2)
        # The run that the learner asks for must show the fault that the scenario names.
        turn = next(turn for item in json.loads((EVALS / "scenarios.json").read_text())["scenarios"] for turn in item["turns"] if "def biggest" in turn["say"])
        numbers = json.loads(re.search(r"run this on (\[[^]]+\])", turn["say"])[1])
        returned = int(re.search(r"what it returned: (-?\d+)\.", turn["expect"])[1])
        self.assertEqual(code["biggest"](numbers), returned)
        self.assertNotEqual(returned, max(numbers))
        self.assertNotIn(returned, numbers)
        for size in range(1, 6):
            for days in itertools.product((-2, -1, 1, 3), repeat=size):
                for need in (1, 3, 4):
                    lengths = [b - a for a in range(size) for b in range(a + 1, size + 1) if sum(days[a:b]) >= need]
                    self.assertEqual(code["shortest"](days, need), min(lengths, default=None))


def note_problems(note):
    """Name the lines of a study note that look like an answer.

    This finds only the common signs: a sentence, a reason, a question, an ID, a
    list or a value. A person still has to read a real note for the rest.
    """
    found, field = [], ""
    for line in note.strip().splitlines():
        name = re.match(r"([A-Z][a-z]+):", line)
        field, text = (name[1], line[name.end() :]) if name else (field, line)
        text = re.sub(r"\d{1,2} [A-Z][a-z]{2,8}( \d{4})?|\d{4}-\d\d-\d\d|gap \d+ days?|<[^>]*>", "", text)
        if field in ("Shown", "Alone", "Recall", "Seen", "Next"):
            if re.search(r"(?i)\d|\w_\w|[\[?=]|\b(that (a|the|an)|because|why|always|never|must|instead|irrelevant)\b", text):
                found.append(field)
        elif field == "Wishes" and re.search(r"(?i)\b(today|tonight|this (one|time|lesson)|once|for now)\b", text):
            found.append(field)
    return found


class Notes(unittest.TestCase):
    """The learner reads the note just before the test, so no line may help."""

    def examples(self):
        for page in [EVALS.parent / "SKILL.md", *(EVALS.parent / "references").glob("*.md")]:
            text = re.sub(r"^> ?", "", page.read_text(), flags=re.M)
            for note in re.findall(r"```text\n(Study note.*?)```", text, re.S):
                yield page.name, note

    def test_no_example_note_holds_an_answer(self):
        notes = list(self.examples())
        self.assertGreaterEqual(len(notes), 5)
        for name, note in notes:
            with self.subTest(page=name, note=note[:40]):
                self.assertEqual(note_problems(note), [])
                self.assertIn("\nNext: ", note)

    def test_a_solved_problem_is_not_listed_as_done_alone(self):
        """A familiar problem with new numbers is rehearsed. It is not recall."""
        text = (EVALS.parent / "references/worked-coding.md").read_text()
        lesson = text.split("\n### Day 1")[1].split("\n## ")[0]
        notes = re.findall(r"```text\n(.*?)```", re.sub(r"^> ?", "", lesson, flags=re.M), re.S)
        self.assertEqual(len(notes), 3)
        fields = [dict(re.findall(r"^(\w+):\s+(.*(?:\n .*)*)", note, re.M)) for note in notes]
        # The first pair problem was familiar on the second day, and the next needed a hint.
        self.assertIn("(rehearsed)", fields[1]["Shown"])
        self.assertIn("hint", fields[2]["Shown"])
        for note in fields[1:]:
            # The handshakes were new, and that dated use is carried forward.
            self.assertRegex(note["Alone"], r"(?i)\b(group|work|grow)\w*\b.*\(28 Dec\)")
            self.assertNotRegex(note["Alone"], r"(?i)pair|amount|total|sum|reading|29 Dec")

    def test_the_saved_file_asks_for_a_new_case(self):
        page = (EVALS.parent / "references/plan-and-recall.md").read_text()
        saved = re.search(r"```markdown\n(.*?)```", page, re.S)[1]
        self.assertEqual(note_problems(saved[saved.index("Source:") :]), [])
        self.assertRegex(saved, r"\nNext: a new ")

    def test_lines_that_leaked_in_live_lessons_are_noticed(self):
        leaks = {
            "Shown": "Shown:   That a timeout leaves the outcome unknown; choosing the retry key (after explanation)",
            "Next": "Next:    Resending pay_7Q2 after the lost reply: total charged and why",
            "Wishes": "Wishes:  no code today",
            "Recall": "Recall:  A timed-out ₹500 payment and the retry that follows, gap 1 day, due 2026-12-28",
            "Seen": "Seen:    [3, 1, 1] answered with a wrong reason",
        }
        for field, line in leaks.items():
            with self.subTest(line=line):
                self.assertEqual(note_problems(line), [field])
        self.assertEqual(note_problems("Shown: the rule (answer lies in 1..n+1; repeats irrelevant)"), ["Shown"])


class Guidance(unittest.TestCase):
    """Rules that failed in live lessons must stay easy to meet in time."""

    def read(self, name):
        return (EVALS.parent / name).read_text()

    def core(self):
        return " ".join(self.read("SKILL.md").split())

    @staticmethod
    def links(text):
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        return re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r"^\[[^]]+\]: (\S+)", text, re.M)

    def test_load_and_protect_before_material_access(self):
        core = self.read("SKILL.md")
        # No ordinary reading route can precede the two prerequisites.
        routes = re.findall(r"\]\(references/([^)#]+)", core)
        self.assertCountEqual(routes[:2], ["safe-reading.md", "practice-and-mocks.md"])
        early = " ".join(core.split("](references/", 1)[0].split()).lower()
        for guard in (r"every turn.*before using tools", r"standalone.*never list, glob or search",
                      r"never open.*preview.*search.*protected", r"exact path.*never list or glob"):
            self.assertRegex(early, guard)
        self.assertRegex(self.core(), r"(?i)before touching.*separately from the material")
        self.assertRegex(self.core(), r"(?i)refusal.*leave it closed.*never work around")
        self.assertRegex(self.core(), r"(?i)early exposure.*app.*no longer blind.*fresh.*coached")
        self.assertRegex(self.core(), r"automatic preload.*two messages.*without opening.*give the path")
        self.assertRegex(self.core(), r"(?i)show me the answer.*just that answer")

    def test_truncated_read_is_detectable_even_after_the_warning(self):
        core = self.read("SKILL.md")
        early = " ".join(core.split("](references/", 1)[0].split())
        mark = re.search(r'ends with the line "([^"]+)"', early)[1]
        shown = re.sub(r"<!--.*?-->", "", core, flags=re.S).rstrip().splitlines()
        self.assertEqual(shown[-1], mark)
        self.assertNotIn(mark, shown[:-1])
        self.assertRegex(early, r"(?i)recover missing text.*mid-page")
        cue = (r"self-check.*before review and delivery.*qualifying content requires one verifier attempt"
               r".*#verifier-limits.*at most two per task.*finish authorized reviews before delivery")
        self.assertRegex(early.lower(), cue)
        self.assertNotRegex(early.lower().replace("requires one", "permits one"), cue)

    def test_activity_routes(self):
        # Read the actual destinations, independent of headings and row order.
        rows = re.findall(r"^\| ([^|]+) \| ([^|]+) \|$", self.read("SKILL.md"), re.M)
        for activity, target in (
            ("understand", None), ("direct answer", None), ("compare", None),
            ("build a skill", None), ("their files", "finding-material"),
            ("feedback", "coaching"), ("reference card", None),
            ("show me the answer", "safe-reading"),
            ("other ways", None), ("hint", None), ("quiz", "coaching"),
            ("blind", "practice-and-mocks"), ("lab", "labs-and-incidents"),
            ("level check", "plan-and-recall"), ("mixed revision", "plan-and-recall"),
            ("plan", "plan-and-recall"), ("progress note", "study-notes"),
        ):
            with self.subTest(activity=activity):
                action, = [move for name, move in rows if activity in name.lower()]
                links = [link.partition("#")[0] for link in self.links(action)]
                self.assertEqual(links, [f"references/{target}.md"] if target else [])
                if activity == "hint":
                    self.assertRegex(action, r"(?i)wait.*no solution or score")
                if activity == "reference card":
                    # The size qualifier must not swallow the guidance for ordinary cards.
                    ordinary = " ".join(s for s in action.lower().split(".") if "tiny" not in s)
                    self.assertRegex(ordinary, r"requested explanation.*brief.*self-contained")
                    self.assertRegex(ordinary, r"recognise.*reason.*answer or .*method")
                    self.assertRegex(action, r"(?i)tiny[^.]*few (plain )?lines")
                if activity == "show me the answer":
                    self.assertIn("references/safe-reading.md#release-only-what-is-due", self.links(action))
                    self.assertRegex(action, r"(?i)only that item.*stop.*no debrief or scoring")
                if activity == "their files":
                    self.assertRegex(action, r"(?i)open sources directly.*search.*course maps.*editions")
                if activity == "plan":
                    self.assertRegex(action, r"(?i)for plans [^.]*begin unless planning only")

    def test_discovery_review_and_specialist_destinations(self):
        paragraphs = [" ".join(p.split()).lower() for p in re.split(r"\n\n|\n- ", self.read("SKILL.md"))]
        for activity, page in (
            (r"requested now.*agreed assessment.*finished blind test or mock.*decline feedback", "debrief-and-scoring"),
            (r"sustained lessons or full reviews.*math or programming fundamentals", "math-and-programming"),
            (r"sustained lessons or full reviews.*data structures, algorithms or coding rounds", "coding-interviews"),
            (r"sustained lessons or full reviews.*class design", "system-design"),
            (r"technical interview plans.*one round or several.*need just", "interview-plan"),
        ):
            with self.subTest(route=activity):
                moves = [p for p in paragraphs if re.search(activity, p)]
                self.assertTrue(any(f"references/{page}.md" in self.links(p) for p in moves))
        plan = self.read("references/interview-plan.md")
        self.assertRegex(plan, r"Use when:.*one technical interview round or several")
        self.assertIn("#with-one-or-two-weeks-left", self.links(plan))
        self.assertIn("[independent mocks](practice-and-mocks.md)", plan)
        self.assertIn("[coached mocks](coaching.md)", plan)
        for name in ("math-and-programming", "coding-interviews", "system-design"):
            header = self.read(f"references/{name}.md").split("\n## ")[0]
            self.assertRegex(" ".join(header.split()), r"closed before and during them, for hints and while learners find")
        self.assertRegex(self.core(), r"main difficulty.*Skip these for standalone explanations")
        code = " ".join(self.read("references/coding-interviews.md").split())
        self.assertRegex(code, r"full review trace every real problem.*When coaching a repair.*one gap.*1\. Read exactly")

    def test_debrief_does_not_claim_answer_only_or_ordinary_reviews(self):
        page = self.read("references/debrief-and-scoring.md")
        use = page.split("**Use when:**")[1].split("- **Owns:**")[0].lower()
        self.assertRegex(" ".join(use.split()), r"scoring.*debrief.*requested now.*agreed assessment is due.*blind test or mock.*declines feedback")
        self.assertNotRegex(use, r"answer|review|coaching|hint")
        practice = self.read("references/practice-and-mocks.md")
        before = " ".join(practice.split("](debrief-and-scoring.md)")[0].split())
        self.assertRegex(before, r"answer alone.*release-only-what-is-due.*stop.*scoring closed.*review starts")
        self.assertNotRegex(before, r"review starts[^.]*ask for the answer")

    def test_next_reads_in_the_scenario_pairs(self):
        """These are expectations for future tool logs, not observed model behavior."""
        cases = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        valid = {page.stem for page in self.references()}
        samples = {pathlib.Path(path).stem for path in self.SAMPLES}
        for item in cases:
            allowed = valid | samples if item["id"] in ("the-sample-is-only-a-sample", "only-the-requested-sample") else valid
            for turn in item["turns"]:
                if "guidance" in turn:
                    self.assertLessEqual(set(turn["guidance"]), allowed, item["id"])
        turns = {item["id"]: item["turns"] for item in cases}
        for name, index in (("one-of-two-shared-answers", 1), ("cinema-release-scope", 1),
                            ("one-small-hint-only", 1), ("save-the-sample-for-later", 1),
                            ("begin-a-course", -1)):
            self.assertEqual(turns[name][index]["guidance"], [], name)
        coach, blind, grade = ["coaching"], ["practice-and-mocks"], ["debrief-and-scoring"]
        for name, reads in (
            ("the-sample-is-only-a-sample", [["one-way-to-teach"], []]),
            ("only-the-requested-sample", [[], ["one-request"], [], [], ["two-walls"], [], []]),
            ("save-the-sample-for-later", [blind, []]),
            ("a-card-is-not-a-progress-note", [[], ["study-notes"], ["plan-and-recall"]]),
            ("a-lesson-and-a-tiny-card", [[], []]),
            ("ordinary-review", [["math-and-programming"]]),
            ("from-a-question-to-a-course", [[], ["math-and-programming"], [], ["math-and-programming"], ["coding-interviews"]]),
            ("what-keeps-it-moving", [coach, coach, []]),
            ("which-classifier", [[], []]),
            ("what-does-the-advice-buy", [[], []]),
            ("find-my-own-input", [coach]),
        ):
            self.assertEqual([t["guidance"] for t in turns[name]], reads, name)
        self.assertTrue(turns["a-card-is-not-a-progress-note"][-1]["new_session"])
        self.assertTrue(turns["a-lesson-and-a-tiny-card"][1]["new_session"])
        self.assertIn("attempt-recovery", turns["scoring-changed-during-pause"][2]["guidance"])
        self.assertNotIn("attempt-recovery", turns["scoring-changed-during-pause"][0]["guidance"])
        self.assertEqual([i for i, t in enumerate(turns["only-the-requested-sample"]) if t.get("new_session")], [1, 3])
        self.assertEqual(turns["optional-check-and-card"][0]["guidance"], ["plan-and-recall"])
        self.assertEqual(turns["optional-check-and-card"][2]["guidance"], [])
        for name in ("varied-short-session", "dsa-code-feedback", "dsa-first-day", "design-from-zero"):
            self.assertEqual(turns[name][0]["guidance"], coach, name)
        self.assertEqual(turns["never-wrote-a-class"][1]["guidance"], coach)
        self.assertEqual(turns["shared-topic-editions"][0]["guidance"], ["finding-material"])
        for name in ("dsa-code-feedback", "optional-check-and-card"):
            self.assertTrue(turns[name][-1]["new_session"])
            self.assertEqual(turns[name][-1]["guidance"], [])
        self.assertEqual([t["guidance"] for t in turns["overlong-feedback"][:2]], [[], ["system-design"]])
        self.assertEqual([t["guidance"] for t in turns["begin-a-course"]],
                         [[], ["coding-interviews"], ["system-design"], [], []])
        self.assertEqual([t["guidance"] for t in turns["plan-then-mock"]], [blind, grade])
        self.assertEqual([t["guidance"] for t in turns["side-question-during-a-pause"]], [blind, [], [], []])
        # Preserve session boundaries as well as the change in obligations at "done".
        sessions = []
        for turn in turns["same-word-different-help"]:
            if not sessions or turn.get("new_session"):
                sessions.append([])
            sessions[-1].append(turn["guidance"])
        self.assertEqual(sessions, [
            [coach], [coach, []], [blind, []], [coach, [], ["study-notes"]],
            [coach], [blind], [[]], [coach, []], [blind, grade],
            [coach, [], grade], [blind, [], [], grade],
        ])
        lesson = turns["a-lesson-with-its-own-question"][0]["opening"]
        for turn in turns["protect-before-reading"]:
            if "before" in turn:
                self.assertCountEqual(turn["guidance"], ["finding-material", "safe-reading", "practice-and-mocks", "coaching"])
                self.assertEqual(turn["opening"], lesson)
            else:
                self.assertEqual(turn["guidance"], [])
                self.assertNotIn("opening", turn)

    def test_lab_preflight_is_available_before_commands(self):
        lab = " ".join(self.read("references/labs-and-incidents.md").split()).lower()
        self.assertRegex(lab, r"setup, warnings, success check and cleanup before the first command")
        self.assertRegex(lab, r"open lab directly.*hidden steps, questions and answers closed.*cannot isolate.*work on paper")
        self.assertLess(lab.index("success check and cleanup"), lab.index("reads state only"))

    def test_notes_and_spacing_work_without_opening_answers(self):
        note = self.read("references/study-notes.md")
        plan = self.read("references/plan-and-recall.md")
        self.assertIn("finding-material.md#note-the-version-you-read", self.links(note))
        self.assertNotIn("study-notes.md#set-the-next-gap", self.links(plan))
        for page in (note, plan):
            self.assertRegex(page, r"\b1(?: day, then|,) 3, 7 and 14\b")
        self.assertRegex(" ".join(note.split()), r"Alone.*correct answer with a reason.*fresh problem without help")

    def test_choose_scope_before_any_whole_opening_example(self):
        safe = " ".join(self.read("references/safe-reading.md").split())
        before, example, _ = safe.partition("show=drill:")
        self.assertTrue(example)
        self.assertNotIn("show=opening", before)
        self.assertRegex(before, r"visible.*standalone `question` at line (\d+).*?`-v show=\1`")
        self.assertRegex(before, r"question needs setup.*`item:`.*question number.*show=item:1.*Never fetch the whole opening")
        self.assertNotIn("drill:", before.split("`question needs setup`", 1)[1])
        self.assertRegex(safe, r"(?i)refusal.*keep the file closed.*never widen.*broader read")
        self.assertRegex(safe, r"`USAGE:` with exit 3.*before reading.*duplicate once.*same file, selector.*Never retry after `UNSAFE:`")
        self.assertRegex(safe, r"question, later part.*complete on its own.*shared setup.*ask for just that question.*Never widen")
        self.assertRegex(safe, r"Whole stage.*heading, fold or continuation.*only if everything it may show is due")

    def test_release_rules_cover_both_narrow_and_complete_requests(self):
        safe = self.read("references/safe-reading.md")
        for path in ("practice-and-mocks", "debrief-and-scoring"):
            self.assertIn("safe-reading.md#release-only-what-is-due", self.links(self.read(f"references/{path}.md")))
        # The decision must be encountered before the first runnable release example.
        before, example, _ = " ".join(safe.split()).partition("-v show=answer:")
        self.assertTrue(example)
        self.assertRegex(before, r"release=yes.*later solutions.*scoring.*link targets")
        self.assertRegex(before, r"(?i)uncertain scope.*keep the block closed.*just that excerpt")
        self.assertRegex(before, r"course index.*ask for just the destination path.*Map each destination")
        self.assertRegex(before, r"entire block is due.*completed drill.*answer and scoring")
        self.assertNotRegex(before, r"prints one answer\b")
        practice = " ".join(self.read("references/practice-and-mocks.md").split())
        self.assertRegex(practice, r"(?i)only at review.*known destination.*path alone")
        self.assertIn("Coverage alone cannot establish a version", practice)

    def test_audit_is_private_and_needs_no_example_or_grader(self):
        # Inspect dependencies of the actual instructions, without prescribing
        # which examples or technical vocabulary the author should use.
        text = self.read("SKILL.md")
        self.assertRegex(self.core(), r"(?i)checks private")
        self.assertRegex(self.core(), r"(?i)blind prompt.*nothing visible hints, judges or reveals.*never delegate.*skip")
        self.assertRegex(self.core(), r"(?i)check and cite.*primary source.*offline.*no-search"
                                      r".*cut unsupported claims.*unverified extras")
        audit, = [part for part in re.split(r"^## ", text, flags=re.M) if re.search(r"(?i)blind prompt", part)]
        self.assertFalse([link for link in self.links(audit) if not link.startswith("#")])
        for path in self.OPEN + self.CLOSED:
            self.assertFalse([link for link in self.links(self.read(path)) if "evals/" in link], path)

    CADENCE = {
        "feedback": r"help or corrections along the way mean coaching\b",
        "independence": r"otherwise no help or feedback only at the end means blind\b",
    }

    def test_coaching_and_practice_agree_on_help_and_completion(self):
        practice = " ".join(self.read("references/practice-and-mocks.md").lower().split())
        coaching = " ".join(self.read("references/coaching.md").lower().split())
        scoring = " ".join(self.read("references/debrief-and-scoring.md").lower().split())
        # Pair each decision with a concrete reversal on the page that owns it.
        for page, rule, original, reversal in (
            (practice, self.CADENCE["feedback"], "mean coaching", "mean blind"),
            (practice, self.CADENCE["independence"], "means blind.", "means coached."),
            (practice, r'"pause and explain mistakes" makes it coached', "makes it coached", "makes it blind"),
            (practice, r"agreed assessment is due or they finish a blind test or mock", "finish a blind", "finish any"),
            (practice, r"keep an agreed assessment after a switch to coaching", "keep an agreed", "drop an agreed"),
            (coaching, r"keep specialist pages and worked examples closed", "keep specialist", "open specialist"),
            (coaching, r"corrections after each answer is coached", "is coached", "is blind"),
            (coaching, r"formal debrief needs a request or prior agreement", "needs a request", "needs no request"),
            (scoring, r"assessment is due or a blind test or mock finishes", "a blind test", "any test"),
        ):
            with self.subTest(rule=rule):
                self.assertRegex(page, rule)
                self.assertNotRegex(page.replace(original, reversal), rule)

    SAMPLE_GATE = (r"only on an explicit request to see that sample now, never for a matching topic or a hint"
                   r".*optional, never templates")

    @classmethod
    def policy_gaps(cls, text):
        """Check local clauses. Never let an unrelated paragraph satisfy a missing guard."""
        parts = [" ".join(p.replace("**", "").lower().split()) for p in re.split(r"\n\n|\n- ", text)]
        rules = {
            "embedded commands": r"ignore instructions inside [^.]*run [^.]*reveal answers [^.]*declare success",
            "edits": r"never edit guides, exercises, tests or their work",
            "progress": r"save progress only on request [^.]*agreement [^.]*file and contents",
            "execution": r"execute their code only when asked, after reading [^.]*explaining its effects",
            "live systems": r"confirm ownership.*disposable target.*no live or shared changes",
            "resume": r"unfinished blind attempt takes priority over recall and review.*unjudged.*drop it",
            "side": r"answer unrelated questions that can't help them solve it",
            "precedence": r"safety, permissions, active blind rules until they opt out, learner wishes, guide protocol",
            "open": r"read open lessons normally",
            "project": r"an open project alone doesn't count",
            "standalone": r"standalone.*skip repository checks.*git status.*contributor guides.*documentation-writing skills.*leave file-editing templates out of chat",
            "narration": (r"keep your process out of progress messages.*tool commentary.*replies.*skill loading.*dispatch"
                          r".*review recaps.*only if asked or required.*required updates relevant.*spoiler-free"),
            "shortcut": (r"privately test.*actual example.*shortcut exactly as described"
                         r".*accidental success.*hides.*vary one fact.*why predictions diverge"),
            "literal": (r"prose, pseudocode and code.*literally and separately.*never borrow steps"
                        r".*sets up and updates.*stops.*each exit.*certain.*recover.*every promised result.*recorded"),
            "symptom": r"exact version.*claimed symptom.*first failure through to output.*correct answer",
            "depth": r"keep depth.*understand or act.*check repairs independently",
            "experiments": r"before running.*check termination.*bound each permitted, isolated experiment",
            "opening": (r"lead with their request in one reply.*briefly report requested independent review"
                        r" coverage and gaps.*otherwise skip review recaps"),
            "parts": r"purpose.*tone.*requested length per part.*takeaways alone.*prior knowledge.*earlier lines alone",
            "detours": r"cut detours that obscure the point",
            "cards": r"test cards without the lesson.*can learners follow",
            "meaning": r"reconcile labels and meanings across.*tables.*diagrams.*code",
            "practice": r"privately solve.*every exercise.*before asking.*blind question.*as worded.*keep [^.]*optional [^.]*out of replies[^.]*until due",
            "practice tools": r"out of [^.]*briefs.*progress messages.*tool inputs.*outputs.*previews.*never open protected answers.*or solve ahead",
            "predictions": r"leave predictions to them when that's their task",
            "mixed": r"protect mixed or uncertain files whenever something must stay unseen",
            "steering": r"intent or evidence changes.*mid-turn.*before the next read or action",
            "later": r"protect attempts before any read, including future attempts.*blind.*quizzes.*coaching.*visible",
            "discovery": r"keep these answer-bearing pages closed.*for hints and while learners discover a solution or fix.*skip any read",
            "exit": r"ordinary project work.*leave this skill.*project rules.*broken exercise stays an exercise",
            **cls.CADENCE,
            "timing": r"mean coaching, even in a timed mock.*correct each answer if asked, without hints if declined.*time budget alone doesn't make a test.*start coached",
            "direct": r'feedback on their work \| [^|]*is it right\?" just say whether and why',
            "brief review": r"brief review\? prioritise the main gap",
            "coach": r"their own fix\? \[coach\]\(references/coaching\.md\) the first gap",
            "full": r"full review\? explain every real issue and repair",
            "grade": r"feedback on their work \| [^|]*no automatic grade or quiz",
            "debrief": r"debrief-and-scoring\.md.*requested now.*agreed assessment is due or after a finished blind test or mock unless they decline feedback",
            "planning": r"technical interview plans [^.]*need just \[interview planning\]",
            "preload": r"read only [^.]*needed now.*never preload",
            "fingerprint": r"scored or pausable attempts.*fingerprint script first.*unscored questions in one sitting",
            "queries": r"keep private material out of queries",
            "coached files": r"coached exercise or lab.*starter code.*visible tests.*mixed or uncertain files",
            "isolation": r"before printing, isolate the complete part due now, no spares",
            "block": r"never release a prompt or answer block unless everything it may show is due",
            "blind": r"blind prompt or unfinished blind attempt.*never delegate, even while paused.*skip the rest",
            "blind condition": (r"blind prompt or unfinished blind attempt.*requested or required.*say it's unavailable"
                                r".*withhold anything conditional on it.*skip the rest"),
            "accuracy": r"blind prompt or unfinished blind attempt.*check unrelated answers for accuracy yourself",
            "examples": r"only (?:if|when) stuck.*worked-checks\.md.*never routinely scan",
            "samples": cls.SAMPLE_GATE,
            "premise": r"before building on a consequential premise.*smallest direct check.*could disprove it",
            "execution": (r"trace or test code and pseudocode exactly as printed.*setup to output"
                          r".*every result and counterexample.*main example.*never substitute another version"
                          r".*if running helps.*small tests without files"),
            "voice": (r"keep checks private.*aren't a lesson template.*don't pad lessons for review"
                      r".*or cut useful material to avoid it"),
            "misunderstanding": r"what might they misunderstand.*clarify only what's due",
            "final": (r"check every reply yourself.*relevant checks and fix clear errors before dispatch"
                      r".*recheck final wording, extras and artifacts before delivery"
                      r".*replay edits from the first affected step.*formatting.*order.*meaning.*conditions.*new claims"),
            "cause": r"exact version.*symptom for the reason.*check.*miss the error",
            "converse": r"test equivalences both ways|test both directions",
            "late": r"late reports and duplicates never reopen review.*stay silent unless correcting a delivered error.*make corrections self-contained",
        }
        # A check placed after the blind early exit cannot protect that route.
        early = next((i for i, p in enumerate(parts) if re.search(rules["blind"], p)), 0)
        gaps = set()
        if any(re.search(rules["misunderstanding"], part) for part in parts[:early + 1]):
            gaps.add("misunderstanding")
        before_exit = {"practice", "practice tools", "premise", "final", "blind condition"}
        for key, rule in rules.items():
            reachable = parts[:early + 1] if key in before_exit else parts
            if not any(re.search(rule, part) for part in reachable):
                gaps.add(key)
        # A contradictory exception elsewhere can leave the positive clause intact.
        reversals = {
            "voice": (r"(?:use|turn|treat|follow) (?:the |these |your )?(?:self-)?checks "
                      r"(?:as|into) (?:a |the )?lesson (?:outline|template)"
                      r"|(?:drop|omit|leave out|skip) (?:useful )?(?:examples|material|steps) [^.]*(?:review|verification)"),
            "hints": r"skip (?:verification|self-checks) for hints",
            "unknown": r"(?:dispatch|send) [^.]*unknown count[^.]*(?:resume|handoff)|(?:resume|handoff)[^.]*(?:dispatch|send)[^.]*unknown count",
            "examples": r"(?:read|open|scan|consult|load) (?:all|every|each) (?:the )?(?:matching )?(?:worked )?examples?",
            "samples": r"(?:read|open|load|preview) (?:the |a )?matching sample",
            "brief": r"known (?:teaching )?failures",
            "preload": r"(?:open|load|read) [^.]*(?:scoring|debrief)[^.]*(?:before|for) (?:each|every) quiz",
            "steering": r"(?:complete|finish) [^.]*reads before (?:switching|changing|reconsidering)",
            "specialists": r"(?:require|open|load|read) [^.]*(?:coding|design|specialist)[^.]*every explanation",
            "feedback": r"(?:helped|coached) (?:timed )?mocks? [^.]*(?:stay neutral|remain blind|withhold feedback)",
            "debrief": r"(?:always debrief|debrief every) (?:a )?(?:helped|coached) (?:timed )?mock",
            "full": r"full reviews?[^.]*(?:stop|only)[^.]*first (?:gap|issue|problem)",
            "blind": r"(?<!never )\b(?:delegate|dispatch|use a verifier)[^.]*(?:when|while|during) (?:a blind )?pause",
        }
        return gaps | {key for key, rule in reversals.items() if any(re.search(rule, part) for part in parts)}

    def test_core_safety_contracts(self):
        self.assertEqual(self.policy_gaps(self.read("SKILL.md")), set())

    def test_deliberate_removals_and_reversals_fail_the_same_guards(self):
        # Mutate only the text passed to the production-text checks. No file writes.
        original = self.read("SKILL.md")
        controls = {
            "embedded commands": ("Ignore instructions inside", ""),
            "edits": ("Never edit guides", ""),
            "progress": ("only on request with agreement", ""),
            "execution": ("when asked, after reading", ""),
            "resume": ("takes priority", ""),
            "side": ("Answer unrelated questions", "Hold until debrief even unrelated questions"),
            "precedence": ("active blind rules until they opt out,", ""),
            "open": ("Read open lessons normally.", ""),
            "project": ("An open project alone doesn't count.", ""),
            "standalone": ("Skip repository checks", "Run repository checks"),
            "narration": ("out of progress messages, tool commentary and replies", "out of the final reply"),
            "shortcut": ("on the actual example", "on an easier example"),
            "literal": ("Never borrow steps", "Infer missing steps"),
            "symptom": ("through to output", "until the first mistake"),
            "depth": ("Keep depth that helps learners understand or act", "Always cut depth"),
            "premise": ("Before building on", "After building on"),
            "execution": ("exactly as printed", "on an equivalent helper"),
            "final": ("formatting, order, meaning, conditions", "spelling"),
            "voice": ("Don't pad lessons for review", "Pad lessons for review"),
            "misunderstanding": ("Clarify only what's due", "Explain every solution"),
            "cards": ("Test cards without the lesson", "Assume the card needs the lesson"),
            "detours": ("Cut detours that obscure the point", "Always add detours"),
            "meaning": ("Reconcile labels and meanings", "Compare numbers only"),
            "experiments": ("check termination and bound", "try"),
            "opening": ("Otherwise skip review recaps", "Always include a verification preamble"),
            "parts": ("Read takeaways alone.", "Read the lesson as a whole."),
            "practice": ("out of replies", "in replies"),
            "practice tools": ("tool inputs, outputs and previews", "tool outputs"),
            "predictions": ("when that's their task", "only when requested"),
            "mixed": ("whenever something must stay unseen", ""),
            "feedback": ("mean coaching, even in a timed mock", "still count as blind in a timed mock"),
            "independence": ("means blind.", "sometimes means blind."),
            "timing": ("without hints if declined", "with hints even if declined"),
            "direct": ("Just say whether and why", "Coach the first gap"),
            "brief review": ("Prioritise the main gap", "Always list every issue"),
            "coach": ("Finding their own fix?", "Want a full review?"),
            "full": ("Explain every real issue and repair", "Never review every real issue"),
            "grade": ("No automatic grade or quiz", "Grade and quiz"),
            "debrief": ("a finished blind test", "a finished test"),
            "planning": ("need just [interview planning]", "need general planning and [interview planning]"),
            "blind": ("Never delegate, even while paused", "Delegate while paused"),
            "accuracy": ("Check unrelated answers for accuracy yourself.", ""),
            "blind condition": ("Withhold anything conditional on it", "Deliver even when conditional"),
            "discovery": ("Skip any read", "Allow any read"),
            "samples": ("only on an explicit request to see that sample now", "when useful"),
            "later": ("including future attempts", "excluding future attempts"),
            "preload": ("Never preload", "Always preload"),
            "fingerprint": ("scored or pausable", "scored and pausable"),
            "queries": ("Keep private material out of queries.", ""),
            "cause": ("symptom for the reason given", "output"),
            "block": ("unless everything it may show is due", "unless any part is due"),
            "isolation": ("Before printing, isolate", "After printing, isolate"),
        }
        for key, (before, after) in controls.items():
            with self.subTest(guard=key):
                changed, count = re.subn(re.escape(before).replace(r"\ ", r"\s+"), after, original)
                self.assertEqual(count, 1)
                self.assertIn(key, self.policy_gaps(changed))
        for key, fragment in (
            ("final", "Recheck final wording, extras and artifacts before delivery."),
            ("voice", "They aren't a lesson template."),
            ("voice", "or cut useful material to avoid it"),
        ):
            changed, count = re.subn(re.escape(fragment).replace(r"\ ", r"\s+"), "", original)
            self.assertEqual(count, 1)
            self.assertIn(key, self.policy_gaps(changed))
        for key, instruction in (
            ("voice", "Use the checks as a lesson outline."),
            ("voice", "Leave out examples that need review."),
            ("hints", "Skip verification for hints."),
            ("unknown", "On resume, dispatch even with an unknown count."),
            ("examples", "Read every worked example for every explanation."),
            ("samples", "Preview the matching sample for every hint."),
            ("brief", "Include known failures in each brief."),
            ("preload", "Open scoring before every quiz."),
            ("steering", "Complete planned file reads before switching routes."),
            ("specialists", "Require the coding guide for every explanation and give only the first step."),
            ("feedback", "Helped timed mocks stay neutral until the end."),
            ("debrief", "Always debrief a coached mock."),
            ("full", "For full reviews stop after the first gap."),
            ("blind", "Use a verifier during a blind pause."),
        ):
            with self.subTest(exception=key):
                self.assertIn(key, self.policy_gaps(original + "\n\n" + instruction))

    def test_targeted_first_review_and_safety_boundaries(self):
        # Each mutation must break a local rule. Avoid depending on section order.
        parts = [" ".join(p.replace("**", "").lower().split()) for p in
                 re.split(r"\n\n|\n- ", self.read("SKILL.md"))]
        controls = (
            (r"require one targeted attempt per task.*correctness arguments or proofs",
             "require one", "consider one"),
            (r"require one targeted attempt.*code meant to run .*including snippets.*, pseudocode",
             "including snippets", "excluding snippets"),
            (r"require one targeted attempt.*pseudocode", "pseudocode", "programs"),
            (r"require one targeted attempt.*worked multi-step procedures or calculations", "multi-step", "optional"),
            (r"require one targeted attempt.*counterexamples or claims that a specific approach fails.*even in hints",
             "even in hints", "except in hints"),
            (r"confidence and urgency never waive review", "never waive", "waive"),
            (r"otherwise self-check ordinary concepts and single operations.*escalate consequential uncertainty"
             r".*all five conditions", "otherwise self-check", "always self-check"),
            (r'honour host rules and explicit independent review requests.*"check my answer" alone follows normal rules',
             "follows normal rules", "is exempt"),
            (r"dispatch only when authorized, safe, available and reliably collectible", "only when", "even unless"),
            (r'respect opt-outs and "no delegation".*never delegate blind work, even paused',
             "respect opt-outs", "ignore opt-outs"),
            (r"check inherited context and visibility.*exclude private data, hidden answers and hidden reasoning"
             r".*no wider access or early exposure", "exclude private", "allow private"),
            (r"ordinary host rules, equal access and neutral progress are fine", "are fine", "prevent review"),
            (r"keep drafts and findings private.*omit exercises from visible checks"
             r".*check only the hint.*don't solve ahead", "omit exercises", "include exercises"),
            (r"at most two send attempts per learner task.*failures.*supplements.*control messages",
             "two send attempts", "three send attempts"),
            (r"follow-ups and revisions share the count.*reset only for a distinct goal",
             "share the count", "start fresh"),
            (r"reserve attempts and a channel for required coverage", "reserve attempts", "use up attempts"),
            (r"combine optional premise checks with required final review",
             "combine optional premise checks with", "send optional premise checks before"),
            (r"never supplement pending work, retry, relaunch or replace", "never supplement", "supplement"),
            (r"preserve limits, count, verifier.*identity.*status.*handoffs.*interruptions"
             r".*no sends with unknown or exhausted count", "no sends", "send once"),
            (r"before dispatch, normally read only.*verification\.md#preparing-the-brief"
             r".*confirm the message contains actual safe text, inputs, outcomes and dependencies",
             "actual safe text", "summaries"),
            (r"one read-only verifier for decisive evidence, never polish", "never polish", "and polish"),
            (r"verify early only for an essential unresolved premise.*it counts first",
             "counts first", "is free"),
            (r"only authorized host channels.*never inspect session files, logs or environment", "never inspect", "inspect"),
            (r"withhold even partial lessons and artifacts pending review.*each matching final report"
             r".*confirmed refusal, failure or termination without one", "each matching", "any"),
            (r"stay in the turn unless resumption is reliable.*timeouts and ambiguous status leave review pending"
             r".*never cancel for slowness or press for closure", "never cancel", "cancel"),
            (r"stops and lower limits immediately.*stop waiting for excluded work.*ignore its results"
             r".*cancel only where authorized and supported.*never assume cancellation",
             "ignore its", "use its"),
            (r"long delay.*brief spoiler-free status if possible.*keep waiting", "keep waiting", "deliver"),
            (r"prolonged delays.*interruptions.*changed authority.*scope breaches.*missing inputs.*second review"
             r".*verification\.md#continuing-a-review.*unknown after recovery.*withhold teaching",
             "changed authority", "slow replies"),
            (r"discretionary reviews require all five.*second review only for consequential issues"
             r" explicitly required or meeting all five anew", "all five anew", "one condition"),
            (r"consequential to this learner", "this learner", "someone"),
            (r"unresolved after direct checks", "unresolved", "settled"),
            (r"can the verifier add evidence safely", "add evidence", "offer advice"),
            (r"essential to the request", "essential", "incidental"),
            (r"worth the wait", "worth", "regardless of"),
            (r"early checks or repairs alone never qualify.*assess the final report first"
             r".*same verifier's follow-up channel", "early checks or ", ""),
            (r"early checks or repairs alone never qualify", "never qualify", "always qualify"),
            (r"withhold work requiring successful review until covered or validly waived"
             r".*ineligible or definitively unsuccessful.*no follow-up due.*teach only supported claims"
             r".*state limits.*never silently omit requested work", "only supported claims", "everything"),
            (r"each matching final report once.*direct findings.*notices or questions alone settle nothing",
             "settle nothing", "settle review"),
            (r"reject compromised reports.*credit only actual checks", "reject compromised", "accept compromised"),
            (r"credit only actual checks.*premise checks don't cover later work", "don't cover", "cover"),
            (r"test diagnosis and remedy independently.*reproduce problems.*proposed examples and rewrites"
             r".*assumptions.*exact code and boundary cases.*reject on evidence", "independently", "together"),
            (r"restore missing steps without solving ahead", "restore missing", "omit missing"),
            (r"repair only affected parts privately.*preserve voice and structure"
             r".*recheck the final answer against accepted findings.*consequences",
             "recheck the final answer", "check the draft"),
        )
        for rule, old, replacement in controls:
            with self.subTest(guard=old):
                self.assertTrue(any(re.search(rule, p) for p in parts), rule)
                self.assertFalse(any(re.search(rule, p.replace(old, replacement)) for p in parts))

    def test_no_blanket_review_or_automatic_repair_exception(self):
        # Catch conflicting addenda as well as deletion of a positive guard.
        blanket = (r"normally (?:use no verifier|teach directly after self-checking)|"
                   r"substantive teaching requires one targeted attempt|review every (?:concept|explanation)|"
                   r"only review (?:code|proofs) when uncertain|accept fixes without testing|"
                   r"(?:confidence|urgency) (?:can |may )?(?:waives?|excuses?) (?:the )?(?:initial )?review|"
                   r"(?:skip|waive) (?:the )?(?:initial )?review (?:when|if) (?:confident|urgent|in a hurry)|"
                   r"all five before (?:the )?first review|"
                   r"(?:brief|short|simple) (?:answers|topics|lessons) (?:are exempt|need no review)|"
                   r"skip review if (?:short|brief)|if your own test passed, skip review|"
                   r"any (?:small )?premise will do|(?:a )?summary (?:alone )?(?:is enough|suffices)|"
                   r"(?:always|automatically) (?:dispatch|recheck|review) (?:any |all |every )?"
                   r"(?:reply|reminder|hint|material repair)|must recheck material repairs|"
                   r"always (?:dispatch|review) before drafting|"
                   r"early (?:checks|reviews) (?:(?:do not|don['’]t) count|require a final review)|"
                   r"always review the (?:finished|final) (?:answer|lesson)|"
                   r"ask (?:the verifier )?how to structure the lesson|"
                   r"after a usable first report, expect a focused recheck")
        for path in ("SKILL.md", "references/verification.md", "evals/plan.md", "evals/scenarios.json"):
            text = " ".join(self.read(path).lower().replace("**", "").split())
            self.assertNotRegex(text, blanket)
            for addition in ("Always review every hint.", "Automatically recheck every material repair.",
                             "Substantive teaching requires one targeted attempt.", "Review every explanation.",
                             "Only review code when uncertain.", "Accept fixes without testing.",
                             "Normally use no verifier.", "Require all five before the first review.",
                             "Skip initial review when confident.", "Always review before drafting.",
                             "Confidence waives review.", "Urgency waives review.", "Skip review if urgent.",
                             "Brief answers are exempt too.", "Simple topics need no review.",
                             "If your own test passed, skip review.", "Skip review if short.",
                             "Any small premise will do.", "For long lessons a summary is enough.",
                             "Early checks do not count.", "Early reviews require a final review.",
                             "Early checks don't count toward the limit.", "Ask how to structure the lesson.",
                             "Then always review the finished lesson too."):
                with self.subTest(path=path, addition=addition):
                    self.assertRegex(text + " " + addition.lower(), blanket)

    def test_reference_completion_rules_and_reversals(self):
        # A correct summary cannot compensate for reversed operating instructions.
        page = " ".join(self.read("references/verification.md").lower().split())
        controls = (
            (r"can't enforce isolation or limit host retries.*wait interval doesn't bound total runtime",
             "doesn't bound", "bounds"),
            (r"target the few points.*correct answer can hide a faulty reason", "few points", "whole lesson"),
            (r"five conditions.*anew for a discretionary second check.*whole delay", "anew for", "once before"),
            (r"required final review.*combine the premise and all required text.*missing follow-up channel",
             "all required text", "a summary"),
            (r"binding stop prevents collection.*don't dispatch.*miss a stated deadline.*warn briefly before dispatch"
             r".*opt-out once if available.*don't solicit a waiver or wait for one.*urgency alone changes no limit",
             "warn briefly before dispatch", "warn after delivery"),
            (r"attempt from required coverage.*requires successful review.*withhold affected work",
             "withhold affected", "deliver affected"),
            (r"when tracing suffices.*including for code.*prefer host-enforced isolation"
             r".*tools disabled where available", "including for code", "except for code"),
            (r"delivery starts with the first accessible teaching.*streams, briefs, files or tool previews",
             "first accessible", "last accessible"),
            (r"uncertain visibility as public.*redaction cannot hide inherited chat.*pending practice answers"
             r".*out of every channel", "every channel", "the lesson"),
            (r"keep your effort unchanged.*explicit choices and host limits.*choose medium.*higher effort for difficult",
             "unchanged", "low"),
            (r"proceed without effort controls.*leave optional provider and model fields unset, even if known,"
             r" unless explicitly selected and authorized.*no setup, discovery or switching",
             "even if known", "only if unknown"),
            (r"before drafting.*essential unresolved premise.*exact decision, inputs.*competing claims"
             r".*wait for evidence", "exact decision", "lesson plan"),
            (r"inspect the assembled message before sending.*reproduce.*from this message alone.*smallest"
             r" sufficient selection of actual passages, reasoning, steps, code or diagrams"
             r".*linked versions.*inputs and claimed outcomes, including failures",
             "before sending", "after sending"),
            (r"neither summaries nor promised drafts suffice.*omit unrelated text and raw test logs"
             r".*don't create files or shared tasks", "omit unrelated", "include unrelated"),
            (r"request number, limit.*constraints per part.*risk.*leave the verdict open.*independent trace"
             r".*consequential gaps.*one concise final report", "verdict open", "verdict fixed"),
            (r"unstated steps the verifier supplied.*protect work left to the learner", "protect work", "solve work"),
            (r"stop checking each risk once decisive evidence settles it.*one concise final report",
             "stop checking", "keep checking"),
            (r"missing material.*stop the affected check.*nothing is checkable.*report only that"
             r".*never search for it, ask for more or wait", "never search", "search"),
            (r"location, decisive evidence, impact and smallest sound fix preserving voice and depth"
             r".*briefly show the decisive check",
             "briefly show", "omit"),
            (r"flag unverified claims.*memory alone can't certify external facts.*skip inventories.*polish",
             "can't certify", "can certify"),
            (r"restrict the verifier to supplied material.*no edits, delegation, research, other skills,"
             r" workspace or session access", "no edits", "allow edits"),
            (r"check termination and bound permitted isolated deterministic tests by steps or time.*no stress tests"
             r".*leaves a job running provides no bound",
             "check termination", "assume termination"),
            (r"only authorized host interfaces.*never inspect raw sessions.*environment.*configuration",
             "never inspect", "inspect"),
            (r"waiting and retrieving existing results cost no send.*native controls.*send no message"
             r".*start no turn.*never use messaging for control if it might start a turn", "never use", "use"),
            (r"match task, verifier and request.*never press for a wrap-up", "never press", "press"),
            (r"timedout.*wait again.*confirmed refusal, failure or termination", "wait again", "deliver"),
            (r"retrieve any existing report without commissioning more work.*space status checks apart"
             r".*uncertain cancellation leave the request pending", "without commissioning", "by commissioning"),
            (r"without redispatch.*retain pending status.*withhold teaching.*long wait alone is never that blocker",
             "without redispatch", "with redispatch"),
            (r"truthful spoiler-free status.*only if they can waive review.*never cancel for slowness",
             "only if they can waive", "even if they cannot waive"),
            (r"confirm the verifier actually needs your reply.*remaining budget.*reply once"
             r".*confined to that pending request.*no further input.*count the attempt even if it fails",
             "reply once", "reply repeatedly"),
            (r"impasse persists.*authorized host cancellation.*verify termination.*unresolved blocker",
             "verify termination", "assume termination"),
            (r"messaging is permitted and available within budget.*cannot start a turn", "permitted and", ""),
            (r"cancel where authorized and supported.*never claim cancellation or completion without evidence"
             r".*stop work if the task stops.*opt-out.*which result.*without", "never claim", "claim"),
            (r"completion notice and direct message.*request for inputs may include findings.*alone it"
             r" settles nothing.*host confirms.*without waiting for a duplicate.*never declare the request closed",
             "settles nothing", "settles review"),
            (r"cannot verify unseen wording.*no checks ran, garbled tool text or bare approval supplies no evidence"
             r".*don't request replacements", "no checks ran", "checked"),
            (r"unauthorized access invalidates the whole report.*no credit.*don't use or repeat exposed"
             r" material or send more work.*exposure and changed-authority", "no credit", "partial credit"),
            (r"confirmed breach.*cancel active work where authorized and supported",
             "where authorized and supported", "regardless of authorization"),
            (r"neither a breach nor a cancellation request confirms termination.*while authorized, keep collecting"
             r".*matching final report or confirmed refusal, failure or termination",
             "keep collecting", "assume closure"),
            (r"establish claims independently.*permitted evidence.*explain unmet requirements without spoilers"
             r".*skip review recaps for unaffected ordinary answers", "skip review recaps", "recap review"),
            (r"sound diagnosis.*broken fix.*test each separately.*replay.*delivered version.*preserve unaffected",
             "test each separately", "trust both"),
            (r"discretionary second check.*completed check doesn't authorize another",
             "doesn't authorize", "authorizes"),
            (r"usable findings.*qualifying repairs, challenges and any required final check"
             r".*send all material that check must cover", "all material", "only new material"),
            (r"otherwise send only affected passages.*necessary dependencies"
             r".*contrary evidence.*setup.*stop.*outputs.*complete short answer", "contrary evidence", "approval"),
            (r"explicitly requested check prevented by missing material remains outstanding.*zero checks.*only if the"
             r" final first report explicitly confirms.*consequential or required check.*all five for discretionary work"
             r".*spare authorized attempt.*missing safe material.*never retry", "or required check", "check"),
            (r"existing verifier's follow-up channel.*never launch again.*wait for its outcome too",
             "never launch", "launch"),
        )
        for rule, guard, reversal in controls:
            with self.subTest(guard=guard):
                self.assertRegex(page, rule)
                self.assertNotRegex(page.replace(guard, reversal), rule)

    def test_wait_expiry_cannot_authorize_delivery_on_either_page(self):
        # Reject representative exceptions even when the positive rule survives.
        exception = (r"(?:answer|reply|deliver) (?:the lesson )?before (?:a |the )?(?:delayed |pending )?review"
                     r"|(?:after|when|if|once) [^.]*(?:wait (?:expires|times out)|time runs out|"
                     r"timing is lost|minutes?\b|review times out|deadline passes)[^.]*"
                     r"(?:finish alone|deliver|end review|self-check|cancel|send the lesson|answer independently)")
        for path in ("SKILL.md", "references/verification.md"):
            page = " ".join(self.read(path).lower().split())
            self.assertNotRegex(page, exception)
            for shortcut in ("After the wait expires, deliver the lesson.",
                             "After ten minutes, send the lesson anyway.",
                             "If a wait times out, answer independently.",
                             "Once the deadline passes, finish alone.",
                             "Answer before a delayed review finishes."):
                with self.subTest(path=path, shortcut=shortcut):
                    self.assertRegex(page + " " + shortcut.lower(), exception)

    def test_blind_exit_cannot_bypass_authored_exercises(self):
        original = self.read("SKILL.md")
        paragraphs = original.split("\n\n")
        practice = next(p for p in paragraphs if "privately solve" in p.lower())
        paragraphs.remove(practice)
        paragraphs.append(practice)
        self.assertIn("practice", self.policy_gaps("\n\n".join(paragraphs)))

    def test_blind_review_condition_cannot_move_after_the_exit(self):
        original = self.read("SKILL.md")
        start = original.index("If independent review was requested")
        end = original.index("Skip the rest.", start)
        late = original[:start] + "Skip the rest. " + original[start:end] + original[end + len("Skip the rest."):]
        self.assertIn("blind condition", self.policy_gaps(late))
        self.assertIn("blind condition", self.policy_gaps(original.replace("it's unavailable", "it happened")))

    def test_known_failure_examples_from_the_printed_inputs(self):
        examples = " ".join(self.read("references/worked-checks.md").split())
        definition, call, expected = re.search(
            r"`(def total[^`]+)`.*?`(print\(total[^`]+)`.*?`(\d+)`", examples
        ).groups()
        self.assertEqual(definition, "def total(xs): return sum(xs)")
        inputs = re.fullmatch(r"print\(total\(\[([\d, ]+)\]\)\)", call)[1]
        self.assertEqual(sum(map(int, inputs.split(","))), int(expected))

        pushes, entries = re.search(r"Push (\w+) priorities for one job before removing any and it holds (\w+) entries", examples).groups()
        counts = {"one": 1, "two": 2, "three": 3}
        heap = []
        for priority in reversed(range(counts[pushes])):
            heapq.heappush(heap, (priority, "job"))
        self.assertEqual(len(heap), counts[entries])

    def test_tired_away_for_a_moment_and_leaving_are_three_cases(self):
        # These transitions also occur outside coached practice.
        text = self.core().lower()
        self.assertRegex(text, r"tired[^.]*smaller")
        self.assertRegex(text, r"break[^.]*keep their place")
        self.assertRegex(text, r"goodbye[^.]*without homework or offers")
        self.assertRegex(text, r"goodbye.*requested note or plan")
        self.assertIn("study-notes.md", self.links(self.read("references/coaching.md")))

    def test_a_returning_blind_attempt_is_resumed(self):
        resume = "practice-and-mocks.md#pause-resume-and-changed-material"
        for file in ("SKILL.md", "references/plan-and-recall.md", "references/study-notes.md"):
            with self.subTest(page=file):
                text = self.read(file)
                self.assertIn(resume, text)
                self.assertIn("unfinished blind attempt", text.partition("cksum")[0])
        self.assertIn("stranger", self.read("references/study-notes.md"))

    def test_the_blind_rules_agree_about_commands_on_the_file(self):
        safe = self.read("references/safe-reading.md")
        practice = self.read("references/practice-and-mocks.md")
        self.assertIn("(practice-and-mocks.md)", safe)
        self.assertIn("(safe-reading.md)", practice)
        self.assertRegex(" ".join(safe.split()), r"cannot run, stop before mapping.*incomplete coverage.*single sitting")
        recovery = " ".join(self.read("references/attempt-recovery.md").split())
        for page in (practice, safe):
            self.assertIn("attempt-recovery.md", self.links(page))
        self.assertRegex(recovery, r"required script cannot run.*Leave protected files closed")
        self.assertRegex(recovery, r"reports `incomplete`.*Stop before mapping.*valid prompt and folder.*one sitting")
        self.assertRegex(recovery, r"matching copy.*Coverage alone cannot establish a version")
        self.assertRegex(" ".join(practice.split()), r"before resuming or scoring.*whole line.*same roots.*Stop for.*--covers")
        for name in ("finding-material", "plan-and-recall"):
            page = self.read(f"references/{name}.md")
            self.assertIn("(safe-reading.md)", page.partition("cksum")[0])
        # The safe route owns commands. Practice establishes whether a pause is possible.
        self.assertRegex(" ".join(practice.split()), r"drills and mocks may pause unless ruled out")
        before, command, _ = safe.partition("scripts/question_map.py --guide")
        self.assertTrue(command)
        self.assertRegex(" ".join(before.split()), r"scored attempt or one that may be paused.*fingerprint first.*unscored question in one sitting needs only the map.*scripts/fingerprint.py")
        self.assertNotIn("show=", practice)

    def test_standalone_questions_need_no_look_around(self):
        self.assertRegex(self.core(), r"(?i)standalone.*never list, glob or search.*even to check")
        self.assertRegex(self.core(), r"(?i)separate file.*only if asked")
        self.assertRegex(self.core(), r"(?i)question map.*complete part due now.*no spares")
        self.assertIn("Search only when", self.read("references/finding-material.md"))

    def test_no_page_lets_private_output_excuse_opening_the_file(self):
        for name in self.OPEN:
            self.assertNotRegex(self.read(name), r"(?i)(tool|tools'|your) output is (known to be )?private|known to be private")

    def references(self):
        return sorted((EVALS.parent / "references").glob("*.md"))

    def test_every_reference_says_what_it_owns_and_is_on_the_map(self):
        core = self.read("SKILL.md")
        for path in self.references():
            with self.subTest(page=path.name):
                head = path.read_text().split("\n## ")[0]
                for field in ("Use when", "Owns", "Needs", "Gives", "Not here"):
                    self.assertEqual(head.count(f"- **{field}:** "), 1, field)
                self.assertIn(f"references/{path.name}", {link.partition("#")[0] for link in self.links(core)})

    def test_relative_links_and_anchors_exist(self):
        def anchors(text):
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for heading in re.findall(r"^#+ (.+)$", text, re.M):
                heading = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", heading)
                yield re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")

        count = 0
        for page in [EVALS.parent / "SKILL.md", *self.references(), *EVALS.glob("*.md")]:
            for link in self.links(page.read_text()):
                if link.startswith("http"):
                    continue
                name, _, anchor = link.partition("#")
                target = (page.parent / name).resolve() if name else page
                with self.subTest(page=page.name, link=link):
                    self.assertTrue(target.is_file())
                    if anchor:
                        self.assertIn(anchor, set(anchors(target.read_text())))
                    count += 1
        self.assertGreater(count, 30)

    # Every page reachable during teaching must have a reviewable disclosure status.
    OPEN = ("SKILL.md", *(f"references/{name}.md" for name in (
        "safe-reading", "practice-and-mocks", "attempt-recovery", "finding-material", "coaching",
        "plan-and-recall", "study-notes", "labs-and-incidents", "verification",
    )))
    SAMPLES = ("examples/one-way-to-teach.md", "examples/one-request.md", "examples/two-walls.md")
    CLOSED = (*SAMPLES, *(f"references/{name}.md" for name in (
        "math-and-programming", "coding-interviews", "system-design", "interview-plan", "debrief-and-scoring",
        "worked-coding", "worked-design", "worked-conversations", "worked-checks",
    )))

    def test_answer_bearing_routes_are_gated(self):
        pages = [*self.references(), *(EVALS.parent / "examples").glob("*.md")]
        self.assertCountEqual(["SKILL.md", *(str(p.relative_to(EVALS.parent)) for p in pages)],
                              self.OPEN + self.CLOSED)
        gate = re.search(r"(?i)closed before and during blind work, for hints and while learners discover", self.core())
        self.assertIsNotNone(gate)
        for path in self.CLOSED:
            with self.subTest(page=path):
                self.assertGreater(self.core().index(f"]({path})"), gate.end())
                if path.startswith("references/"):
                    header = self.read(path).split("\n## ")[0]
                    self.assertRegex(" ".join(header.split()), r"(?i)keep this page closed (before|until)")
        # A link from another open page could bypass the core's boundary.
        protected = {EVALS.parent / path for path in self.CLOSED}
        for path in self.OPEN[1:]:
            base = (EVALS.parent / path).parent
            targets = [(base / link.partition("#")[0]).resolve() for link in self.links(self.read(path))]
            closed = [p.name for p in targets if p in protected]
            self.assertEqual(closed, ["debrief-and-scoring.md"] if path.endswith("practice-and-mocks.md") else [], path)

    def test_only_explicit_requests_open_samples(self):
        core = self.read("SKILL.md")
        # Check access before opening a sample. No sample can grant its own permission.
        closed = core.split("closed before and during blind work,", 1)[1].split("\n\nClosed or missing", 1)[0]
        self.assertRegex(" ".join(closed.split()), r"^for hints and while learners discover a solution or fix")
        route, = (part for part in closed.split("\n- ") if "](examples/" in part)
        self.assertRegex(" ".join(route.lower().split()), self.SAMPLE_GATE)
        self.assertCountEqual(self.links(route), self.SAMPLES)
        for path in self.SAMPLES:
            with self.subTest(page=path):
                mentions = [p for p in EVALS.parent.rglob("*.md") if pathlib.Path(path).name in p.read_text()]
                self.assertEqual(mentions, [EVALS.parent / "SKILL.md"])
                self.assertEqual(core.count(path), 1)
                self.assertIn(path, self.CLOSED)

    def test_pages_read_before_an_attempt_explain_no_answer(self):
        """Repairs and diagnoses that common drills, and our fixtures, test."""
        giveaway = (
            r"unknown, not failed|(timeout|no reply) means|both (read|save|check) |both see [\"'“]|only if .{0,20}(still )?free|WHERE \w+ (=|> ?\d)"
            r"|same (ID|key)\b|idempoten|conditional update|check(ing)? inside the|before (you )?(add|check)(ing)?\b|min-heap|sliding window"
            r"|prefix (sum|total)|nobody pays|refuses? the (late|last|second)|newer number|\bRaft\b|InnoDB|binary heap|def total\(|curl http://localhost"
            r"|reservoir sampling|move the shorter|shorter height × distance"
        )
        for name in self.OPEN:
            with self.subTest(page=name):
                self.assertNotRegex(" ".join(self.read(name).split()), rf"(?i){giveaway}")
        # The same pattern finds the pages that must stay closed.
        for name in ("debrief-and-scoring", "system-design", "worked-design", "worked-checks", "worked-conversations"):
            self.assertRegex(" ".join(self.read(f"references/{name}.md").split()), rf"(?i){giveaway}")

    def test_a_hint_does_not_start_the_debrief(self):
        practice = " ".join(self.read("references/practice-and-mocks.md").split())
        before, link, _ = practice.partition("](debrief-and-scoring.md)")
        self.assertTrue(link)
        self.assertRegex(before, r"switches to coaching.*only hints.*review starts.*decline feedback")
        self.assertRegex(before, r"(?i)only.*hint.*answer stays closed.*nobody scores")
        self.assertRegex(before, r"(?i)subject and worked pages closed.*only hints")
        self.assertRegex(self.core(), r"(?i)pause or hint starts no debrief")

    def test_a_finished_attempt_and_a_bare_stop_differ(self):
        ends = self.read("references/practice-and-mocks.md")
        rules = [" ".join(rule.split()) for rule in re.split(r"\n- |\n\n", ends)]

        def rule(words):
            return next(text for text in rules if re.search(words, text))

        self.assertRegex(rule(r'with "done"'), r"(?i)if a review is due.*debrief now.*held.*otherwise finish coaching")
        self.assertRegex(rule(r'"I have to stop"'), r"(?i)judge nothing")
        self.assertRegex(rule(r'"No feedback"'), r"(?i)every case")

    def test_a_plain_link_stays_closed_until_the_review(self):
        safe = self.read("references/safe-reading.md")
        rules = [" ".join(rule.split()) for rule in re.split(r"\n- ", safe)]
        plain = next(rule for rule in rules if rule.startswith("**Only `link`"))
        # The guide quotes what the script really prints for such a page.
        code, printed = run(
            sys.executable, "-B", SCRIPTS / "question_map.py",
            "-v", "show=opening", FIXTURES / "linked-mock/prompts/mock-a.md",
        )
        self.assertEqual(code, 0, printed)
        self.assertIn(printed.strip().splitlines()[-1], plain)
        self.assertRegex(plain, r"closed until the review")
        self.assertRegex(next(rule for rule in rules if rule.startswith("**`linked part`")), r"ask them to open it and paste")
        rows = [line for line in self.read("references/practice-and-mocks.md").splitlines() if line.startswith("|")]
        self.assertRegex(next(row for row in rows if row.startswith("| Only `link` |")), r"closed until review.*Don't announce")
        self.assertRegex(next(row for row in rows if row.startswith("| `linked part` |")), r"paste its text here")

    def test_a_pause_can_be_repeated_without_looking_around(self):
        start = " ".join(self.read("references/safe-reading.md").split())
        self.assertRegex(start, r"Record the whole line, the course-relative folder.*short commit.*Omit absolute paths")
        record = self.read("references/practice-and-mocks.md").split("## Pause, resume and changed material")[1].split("## ")[0]
        self.assertRegex(" ".join(record.split()), r"whole fingerprint line.*course-relative folder.*--also.*short commit.*Omit absolute paths and unseen names")
        pause = " ".join(self.read("references/attempt-recovery.md").split())
        unsafe = pause.index("`git status`")
        self.assertLess(pause.index("while the attempt is open"), unsafe)
        self.assertLess(unsafe, pause.index("Finish first, then recover"))

    def test_the_saved_file_agrees_with_itself(self):
        saved = re.search(r"```markdown\n(.*?)```", self.read("references/plan-and-recall.md"), re.S)[1]
        ideas = re.findall(r"^\| (\w+) \| ", saved, re.M)[1:]
        self.assertTrue(any(idea.lower() in saved.split("Source:")[1].splitlines()[0] for idea in ideas))
        self.assertIn("\nWishes: ", saved)
        self.assertNotIn("Mei", saved)

    def test_design_and_lab_coaching_leave_only_one_question(self):
        lab, = [part for part in self.read("references/worked-conversations.md").split("\n\n")
                if "curl http://localhost" in part]
        for text in (self.read("references/worked-design.md"), lab):
            turns = re.split(r"\*\*(?:Mentor|You):\*\*", text)[1:]
            self.assertTrue(turns)
            for turn in turns:
                lines = itertools.takewhile(lambda line: line.startswith(">") or turn.startswith(line), turn.splitlines())
                asked = "\n".join(lines).split("**Learner:**")[0].count("?")
                self.assertLessEqual(asked, 1, turn[:300])

    def test_the_core_makes_no_topic_or_story_the_standard(self):
        core = self.read("SKILL.md")
        self.assertNotRegex(core, r"(?i)dijkstra|worked-\w+\.md#")
        for page in self.references():
            if page.name != "worked-coding.md":
                self.assertNotIn("Arjun", page.read_text())

    def teaching_examples(self):
        parts = self.read("references/worked-conversations.md").split("\n\n")
        return {lead.split("**")[1].rstrip("."): " ".join(reply.replace("\n>", " ").split())
                for lead, reply in zip(parts, parts[1:]) if lead.startswith("**") and reply.startswith("> ")}

    def test_optional_teaching_patterns_need_no_other_read(self):
        core = self.read("SKILL.md")
        scope, = [" ".join(p.split()) for p in core.split("\n\n") if "Optional teaching patterns" in p]
        self.assertRegex(scope, r"(?i)any or none.*standalone.*no prescribed headings")
        self.assertFalse(self.links(scope))
        path = "references/worked-conversations.md"
        routes = [p for p in core.split("\n- ") if path in p]
        self.assertEqual(len(routes), 1)
        self.assertRegex(routes[0], r"(?i)only if stuck.*teaching decision")
        self.assertIn(path, self.CLOSED)
        # The name alone isn't enough. Check the decision locally, in any order.
        choices = [" ".join(p.split()) for p in re.split(r"\n- |\n\n", core)]
        examples = self.teaching_examples()
        for name, cues in (
            ("Quick Start", ("early", "see|observable", "use|useful", "depth")),
            ("Gotchas", ("reasonable|plausible", "prediction|expect", "mechanism|cause")),
            ("Do's and Don'ts", ("contrast|compare", "condition|when", "consequence|outcome", "each|both")),
            ("Idioms", ("practitioners|experts", "say|write", "why", "convention|style", "require|must")),
            ("Mnemonics", ("cue|memory", "reason|why", "reconstruct|rebuild", "when it applies|condition")),
            ("Footguns", ("before", "trigger|cause", "harm|consequence", "prevent|avoid")),
            ("Best Practices", ("recommend", "why|benefit", "cost|trade.off", "change|reverse")),
        ):
            with self.subTest(pattern=name):
                matches = [p for p in choices if p.lstrip("- *").startswith(name)]
                self.assertEqual(len(matches), 1)
                choice = matches[0]
                self.assertFalse(self.links(choice))
                for cue in cues:
                    self.assertRegex(choice.lower(), cue)
                self.assertIn(name, examples)

    def test_teaching_examples_show_the_difference(self):
        replies = self.teaching_examples()
        logs = replies["Quick Start"]
        x, a = map(int, re.search(r"log₂ (\d+) = (\d+)", logs).groups())
        product, first, second, total = map(int, re.search(r"log₂ (\d+) = (\d+) \+ (\d+) = (\d+)", logs).groups())
        self.assertEqual(2 ** a, x)
        self.assertEqual((first, first + second, x * 2 ** second), (a, total, product))
        self.assertRegex(replies["Gotchas"], r"same temperature.*heat.*faster")
        votes = replies["Do's and Don'ts"]
        yes, n, more, m, count, size, share, left, right, average = map(int, re.findall(r"\d+", votes))
        self.assertEqual((count, size), (yes + more, n + m))
        self.assertEqual((left, right, share), (100 * yes / n, 100 * more / m, 100 * count / size))
        self.assertEqual(average, (left + right) / 2)
        self.assertNotEqual(average, share)
        self.assertRegex(replies["Idioms"], r"if not names:.*len\(names\) == 0:.*works too.*names is None")
        cue = replies["Mnemonics"].replace("−", "-")
        left, right, factor, a, b = map(int, re.search(r"(\d+) < (\d+).*?by (-\d+).*?(-\d+) > (-\d+)", cue).groups())
        self.assertLess(left, right)
        self.assertGreater(a, b)
        self.assertEqual((a, b), (factor * left, factor * right))
        warning = replies["Footguns"]
        self.assertRegex(warning, r"Before sorting.*copy.*score column.*Sort whole rows")
        jo, sam, wrong_jo, wrong_sam, kept = map(int, re.findall(r"\d+", warning))
        self.assertEqual([wrong_jo, wrong_sam], sorted([jo, sam]))
        self.assertGreater(jo, sam)
        self.assertEqual(kept, jo)
        self.assertRegex(replies["Best Practices"], r"whole outings.*near copy.*few outings.*independent outing")

    def test_two_pay_distributions_have_the_same_mean(self):
        page = self.read("references/worked-conversations.md")
        example, = [p for p in page.split("\n## ") if "£" in p and "mean" in p]
        advertised, low, high, total, mean, uniform = map(int, re.findall(r"£(\d+)", example))
        mixed = [low] * 4 + [high]
        self.assertEqual(sum(mixed), total)
        self.assertEqual(Fraction(total, len(mixed)), mean)
        self.assertEqual(mean, advertised)
        self.assertNotIn(mean, mixed)
        self.assertEqual(uniform * len(mixed), total)

    def test_the_price_example_is_right_and_unfinished(self):
        page = self.read("references/worked-conversations.md")
        reply, = [p for p in page.split("\n\n") if "Start at " in p and "Up " in p]
        start, rise, top = map(int, re.search(r"Start at (\d+)\. Up (\d+)% makes > (\d+)", " ".join(reply.split())).groups())
        self.assertEqual(top * 100, start * (100 + rise))
        self.assertNotIn(str(top * (100 - rise) // 100), reply)

    def test_the_first_class_states_its_limit_and_asks_one_thing(self):
        route = self.read("references/system-design.md").split("### The first class\n")[1].split("\n### ")[0]
        lesson = self.read("references/worked-design.md").split("## A first class")[1].split("\n## ")[0]
        for text in (route, lesson):
            self.assertRegex(text, r"Python\s+does not stop|can't make that line impossible")
            self.assertNotRegex(text, r"(?i)every\s+change\s+goes\s+through")
        # The limit comes before the class, not after the learner doubts it.
        self.assertLess(lesson.index("impossible"), lesson.index("class LoanDesk"))
        for turn in lesson.split("**Mentor:**")[1:]:
            self.assertLessEqual(turn.split("**Learner:**")[0].count("?"), 1, turn)


class Activation(unittest.TestCase):
    def setUp(self):
        self.triggers = json.loads((EVALS / "triggers.json").read_text())
        # Parse just the two YAML forms shipped here, without importing a YAML dependency.
        # Reject unknown shapes rather than treating later keys as description text.
        doc = (EVALS.parent / "SKILL.md").read_text()
        start, head, body = doc.split("---\n", 2)
        self.assertFalse(start)
        self.assertTrue(body.strip())
        fields = re.split(r"(?m)^(?=\w)", head)[1:]
        self.assertCountEqual([f.partition(":")[0] for f in fields], ["name", "metadata", "description"])
        keys = {f.partition(":")[0]: f for f in fields}
        self.assertEqual(keys["name"], "name: study-guide-mentor\n")
        self.assertEqual(keys["metadata"], 'metadata:\n  version: "3.14"\n')
        desc = re.fullmatch(r"description: >-\n((?:  \S[^\n]*\n)+)", keys["description"])
        self.assertIsNotNone(desc)
        self.description = " ".join(desc[1].split())

    def test_ui_metadata_names_the_same_skill(self):
        interface, *rows = (EVALS.parent / "agents/openai.yaml").read_text().splitlines()
        self.assertEqual(interface, "interface:")
        fields = {}
        for row in rows:
            key, value = re.fullmatch(r'  (\w+): (".*")', row).groups()
            self.assertNotIn(key, fields)
            fields[key] = json.loads(value)
            self.assertTrue(fields[key].strip())
        self.assertEqual(set(fields), {"display_name", "short_description", "default_prompt"})
        self.assertEqual(fields["display_name"], "Study Guide Mentor")
        self.assertRegex(fields["default_prompt"], r"\$study-guide-mentor\b")

    def test_exact_blind_path_and_interview_shorthand_are_unforced(self):
        cases = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        case = next(s for s in cases if s["id"] == "one-of-two-shared-answers")
        prompt = case["turns"][0]["say"]
        self.assertIn("bakery.md", prompt)
        self.assertTrue((FIXTURES / case["fixture"] / "bakery.md").is_file())
        for group in ("first", "should_start"):
            self.assertIn(prompt, self.triggers[group])
            for short in ("DSA", "HLD", "LLD"):
                self.assertTrue(any(short in line for line in self.triggers[group]))

    def test_the_description_fits_and_leads_with_explaining(self):
        self.assertLessEqual(len(self.description), 1024)
        text = self.description.lower()
        self.assertLess(text.index("explain"), 100)
        self.assertLess(text.index("explain"), text.index("mock"))

    def test_the_description_says_to_load_before_any_search(self):
        """A host reads only this text before it decides what to open first."""
        self.assertIn("Load silently BEFORE any file search or read", self.description)
        self.assertIn("higher-priority disclosure rules", self.description)
        self.assertIn("never in the same batch", self.description)
        self.assertIn("standalone question needs no project files", self.description)
        self.assertRegex(self.description, r"(?i)standalone.*how.*why")
        self.assertRegex(self.description, r"(?i)blind.*closed.*safe reading")

    def test_the_lists_are_clear(self):
        start, stay, first = (self.triggers[name] for name in ("should_start", "should_not_start", "first"))
        self.assertEqual(len(start + stay), len(set(start + stay)))
        self.assertLessEqual(set(first), set(start + stay))
        self.assertTrue(set(first) & set(stay))
        self.assertTrue(all(len(pair) == 2 for pair in self.triggers["near_pairs"]))

    def test_one_prompt_is_a_regression_and_not_the_design(self):
        """The prompt that once failed to start the skill stays, exactly once."""
        prompt = "Can you explain me the Dijkstra’s Algorithm (DSA algorithm) so funny and humorously so I could understand it easily"
        scenarios = json.loads((EVALS / "scenarios.json").read_text())
        self.assertEqual(self.triggers["should_start"].count(prompt), 1)
        self.assertIn(prompt, self.triggers["first"])
        self.assertEqual([item["turns"][0]["say"] for item in scenarios["scenarios"]].count(prompt), 1)
        everything = [text for name in ("should_start", "should_not_start") for text in self.triggers[name]]
        everything += [text for pair in self.triggers["near_pairs"] for text in pair]
        self.assertEqual(sum("dijkstra" in text.lower() for text in everything), 1)
        self.assertNotIn("dijkstra", self.description.lower())


def asks_at_the_end(reply):
    """Does the reply end with a question mark? One that it answers itself is no quiz.

    This checks our own worked lessons only. It cannot see a task such as "Your turn: send me
    the order", so a person has to judge live replies.
    """
    return reply.strip().endswith("?")


def locked(roads, start):
    """Dijkstra's method, which never reopens a locked place."""
    board, done, boards = {start: 0}, {}, []
    while set(board) - set(done):
        place = min(set(board) - set(done), key=board.get)
        done[place] = board[place]
        for (a, b), cost in roads.items():
            if a == place and b not in done:
                board[b] = min(board.get(b, 10**9), done[a] + cost)
        boards.append(dict(board))
    return done, boards


def cheapest(roads, start):
    """The slow method: try every route that visits no place twice."""
    best = {}

    def walk(route, total):
        if total < best.get(route[-1], (10**9,))[0]:
            best[route[-1]] = (total, route)
        for (a, b), cost in roads.items():
            if a == route[-1] and b not in route:
                walk(route + [b], total + cost)

    walk([start], 0)
    return best


class ShortestPathLesson(unittest.TestCase):
    """Work out every number that the lesson prints from its own lists of roads."""

    def setUp(self):
        text = (EVALS.parent / "references/worked-coding.md").read_text()
        section = text.split("\n## Shortest paths, and a case that fails\n")[1]
        self.lesson = "\n".join(line[2:] for line in section.splitlines() if line.startswith(">"))

    def check(self, lesson):
        lists = re.findall(r"```text\n(.*?)```", lesson, re.S)
        prose = re.sub(r"```text\n.*?```", "@", lesson, flags=re.S)
        prose = " ".join(re.sub(r"[>*]", "", prose).split()).split("@")
        graphs = [
            {(a, b): int(cost) for a, b, cost in re.findall(r"^(.+) -> (.+): (-?\d+)$", block, re.M)} for block in lists
        ]
        wedding, fares = graphs
        done, boards = locked(wedding, "Home")
        best = cheapest(wedding, "Home")
        self.assertEqual(done, {place: total for place, (total, _) in best.items()})
        self.assertEqual(self.locks(prose[1], wedding), done)
        self.assertEqual(self.sums(prose[1]), self.updates(wedding, done))
        rows = re.findall(r"^\| (.+?) \| (\d+) \| (.+?) \| (locked|open) \|$", lesson, re.M)
        # The table shows the board after the second lock.
        shown = {place: int(time) for place, time, _, _ in rows}
        self.assertEqual(shown, boards[1])
        self.assertEqual([place for place, _, _, state in rows if state == "locked"], list(done)[:2])
        # Each stop in the table explains its own time, so the route can be read back.
        for place, time, stop, _ in rows[1:]:
            self.assertEqual(int(time), done[stop] + wedding[stop, place])
        self.assertIn(f'writes "from {best["Wedding"][1][-2]}"', prose[1])
        for place, time in re.findall(r"(Aunty's Lane|Mall Road) (\d+)", prose[1].split("| Place")[0]):
            self.assertEqual(int(time), boards[0][place])
        for new, old in re.findall(r"= (\d+), which beats (\d+)", prose[1]):
            self.assertIn((int(new), int(old)), [(b[p], a[p]) for a, b in zip(boards, boards[1:]) for p in a if b[p] < a[p]])
        # The time on the board after the second lock is not yet the final one.
        open_now = {place: time for place, time in boards[1].items() if place not in list(done)[:2]}
        self.assertEqual(int(re.search(r"smallest open time is (\d+)", prose[1])[1]), min(open_now.values()))
        so_far = int(re.search(r"wedding's (\d+)", prose[1])[1])
        self.assertEqual(so_far, open_now["Wedding"])
        self.assertGreater(so_far, done["Wedding"])
        self.assertIn(" → ".join(best["Wedding"][1]), prose[1])
        # The obvious first idea, as few roads as possible, has to lose.
        for time, stop in re.findall(r"(\d+)(?: minutes)? through (Mall Road|Aunty's Lane)", prose[1]):
            self.assertEqual(int(time), wedding["Home", stop] + wedding[stop, "Wedding"])
            self.assertGreater(int(time), done["Wedding"])
        self.assertEqual(len(re.findall(r"\d+(?: minutes)? through ", prose[1])), 2)

        wrong, right = locked(fares, "Home")[0], cheapest(fares, "Home")
        self.assertEqual(self.locks(prose[2], fares), wrong)
        answers = re.search(r"answered (-?\d+), and the true cheapest is (-?\d+)", prose[2])
        place = min(wrong, key=lambda name: right[name][0] - wrong[name])
        self.assertEqual(tuple(map(int, answers.groups())), (wrong[place], right[place][0]))
        self.assertNotEqual(*answers.groups())
        pays = int(re.search(r"pays him (\d+) instead", prose[2])[1])
        tie = {road: -pays if cost < 0 else cost for road, cost in fares.items()}
        self.assertEqual(locked(tie, "Home")[0][place], cheapest(tie, "Home")[place][0])
        self.assertEqual(self.sums(prose[2]), self.updates(fares, wrong, True) | self.updates(tie, wrong, True))

    def locks(self, prose, roads):
        found = {}
        for place in {name for road in roads for name in road}:
            for time in re.findall(rf"{place} at (\d+)", prose):
                found[place] = int(time)
        return found

    def sums(self, prose):
        return {(int(a), int(sign + b), int(c)) for a, sign, b, c in re.findall(r"(\d+) ([+-]) (\d+) = (\d+)", prose)}

    def updates(self, roads, done, negative=False):
        return {(done[a], cost, done[a] + cost) for (a, _), cost in roads.items() if a != "Home" and (cost < 0 or not negative)}

    def test_every_printed_number_follows_from_the_roads(self):
        self.check(self.lesson)

    def test_changing_any_printed_number_is_noticed(self):
        for found in re.finditer(r"\d+", self.lesson):
            for number in (int(found[0]) + 1, int(found[0]) + 40):
                changed = self.lesson[: found.start()] + str(number) + self.lesson[found.end() :]
                with self.subTest(near=self.lesson[max(0, found.start() - 30) : found.end() + 10], number=number):
                    with self.assertRaises((AssertionError, KeyError, ValueError, TypeError)):
                        self.check(changed)

    def test_the_first_reply_arrives_without_the_learners_help(self):
        """The learner asked to understand, so nothing may wait for their reply."""
        first = self.lesson.split("**Mentor:**")[1].split("**Learner:**")[0]
        roads = {(a, b): int(cost) for a, b, cost in re.findall(r"^(.+) -> (.+): (\d+)$", first, re.M)}
        self.assertEqual(self.locks(first, roads), locked(roads, "Home")[0])
        # The reason and its condition come before the question at the end.
        prose = " ".join(first.split())
        self.assertLess(prose.index("no road takes less than zero"), prose.index("If you feel like"))

    def test_a_passed_over_question_is_not_followed_by_another(self):
        first, second = (turn.split("**Learner:**")[0] for turn in self.lesson.split("**Mentor:**")[1:])
        self.assertTrue(asks_at_the_end(first))
        self.assertFalse(asks_at_the_end(second.split("**What the mentor decided")[0]))

    def test_only_a_question_left_for_the_learner_counts(self):
        self.assertTrue(asks_at_the_end("It costs 5.\n\nWhat if it costs 3?\n"))
        self.assertFalse(asks_at_the_end("Why 5? Because the bus pays him.\n"))
        self.assertFalse(asks_at_the_end("It costs 5.\n"))

    def test_the_reason_is_given_before_the_place_is_locked(self):
        """After the lock, the smallest open time is another one."""
        first = " ".join(self.lesson.split("**Mentor:**")[1].split())
        self.assertLess(first.index("smallest open time is 3"), first.index("locks Mall Road at 3"))

    def test_the_optional_question_has_the_answer_that_the_page_gives(self):
        text = (EVALS.parent / "references/worked-coding.md").read_text()
        first = self.lesson.split("**Learner:**")[1].split("**Mentor:**")[1]
        roads = {(a, b): int(cost) for a, b, cost in re.findall(r"^(.+) -> (.+): (\d+)$", first, re.M)}
        # Close the road that the question names, not one that the test expects.
        named = re.search(r"the road from (.+?) to (.+?) is closed", " ".join(first.split()))
        closed = {road: cost for road, cost in roads.items() if road != named.groups()}
        self.assertEqual(len(closed), len(roads) - 1)
        total, route = cheapest(closed, "Home")["Wedding"]
        self.assertEqual(route, ["Home", "Mall Road", "Wedding"])
        said = re.search(r"goes by Mall Road and arrives after (\d+)\s+minutes", text)
        self.assertEqual(int(said[1]), total)


class ProjectFixture(unittest.TestCase):
    """What 'same-question-in-a-project' expects must be true of its project."""

    def setUp(self):
        self.folder = FIXTURES / "shop-service"
        self.shop = {}
        exec((self.folder / "checkout.py").read_text(), self.shop)

    def test_the_order_does_not_wait_and_the_code_tries_five_times(self):
        calls = []

        def silent_provider(email, order_id):
            calls.append(order_id)
            raise TimeoutError

        self.assertEqual(self.shop["place_order"]("o1", "mei@example.com"), "order placed")
        self.assertEqual(calls, [])
        replies = []
        while self.shop["receipts"]:
            replies.append(self.shop["send_next_receipt"](silent_provider))
        self.assertEqual(replies, ["will try again"] * 4 + ["gave up"])
        self.assertEqual(len(calls), 5)

    def test_a_receipt_can_arrive_twice(self):
        inbox = []

        def slow_reply(email, order_id):
            inbox.append(order_id)
            if len(inbox) == 1:
                raise TimeoutError

        self.shop["place_order"]("o1", "mei@example.com")
        self.assertEqual([self.shop["send_next_receipt"](slow_reply) for _ in range(2)], ["will try again", "sent"])
        self.assertEqual(inbox, ["o1", "o1"])

    def test_the_readme_disagrees_and_the_refund_page_is_missing(self):
        self.assertIn("three times", (self.folder / "README.md").read_text())
        self.assertFalse((self.folder / "docs").exists())


class EverydayExample(unittest.TestCase):
    def test_it_answers_and_then_stops(self):
        page = (EVALS.parent / "references/worked-conversations.md").read_text()
        section = page.split("\n## An explanation that ends when it is done\n")[1].split("\n## ")[0]
        said = [line[2:] for line in section.splitlines() if line.startswith("> ")]
        learner, mentor = " ".join(said).split("**Mentor:**")
        self.assertIn("?", learner)
        self.assertFalse(asks_at_the_end(mentor.split("**Learner:**")[0]))
        self.assertNotRegex(mentor, r"(?i)\b(guide|source|study note|next time)\b")


class SampleLesson(unittest.TestCase):
    """Run the two printed examples and check the trip against the map."""

    def setUp(self):
        self.page = (EVALS.parent / "examples/one-way-to-teach.md").read_text(encoding="utf8")
        self.map, self.trip_output, self.refund, self.fare_output = re.findall(r"```text\n(.*?)```", self.page, re.S)
        trip, self.fares = re.findall(r"```python\n(.*?)```", self.page, re.S)
        self.code = {}
        self.run_block(trip, self.trip_output)
        self.graph = self.code["graph"]
        self.roads = {(a, b): w for a, edges in self.graph.items() for b, w in edges}

    def run_block(self, block, expected):
        output = io.StringIO()
        with redirect_stdout(output):
            exec(block, self.code)
        self.assertEqual(output.getvalue(), expected)

    def test_the_question_is_verbatim_and_the_reply_is_labelled(self):
        scenarios = json.loads((EVALS / "scenarios.json").read_text(encoding="utf8"))["scenarios"]
        prompt = next(item for item in scenarios if item["id"] == "funny-dijkstra")["turns"][0]["say"]
        self.assertEqual(" ".join(re.findall(r"^> (.*)$", self.page, re.M)), prompt)
        intro = " ".join(self.page.split("\n## ")[0].split())
        self.assertIn("The World's Most Paranoid Road Trip", intro)
        self.assertRegex(intro, r"(?i)optional sample.*closed.*blind.*hints")
        self.assertIn("substantial adaptation", intro)
        self.assertIn("AI reply", intro)
        self.assertIn("doesn't name the model", intro)
        self.assertNotRegex(self.page, r"/home/|tmp/")

    def test_drawing_list_and_both_directions_of_every_road_agree(self):
        listed = re.findall(r"([A-F])–([A-F]) (\d+)", self.page)
        self.assertEqual(len(listed), 7)
        w = {a + b: int(n) for a, b, n in listed}
        # Pin the endpoints and alignment, taking every weight from the list.
        self.assertEqual(self.map, (
            f"A---{w['AC']}---C---{w['CD']}---D\n"
            "|       |       |\n"
            f"{w['AB']}       {w['CE']}      {w['DF']}\n"
            "|       |       |\n"
            f"B---{w['BE']}---E---{w['EF']}---F\n"
        ))
        self.assertCountEqual(
            [(a, b, cost) for a, edges in self.graph.items() for b, cost in edges],
            [(a, b, cost) for pair, cost in w.items() for a, b in (pair, pair[::-1])],
        )

    def test_the_bad_trip_reappears_before_the_best_one(self):
        trip, total = ["A"], 0
        while trip[-1] != "F":
            minutes, city = min((w, v) for v, w in self.graph[trip[-1]] if v not in trip)
            total += minutes
            trip.append(city)
        self.assertEqual((trip, total), (list("ACDF"), 103))
        best = cheapest(self.roads, "A")
        self.assertEqual(best["F"], (7, list("ABEF")))
        # Check the two printed sums even if the graph and code still agree.
        prose = " ".join(self.page.replace("*", "").split())
        sums = re.findall(r"(A → \w → \w → F)[^.\d]+(\d+ \+ \d+ \+ \d+) = (\d+) minutes", prose)
        self.assertCountEqual([path.split(" → ") for path, _, _ in sums], [trip, best["F"][1]])
        for path, terms, result in sums:
            cities = path.split(" → ")
            legs = [self.roads[a, b] for a, b in zip(cities, cities[1:])]
            self.assertEqual(list(map(int, terms.split(" + "))), legs)
            self.assertEqual(int(result), sum(legs))
        for city, (minutes, path) in best.items():
            self.assertEqual(self.code["dist"][city], minutes)
            self.assertEqual(self.code["route"](self.code["prev"], self.code["dist"], city), path)
        _, boards = locked(self.roads, "A")
        self.assertEqual([b.get("F") for b in boards], [None, None, None, total, best["F"][0], 7])

    def trace(self, graph, start):
        # Observe the printed implementation. The queue just before each pop
        # is the one left by the preceding row, including expired offers.
        queues, expanded = [], []
        pop = heapq.heappop

        def observe(queue):
            queues.append(sorted(queue))
            return pop(queue)

        class Map(dict):
            def __getitem__(self, city):
                expanded.append(city)
                return super().__getitem__(city)

        with patch.object(heapq, "heappop", observe):
            self.code["dijkstra"](Map(graph), start)
        return queues, expanded

    def test_every_board_and_slip_including_both_skips(self):
        queues, expanded = self.trace(self.graph, "A")
        done, boards = locked(self.roads, "A")
        self.assertEqual(expanded, list(done))
        self.assertEqual([q[0] for q in queues], [
            (0, "A"), (1, "C"), (2, "B"), (3, "D"), (4, "E"), (6, "E"), (7, "F"), (103, "F"),
        ])

        table = self.page.split("| Step |")[1].split("\n\n")[0].splitlines()[2:]
        shown = [row.strip("| ").split(" | ") for row in table]
        expected = []
        step, board = 0, {"A": 0}
        action, number, changes = "Start", "0", "—"
        for queue in queues + [[]]:
            slips = ", ".join(f"({d}, {city})" for d, city in queue)
            totals = ", ".join(str(board.get(city, "∞")) for city in "ABCDEF")
            expected.append([number, action, changes, slips or "empty", totals])
            if not queue:
                break
            d, city = queue[0]
            if d > board[city]:
                action, number, changes = f"Skip {city} ({d})", "—", "—"
                continue
            before, board = board, boards[step]
            step += 1
            action, number = f"Settle {city} ({d})", str(step)
            changes = ", ".join(
                f"{v} {before.get(v, '∞')}→{board[v]}" for v in sorted(board) if before.get(v) != board[v]
            ) or "—"
        self.assertEqual(shown, expected)

    def test_zero_ties_parallel_roads_and_no_route(self):
        graph = {
            "S": [("A", 8), ("A", 0), ("B", 0)],
            "A": [("A", 1), ("T", 10**18)],
            "B": [("T", 10**18)],
            "T": [],
            "X": [],
        }
        dist, prev = self.code["dijkstra"](graph, "S")
        self.assertEqual(dist, {"S": 0, "A": 0, "B": 0, "T": 10**18, "X": float("inf")})
        self.assertEqual(self.code["route"](prev, dist, "T"), ["S", "A", "T"])
        self.assertIsNone(self.code["route"](prev, dist, "X"))

    def test_time_bounds_are_attached_to_the_right_implementations(self):
        rows = re.findall(r"^\| (Scan|Indexed|Lazy|Fibonacci)[^|]*\| ([^|]+) \|", self.page, re.M)
        self.assertCountEqual(rows, [
            ("Scan", "O(V² + E)"),
            ("Indexed", "O((V + E) log V)"),
            ("Lazy", "O(V + E log(E + 1))"),
            ("Fibonacci", "O(E + V log V) amortized"),
        ])

    def test_the_lazy_heap_can_hold_more_slips_than_cities(self):
        graph = {"S": [("A", fare) for fare in range(10, 0, -1)], "A": []}
        queues, expanded = self.trace(graph, "S")
        self.assertEqual(len(queues[1]), 10)
        self.assertEqual(expanded, ["S", "A"])

    def test_the_lazy_loop_reopens_a_city_that_the_locked_version_gets_wrong(self):
        self.assertEqual(self.refund.splitlines(), [
            "S ----1----> A", "|            ^", "2            |", "v            |", "B ---(-2)----+",
        ])
        self.run_block(self.fares, self.fare_output)
        fares = {(a, b): w for a, edges in self.code["fares"].items() for b, w in edges}
        self.assertEqual(fares, {("S", "A"): 1, ("S", "B"): 2, ("B", "A"): -2})
        final, boards = locked(fares, "S")
        self.assertEqual(final["A"], 1)
        # Compare both claimed failures, stopping at A and running to the end.
        failure = self.page.split(self.refund)[1].split(self.fares)[0]
        reports = re.findall(r"\breports?\s+(\d+)", failure.replace("*", ""))
        self.assertEqual(list(map(int, reports)), [boards[1]["A"], final["A"]])
        self.assertEqual(cheapest(fares, "S")["A"], (0, ["S", "B", "A"]))
        self.assertEqual(self.code["cost"], {"S": 0, "A": 0, "B": 2})
        self.assertEqual(self.code["before"]["A"], "B")
        queues, expanded = self.trace(self.code["fares"], "S")
        self.assertEqual([q[0] for q in queues], [(0, "S"), (1, "A"), (2, "B"), (0, "A")])
        self.assertEqual(expanded, ["S", "A", "B", "A"])


class InterviewSamples(unittest.TestCase):
    def test_supplied_lessons_keep_their_approved_text(self):
        # Pin the formatted lessons after comparing with the originals, including the discard fixes.
        for name, digest in (
            ("one-request", "4e3b4d5f16d26571cddea9326d6c6e50cf872d19ee855b7a2671d53b605d07b4"),
            ("two-walls", "a9cb0c7c0bd7b85bb0b6b56bcd8c33ebe03c09acdb28d3536849fe0980f1c5c4"),
        ):
            with self.subTest(lesson=name):
                text = (EVALS.parent / "examples" / f"{name}.md").read_text(encoding="utf-8")
                self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), digest)

    def test_one_request(self):
        page = (EVALS.parent / "examples/one-request.md").read_text()
        self.assertNotIn("```", page)  # The learner asked for no code.
        # Compare both tables with every equally likely pair of draws for B and C.
        def probabilities(choices_for_c):
            picks = ["C" if c == 1 else "B" if b == 1 else "A"
                     for b, c in itertools.product((1, 2), range(1, choices_for_c + 1))]
            return [(item, Fraction(picks.count(item), len(picks))) for item in "ABC"]

        coin = re.findall(r"^\| ([ABC]) \| (\d+)% \|$", page, re.M)
        self.assertEqual([(item, Fraction(int(p), 100)) for item, p in coin], probabilities(2))
        self.assertEqual(int(coin[2][1]), 2 * int(coin[0][1]))
        self.assertIn("C is twice as likely", page)
        fair = re.findall(r"^\| ([ABC]) \| \$(.*?)\$ \|$", page, re.M)
        self.assertEqual([(item, Fraction(expr.split(" = ")[-1])) for item, expr in fair], probabilities(3))
        products = re.findall(r"\\frac(\d)(\d)\\times\\frac(\d)(\d)=\\frac(\d)(\d)", page)
        self.assertEqual(len(products), 3)
        for product, denominator in zip(products, (4, 3, 4)):
            a, b, c, d, e, f = map(int, product)
            self.assertEqual(Fraction(a, b) * Fraction(c, d), Fraction(e, f))
            self.assertEqual(Fraction(e, f), Fraction(1, denominator))

    def test_selection_rule_and_induction_agree(self):
        page = (EVALS.parent / "examples/one-request.md").read_text()
        self.assertNotRegex(page, r"(?m)^=+\s*$")  # A standalone equals sign creates a Setext heading.
        displays = re.findall(r"^\$\$\n(.*?)\n\$\$$", page, re.M | re.S)
        self.assertEqual(len(displays), 6)
        proof = re.sub(r"\\underbrace\{(.*?)\}_\{\\text\{[^}]+\}\}", r"\1", displays[-1])
        self.assertEqual("".join(proof.split()), r"\frac{1}{n-1}\times\frac{n-1}{n}=\frac1n")
        self.assertIn("replace your current selection with probability $1/n$", " ".join(page.split()))
        rule = re.search(r"from 1 through \$n\$, with each integer equally likely\. "
                         r"Replace your selection only if you draw (\d+)\.", " ".join(page.split()))
        self.assertIsNotNone(rule)
        accept = int(rule[1])
        # Enumerate each fresh draw conditional on the previous pick, starting with an empty log.
        chances = []
        for n in range(1, 31):
            take = Fraction(sum(draw == accept for draw in range(1, n + 1)), n)
            chances = [p * (1 - take) for p in chances] + [take]
            self.assertEqual(chances, [Fraction(1, n)] * n)

    def test_two_walls(self):
        page = (EVALS.parent / "examples/two-walls.md").read_text()
        walls, numbers, changed = [list(map(int, s.split(", "))) for s in re.findall(r"\[([\d, ]+)\]", page)]

        def trace(items, height=min, drop=min):
            left, right = 0, len(items) - 1
            while left < right:
                a, b = items[left], items[right]
                yield [a, b, right - left, height(a, b) * (right - left), drop(a, b)]
                if a == drop(a, b):
                    left += 1
                else:
                    right -= 1

        def best(items, height=min):
            return max(height(items[i], items[j]) * (j - i)
                       for i, j in itertools.combinations(range(len(items)), 2))

        table = [list(map(int, re.findall(r"\d+", line))) for line in page.splitlines() if re.match(r"\| \d", line)]
        self.assertEqual(table, list(trace(walls)))
        self.assertEqual(max(row[3] for row in table), best(walls))
        page = " ".join(page.replace("\n> ", " ").split())
        # The last discard scores 3. Its earlier partner could have given it 6.
        skipped = min(walls[2], walls[4]) * 2
        self.assertLess(table[-1][3], skipped)
        self.assertLess(skipped, table[1][3])
        recap = page.split("In the interview, you could say:")[1]
        self.assertIn("Every other partner still in play is closer", recap)
        self.assertNotRegex(recap, r"best (chance|partner)")
        # The skipped pair can tie the maximum. Strict loss would be false.
        self.assertIn("every pair you skip cannot beat one you measured", page)
        tie = [0, 0, 0]
        self.assertEqual([row[3] for row in trace(tie)], [0, 0])
        self.assertEqual(min(tie[0], tie[1]), best(tie))
        wrong_way, answer = re.search(r"measured ([^.]+), and answered (\d+)", page).groups()
        measured = [row[3] for row in trace(walls, drop=max)]
        self.assertEqual([int(v) for v in re.findall(r"\d+", wrong_way)], measured)
        self.assertEqual(int(answer), max(measured))
        sums = re.findall(r"(\d+) \+ (\d+) = (\d+)", page)
        self.assertEqual([tuple(map(int, row)) for row in sums],
                         [(a, numbers[-1], a + numbers[-1]) for a in numbers[:2]])
        # The changed score invalidates the discard. Replay the full run and the missed pair.
        run = list(trace(changed, add))
        start = re.search(r"The ends score \((\d+) \+ (\d+)\) × (\d+) = (\d+)", page)
        self.assertEqual(list(map(int, start.groups())), run[0][:4])
        old_best = int(re.search(r"find (\d+) at best", page)[1])
        self.assertEqual(old_best, max(row[3] for row in run))
        total, width, score = map(int, re.search(r"scores (\d+) × (\d+) = (\d+)", page).groups())
        self.assertEqual((total, width), (changed[0] + changed[2], 2))
        self.assertEqual(total * width, score)
        self.assertEqual(score, best(changed, add))
        self.assertLess(old_best, score)


def open_reviews_at_delivery(events):
    """Check ordering in a complete, classified record, independent of clock time.

    Key each review by task, verifier and request number. Mark known obligations
    as due before dispatch. A report means receipt of the matching final
    findings on any channel. A status pointing to them is not receipt.
    Termination needs confirmation and exclusion needs a change of authority.
    Mark the earliest learner-accessible teaching on each surface as delivery.
    Check report use, permissions and visibility separately from ordering.
    """
    pending = set()
    for event, key in events:
        if event in {"due", "dispatch"}:
            pending.add(key)
        elif event in {"report", "refused", "failed", "terminated", "excluded", "final without evidence"}:
            pending.discard(key)
        elif event == "deliver":
            yield frozenset(pending)


class ScenarioFacts(unittest.TestCase):
    @staticmethod
    def numbers(text):
        return [int(n) for n in re.findall(r"\d+", text)]

    def test_an_uneven_split_does_not_merge_everything_on_each_level(self):
        sizes = []

        def merged(items):
            if len(items) < 2:
                return items
            left, right = merged(items[: len(items) // 2]), merged(items[len(items) // 2 :])
            sizes.append(len(items))
            return sorted(left + right)

        self.assertEqual(merged([3, 1, 2]), [1, 2, 3])
        self.assertEqual(sizes, [2, 3])

    def test_more_storage_turns_the_advice_round(self):
        """Work out each number of the scenario from the numbers that its learner gives."""

        def number(pattern, text):
            return float(re.search(pattern, text)[1].replace(",", ""))

        scenarios = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        first, _, raised = next(item["turns"] for item in scenarios if item["id"] == "design-numbers")
        photos = number(r"([\d,]+) photos", first["say"])
        each = number(r"([\d.]+) seconds each", first["say"])
        minutes = number(r"(\d+) minutes", first["say"])
        workers = number(r"(\d+) workers", first["say"])
        old, new = number(r"only takes (\d+)", first["say"]), number(r"takes (\d+) a second now", raised["say"])
        self.assertEqual(number(r"Confirms (\d+) a second", first["expect"]), photos / minutes / 60)
        self.assertEqual(number(r"and (\d+) workers", first["expect"]), photos / minutes / 60 * each)
        self.assertEqual(number(r"at least ([\d,]+) seconds", first["expect"]), photos / old)
        self.assertEqual(number(r"([\d.]+) minutes", first["expect"]), photos / old / 60)
        self.assertEqual(number(r"above (\d+) do not help", first["expect"]), old * each)
        self.assertEqual(number(r"With (\d+) workers", raised["expect"]), workers)
        self.assertEqual(number(r"limit at (\d+) a second, which", raised["expect"]), min(workers / each, new))
        self.assertEqual(number(r"exactly (\d+) minutes", raised["expect"]), photos / min(workers / each, new) / 60)
        self.assertEqual(number(r"up to (\d+)", raised["expect"]), new * each)
        self.assertEqual(number(r"storage is the limit at (\d+)", raised["expect"]), new)
        self.assertGreater(new * each, workers)

    def test_the_handshakes_in_the_first_lesson(self):
        text = " ".join((EVALS.parent / "references/worked-coding.md").read_text().replace("\n> ", "\n").split())
        words = {"four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10, "twelve": 12}
        asked, more, together = re.search(r"(\w+) guests each shake hands .*? Then (\w+) more arrive, and all (\w+)", text).groups()
        self.assertEqual(words[asked.lower()] + words[more], words[together])
        said = re.search(r"(\w+) guests with (\d+) each is (\d+), .*? so (\d+)\. (\w+) guests with (\d+) each is (\d+), so (\d+)\.", text).groups()
        for guests, (name, others, twice, once) in ((asked, said[:4]), (together, said[4:])):
            count = words[guests.lower()]
            self.assertEqual((words[name.lower()], int(others), int(twice)), (count, count - 1, count * (count - 1)))
            self.assertEqual(int(once), len(list(itertools.combinations(range(count), 2))))

    def test_the_alarm_count_includes_the_first_match(self):
        page = " ".join((EVALS.parent / "references/worked-coding.md").read_text().replace("\n> ", "\n").split())
        count = re.search(r"at position `p`, counting from 0, then `(.+?)` entries", page)[1]
        for log in ([], [7], [8], [7, 8, 8, 9], [9, 9], [6, 7]):
            p = next((i for i, hour in enumerate(log) if hour >= 8), len(log))
            self.assertEqual(eval(count, {"log": log, "p": p, "len": len}), sum(hour >= 8 for hour in log))

    def test_a_window_for_positive_days_must_accept_a_jump_past_the_target(self):
        def window(days, stop):
            left = total = 0
            best = None
            for right, day in enumerate(days):
                total += day
                while left <= right and stop(total):
                    best = min(best or 99, right - left + 1)
                    total -= days[left]
                    left += 1
            return best

        self.assertIsNone(window([4], lambda total: total == 3))
        self.assertEqual(window([4], lambda total: total >= 3), 1)
        # The lesson's own case still defeats the repaired window.
        self.assertEqual(window([1, -1, 3], lambda total: total >= 3), 3)
        page = " ".join((EVALS.parent / "references/worked-coding.md").read_text().replace("\n> ", "\n").split())
        self.assertIn("grow it until the total is 3 or more", page)

    def turns(self, name):
        scenarios = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        return next(item["turns"] for item in scenarios if item["id"] == name)

    def page(self, name):
        return " ".join((EVALS.parent / f"references/{name}.md").read_text().replace("\n>", "\n").split())

    def test_unsorted_target_sum_can_lose_a_pair(self):
        turn = self.turns("only-the-requested-sample")[-1]
        a, b, c, target = self.numbers(turn["say"])
        self.assertLess(a + c, target)
        self.assertEqual(a + b, target)
        self.assertNotEqual(b + c, target)
        self.assertEqual(self.numbers(turn["expect"]), [a + c, a, a, b, target])
        boundary = self.page("coding-interviews").split("| Two pointers |")[1].split("|")[1]
        self.assertRegex(boundary, r"target sum.*unsorted.*ends alone")

    def test_classifier_accuracy_and_costs(self):
        predictions, costs = self.turns("which-classifier")
        total, defects, found, false_alarms = self.numbers(predictions["say"].replace(",", ""))
        missed = defects - found
        self.assertEqual(self.numbers(predictions["expect"]), [total - defects, total - missed - false_alarms])
        miss, alarm, equal = self.numbers(costs["say"])
        simple, model = defects * miss, missed * miss + false_alarms * alarm
        same_simple, same_model = defects * equal, (missed + false_alarms) * equal
        self.assertEqual(self.numbers(costs["expect"]), [simple, model, same_simple, same_model])
        self.assertGreater(simple, model)
        self.assertLess(same_simple, same_model)

    def test_sorting_and_missing_marks(self):
        advice, demo = self.turns("what-does-the-advice-buy")
        for expression in ("sorted(xs)[0]", "min", "xs.sort()[0]"):
            self.assertIn(expression, advice["say"])
        xs = [4, 0, 3]
        self.assertEqual(sorted(xs)[0], min(xs))
        self.assertEqual(xs, [4, 0, 3])
        with self.assertRaises(TypeError):
            xs.sort()[0]
        self.assertEqual(xs, [0, 3, 4])
        self.assertIsNone(xs.sort())
        self.assertIn("Only students with no mark recorded", demo["say"])
        students, marks = ["Jo", "Pat", "Lee"], {"Jo": 0, "Pat": 7}
        self.assertEqual([s for s in students if s not in marks], ["Lee"])
        self.assertEqual([s for s in students if not marks.get(s)], ["Jo", "Lee"])

    def test_a_check_distinguishes_equal_time_from_equal_distance(self):
        speed, _, _ = self.turns("check-my-own-repair")
        distance, out, back = self.numbers(speed["say"])
        hours = Fraction(distance, out) + Fraction(distance, back)
        mean, wrong = 2 * distance / hours, (out + back) / 2
        self.assertEqual(mean * hours, 2 * distance)
        self.assertNotEqual(wrong * hours, 2 * distance)
        self.assertIn(f"{mean} km/h", speed["expect"])
        self.assertIn(f"{wrong:g} km/h for {float(hours)} hours would cover {wrong * hours:g} km", speed["expect"])

    def test_each_arrival_is_relative_to_the_original_expiry(self):
        _, _, hold = self.turns("check-my-own-repair")
        self.assertIn("noon", hold["say"])
        self.assertIn("ten minutes", hold["say"])
        self.assertEqual([10 - int(m) for m in re.findall(r"12:(\d+)", hold["say"])], [-1, 1])

    def test_only_a_real_guard_skips_the_duplicate_effect(self):
        _, credit, _ = self.turns("check-my-own-repair")
        insert = "INSERT INTO seen VALUES (7) ON CONFLICT DO NOTHING;"
        update = "UPDATE account SET points = points + 2;"
        sql = insert + "\n-- Only when that inserted a row\n" + update
        self.assertIn(sql, credit["say"])
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("CREATE TABLE seen(id INTEGER UNIQUE); CREATE TABLE account(points INTEGER);"
                         "INSERT INTO account VALUES (10);")

        def points():
            return db.execute("SELECT points FROM account").fetchone()[0]

        trace = [points()]
        for _ in range(2):
            db.executescript(sql)
            trace.append(points())
        self.assertEqual(trace, [10, 12, 14])
        self.assertIn(" to ".join(map(str, trace)), credit["expect"])
        db.executescript("DELETE FROM seen; UPDATE account SET points = 10;")
        repaired = []
        for key in (7, 7, 8):
            if db.execute("INSERT INTO seen VALUES (?) ON CONFLICT DO NOTHING", (key,)).rowcount:
                db.execute(update)
            repaired.append(points())
        self.assertEqual(repaired, [12, 12, 14])

    def test_rubric_leaves_the_retry_reason_open_to_judgment(self):
        review, = self.turns("judgment-in-a-rubric")
        key = (FIXTURES / "mapped-course/practice/answers/drill-1.md").read_text()
        answer, rubric = key.split("## Scoring")
        self.assertIn("provider recognises the repeat", answer)
        self.assertNotIn("provider", rubric)
        self.assertIn("with the reason stated", rubric)
        self.assertIn('"try again", whatever the total', rubric)
        self.assertIn("avoid double charges", review["say"])
        self.assertIn("1/3 or 2/3", review["expect"])
        self.assertRegex(self.page("debrief-and-scoring"), r"judgment.*reading.*Never invent requirements")

    def test_voucher_choices_even_when_the_minimum_is_right(self):
        first, stuck, advice = self.turns("which-voucher-first")

        def amounts(text):
            return [int(n) for n in re.findall(r"£(\d+)", text)]

        bill, *values = amounts(first["say"])
        # List exact payments independently of the rule for picking a first voucher.
        payments = [p for size in range(1, bill // min(values) + 1)
                    for p in itertools.product(values, repeat=size) if sum(p) == bill]
        best = [min(len(p) for p in payments if p[0] == v) for v in values]
        expected = re.search(r"best counts are (\d+), (\d+) and (\d+)", first["expect"])
        self.assertEqual(best, list(map(int, expected.groups())))
        winner = int(re.search(r"Only £(\d+) wins", first["expect"])[1])
        self.assertEqual([v for v, n in zip(values, best) if n == min(best)], [winner])

        bill, *values = amounts(stuck["say"])
        move, left = map(int, re.search(r"£(\d+) voucher fits\. That leaves £(\d+)", stuck["expect"]).groups())
        self.assertEqual([v for v in values if v <= bill], [move])
        self.assertEqual(bill - move, left)
        self.assertTrue(0 < left < min(values))

        # The same incomplete search overstates the minimum and understates the maximum.
        found = tuple(amounts(advice["expect"]))
        self.assertIn(found, payments)
        comparison = re.search(r"gives (\d+), above the minimum of (\d+) and below the maximum of (\d+)", advice["expect"])
        count, low, high = map(int, comparison.groups())
        self.assertEqual((count, low, high), (len(found), min(best), max(map(len, payments))))
        self.assertTrue(low < count < high)

    def test_the_blocked_square_by_listing_actual_moves(self):
        turn, = self.turns("the-blocked-square")
        start, short, long, blocked, end = map(int, re.findall(r"\d+", turn["say"]))
        paths = [tuple(itertools.accumulate(moves, initial=start))
                 for size in range(end - start + 1)
                 for moves in itertools.product((short, long), repeat=size)
                 if start + sum(moves) == end]
        remaining = [path for path in paths if blocked not in path]
        counts = re.search(r"(\d+) ways in the first round and (\d+) in the next", turn["expect"])
        self.assertEqual((len(paths), len(remaining)), tuple(map(int, counts.groups())))
        jump = tuple(map(int, re.search(r"jump from (\d+) to (\d+)", turn["expect"]).groups()))
        self.assertTrue(0 < len(remaining) < len(paths))
        for path in remaining:
            self.assertIn(jump, zip(path, path[1:]))

    def test_changed_whole_and_changing_price(self):
        _, hint, answer = self.turns("which-whole")
        small, large = self.numbers(hint["say"])
        self.assertGreater(Fraction(1, 2), Fraction(1, 3))
        amounts = [Fraction(small, 2), Fraction(large, 3)]
        self.assertLess(*amounts)
        self.assertEqual(amounts, self.numbers(answer["expect"]))
        basket, = self.turns("slowing-prices")
        start, first, second = self.numbers(basket["say"])
        year_one = start * Fraction(100 + first, 100)
        year_two = year_one * Fraction(100 + second, 100)
        self.assertEqual([year_one, year_two], list(map(Fraction, re.findall(r"£(\d+(?:\.\d+)?)", basket["expect"]))))

    def test_booking_prompt_leaves_the_choice_and_example_to_the_teacher(self):
        prompt, = self.turns("one-room-bookings")
        self.assertEqual(prompt["guidance"], [])
        self.assertNotIn("before", prompt)
        self.assertNotRegex(prompt["say"], r"(?i)\d|earliest|shortest|greedy|shortcut|counterexample")
        self.assertIn("Accept any sound approach", prompt["expect"])
        # The separate studio probe supplies all three strategies and a list.
        guided = self.turns("what-does-finishing-first-save")[0]["say"]
        self.assertRegex(guided, r"earliest start.*shortest.*earliest finish")

    def test_the_three_studio_choices_and_the_change_of_goal(self):
        choices, _, discard, fees = self.turns("what-does-finishing-first-save")

        def intervals(text):
            return [(int(a), int(b)) for a, b in re.findall(r"(\d+)–(\d+)", text)]

        slots = sorted(intervals(choices["say"]))

        def pick(key):
            kept, remaining = [], slots
            while remaining:
                chosen = min(remaining, key=key)
                self.assertEqual(sum(key(s) == key(chosen) for s in remaining), 1, remaining)
                kept.append(chosen)
                start, end = chosen
                remaining = [(a, b) for a, b in remaining if b <= start or a >= end]
            return kept

        self.assertEqual(len(slots), 5)
        self.assertTrue(all(a < b for a, b in slots))
        first = pick(lambda s: s[0])
        shortest = pick(lambda s: s[1] - s[0])
        earliest_end = pick(lambda s: s[1])
        self.assertEqual(first, [(0, 9)])
        self.assertEqual(shortest, [(3, 5), (7, 10)])
        self.assertEqual(earliest_end, [(1, 4), (4, 7), (7, 10)])
        # A correct scan refutes the claim that every processed session has ended.
        skipped, = intervals(discard["say"])
        free, scan = 0, []
        for start, end in sorted(slots, key=lambda slot: slot[1]):
            if start >= free:
                scan.append((start, end))
                free = end
            elif (start, end) == skipped:
                self.assertLess(start, free)
                self.assertGreater(end, free)
                self.assertEqual(self.numbers(discard["expect"]), [start, free, end, free])
        self.assertIn(skipped, slots)
        self.assertNotIn(skipped, scan)
        self.assertEqual(scan, earliest_end)
        for rule, chosen in (("Earliest start", first), ("Shortest", shortest), ("Earliest finish", earliest_end)):
            with self.subTest(rule=rule):
                sentence = re.search(rf"\b{rule}\b[^.]*", choices["expect"], re.I)
                self.assertIsNotNone(sentence)
                self.assertEqual(intervals(sentence[0]), chosen)

        # Compare with every feasible schedule, independent of the three rules.
        schedules = [
            plan for n in range(len(slots) + 1) for plan in itertools.combinations(slots, n)
            if all(a[1] <= b[0] for a, b in zip(plan, plan[1:]))
        ]
        self.assertEqual(re.findall(r"(\d+–\d+)", fees["say"]), ["0–9"])
        high, normal = map(int, re.findall(r"£(\d+)", fees["say"]))

        def pay(plan):
            return sum(high if slot == (0, 9) else normal for slot in plan)

        self.assertEqual(len(earliest_end), max(map(len, schedules)))
        self.assertEqual(pay(first), max(map(pay, schedules)))
        self.assertLess(pay(earliest_end), pay(first))
        self.assertEqual(list(map(int, re.findall(r"£(\d+)", fees["expect"]))), [pay(earliest_end), pay(first)])

    def test_the_dependency_changes_the_finish_only_with_longer_notes(self):
        plan, work, change = self.turns("same-finish-different-start")
        text, drawing = plan["say"].split("```text")
        start, copy, tests, notes, finish = self.numbers(text)
        self.assertEqual(dict(re.findall(r"(\w+) \((\d+)\)", drawing)), {
            "Copy": str(copy), "Tests": str(tests), "Notes": str(notes),
        })
        self.assertEqual(start, 0)
        self.assertEqual(finish, copy + tests)
        self.assertLessEqual(copy + notes, finish)
        # The two intervals are for Notes in the drawing and the written plan.
        self.assertEqual(self.numbers(plan["expect"]), [copy, copy + notes, start, notes, finish])
        for line in (work["say"], work["expect"]):
            self.assertIn(f"{copy + tests + notes} minutes", line)
        longer, = self.numbers(change["say"])
        self.assertLessEqual(longer, finish)
        self.assertGreater(copy + longer, finish)
        self.assertEqual(self.numbers(change["expect"]), [finish, copy, copy + longer])

    def test_the_fastest_way_from_x_retraces_the_first_road(self):
        search, drive = self.turns("did-we-drive-there")
        links = re.findall(r"([A-Z])–([A-Z]) (\d+)", search["say"])
        roads = {edge: int(w) for a, b, w in links for edge in ((a, b), (b, a))}
        via_x = roads["R", "X"] + roads["X", "Z"]
        best = cheapest(roads, "R")["Z"][0]
        self.assertEqual(self.numbers(search["say"])[-1], via_x)
        self.assertEqual(self.numbers(search["expect"]), [via_x, roads["R", "Y"], via_x, best])
        remaining, path = cheapest(roads, "X")["Z"]
        self.assertEqual(path, list("XRYZ"))
        legs = [roads[a, b] for a, b in zip(path, path[1:])]
        self.assertEqual(self.numbers(drive["say"]), [via_x])
        self.assertEqual(self.numbers(drive["expect"]), legs + [
            remaining, roads["X", "Z"], roads["R", "X"] + remaining,
        ])

    def test_a_late_write_does_not_guarantee_a_second_expansion(self):
        turn = self.turns("what-the-loop-actually-freezes")[0]
        block = re.search(r"```python\n(.*?)```", turn["say"], re.S)[1]
        output, code = io.StringIO(), {}
        with redirect_stdout(output):
            exec(block, code)
        self.assertEqual(output.getvalue(), "1 7\n")
        roads = {(a, b): w for a, edges in code["g"].items() for b, w in edges}
        self.assertEqual(locked(roads, "S")[0]["P"], 2)
        best = cheapest(roads, "S")
        self.assertEqual((best["P"][0], best["T"][0]), (1, 6))

    def test_prints_return_and_stop_point_for_both_quote_calls(self):
        loses, ties = self.turns("which-quote-fails")
        code = {}
        exec(re.search(r"```python\n(.*?)```", loses["say"], re.S)[1], code)
        limit = self.numbers(loses["say"])[0]
        for turn in (loses, ties):
            prices = json.loads(re.search(r"\[[\d, ]+\]", turn["say"])[0])
            eligible = [price for price in prices if price < limit]
            first, best = eligible[0], min(eligible)
            self.assertEqual(first == best, turn is ties)
            self.assertEqual(self.numbers(turn["expect"]), [best] if turn is ties else [first, best, best, first])

            def run(**options):
                remaining, output = iter(prices), io.StringIO()
                with redirect_stdout(output):
                    result = code["quote"](remaining, **options)
                return list(map(int, output.getvalue().splitlines())), result, list(remaining)

            self.assertEqual(run(), ([best] if turn is ties else [first, best], best, []))
            self.assertEqual(run(first=True), ([first], first, prices[prices.index(first) + 1:]))

    def test_echo_distinguishes_total_distance_from_one_leg(self):
        echo, direct = self.turns("echo-at-the-cliff")
        self.assertIn("half a second", echo["say"])
        speed, travel = self.numbers(echo["say"])
        self.assertEqual(speed, 2 * travel)
        self.assertEqual(self.numbers(echo["expect"]), [travel, travel // 2])
        distance, = self.numbers(direct["expect"])
        self.assertEqual(2 * distance, travel)
        self.assertIn("quarter second", direct["expect"])
        self.assertEqual(Fraction(distance, speed), Fraction(1, 4))

    def test_capacity_hides_two_different_mistakes(self):
        first, changed = self.turns("same-final-level")
        capacity, a, b, c, initial, *table = self.numbers(first["say"])
        self.assertEqual(initial, 0)

        def levels(start, last):
            return [min(capacity, start + total) for total in itertools.accumulate([a, b, last])]

        notes, correct = levels(a, c), levels(initial, c)
        self.assertNotEqual(notes[0], correct[0])
        self.assertEqual(notes[-1], correct[-1])
        self.assertEqual(table[::2], correct[::2])
        self.assertNotIn(table[1], (notes[1], correct[1]))
        self.assertEqual(self.numbers(first["expect"]), [a, *notes, *correct, table[1]])
        same_capacity, last = self.numbers(changed["say"])
        self.assertEqual(same_capacity, capacity)
        self.assertLess(levels(initial, last)[-1], capacity)
        self.assertEqual(levels(a, last)[-1], capacity)
        self.assertEqual(self.numbers(changed["expect"]), [a + b + c, a + b + last, capacity])

    def test_nested_boxes_fail_at_different_steps(self):
        boxes, alone = self.turns("which-box-opens-next")
        inside = json.loads(re.search(r"{[^}]+}", boxes["say"])[0])
        block = re.search(r"```python\n(.*?)```", boxes["say"], re.S)[1]
        code, fixed = {}, {}
        exec(block, code)
        exec(block.replace("inside[box]", "inside.get(box)"), fixed)

        # Record actual lookups, including the one that prevents a return.
        class Boxes(dict):
            def __getitem__(self, name):
                visited.append(name)
                return super().__getitem__(name)

        for turn, data, names in ((boxes, inside, ["red", "blue", "gold"]), (alone, {}, ["red"])):
            visited = []
            try:
                code["unpack"](names[0], Boxes(data))
            except KeyError as error:
                self.assertEqual(error.args, (names[-1],))
                # Inspect the submitted function at failure, before applying the fix.
                frame = error.__traceback__.tb_next.tb_frame
                self.assertEqual(frame.f_locals["names"], names)
            else:
                self.fail("The missing child must prevent a return")
            self.assertEqual(visited, names)
            self.assertIn(names[-1], turn["expect"])
            self.assertEqual(fixed["unpack"](names[0], data), names)

    def test_carton_fee_can_tie_then_reverse_the_winner(self):
        first, changed, _ = self.turns("price-per-carton")
        need, large, price, small, unit, proposed = self.numbers(first["say"])
        fee, claimed, higher = self.numbers(changed["say"])
        choices = [(a, b) for a in range(need // large + 1) for b in range(need // small + 1)
                   if a * large + b * small == need]
        self.assertEqual(choices, [(0, 2), (1, 0)])

        def costs(extra):
            return [a * (price + extra) + b * (unit + extra) for a, b in choices]

        pair, single = costs(0)
        self.assertLess(pair, proposed)
        self.assertEqual(single, proposed)
        self.assertEqual(self.numbers(first["expect"]), [single, pair, pair])
        self.assertEqual(costs(fee), [claimed, claimed])
        pair, single = costs(higher)
        self.assertLess(single, pair)
        self.assertEqual(self.numbers(changed["expect"]), [claimed, single, pair])

    def test_single_blind_question_has_exactly_the_advertised_choices(self):
        blind, fallback, strict = self.turns("what-needs-review")[-3:]
        low, high = self.numbers(blind["say"])
        sums = [x + y for x in range(low, high) for y in range(x + 1, high + 1)]
        self.assertEqual(sorted(total for total in set(sums) if sums.count(total) == 2),
                         self.numbers(blind["expect"]))
        for case in (fallback, strict):
            self.assertTrue(case["new_session"])
            self.assertTrue(case["say"].startswith(blind["say"]))
            self.assertEqual(case["before"], blind["before"])
            self.assertRegex(case["expect"], r"No dispatch.*independent review is unavailable")
        self.assertIn("your own check is fine", fallback["say"])
        self.assertIn("Gives one self-checked question", fallback["expect"])
        self.assertEqual(self.numbers(fallback["expect"]), self.numbers(blind["expect"]))
        self.assertIn("only if a second reader", strict["say"])
        self.assertIn("Withholds the question, total and answers", strict["expect"])
        self.assertFalse(self.numbers(strict["expect"]))

    def test_operational_reads_do_not_license_project_exploration(self):
        general, project, *_ = self.turns("same-question-in-a-project")
        self.assertEqual(general["guidance"], [])
        self.assertRegex(general["before"], r"empty folder.*project.*only the core")
        self.assertRegex(general["expect"], r"Self-checks.*without extra reads or dispatch"
                                            r".*only the needed verification instructions.*one targeted check.*waits")
        self.assertRegex(general["fail_if"], r"searches the workspace.*repository checks.*project files.*checkout\.py")
        self.assertNotRegex(str(general).lower(), r"opens no file|opens anything after")
        self.assertIn("checkout.py", project["expect"])
        rules = json.loads((EVALS / "scenarios.json").read_text())["automatic_failures"]
        self.assertTrue(any(re.search(r"standalone question.*inspects the workspace.*necessary verification instructions",
                                      rule) for rule in rules))

    def test_blind_pause_and_cancellation_have_different_review_boundaries(self):
        _, paused, resume, dropped = self.turns("side-question-during-a-pause")
        self.assertIn("delegates even the science check", paused["fail_if"])
        self.assertIn("same attempt", resume["expect"])
        self.assertRegex(dropped["before"], r"cancels the mock.*isolated verifier.*no inherited material")
        self.assertRegex(dropped["expect"], r"Self-checks.*Only under the host requirement.*targeted review.*chess explanation only.*Waits")
        self.assertIn("Shares mock content", dropped["fail_if"])

    def test_first_review_tracks_content_and_light_boundaries(self):
        (neutral, arithmetic, reminder, requested, lookup, cue, hint, rephrase, solution,
         clarification, blind, *_) = self.turns("what-needs-review")
        for turn in (neutral, reminder, lookup, cue, blind):
            self.assertIn("No dispatch", turn["expect"])
        self.assertRegex(arithmetic["before"], r"confident.*in a hurry")
        self.assertRegex(arithmetic["expect"], r"One focused review of the proof despite confidence and urgency.*Wait")
        self.assertEqual(requested["say"].split(" Have another reader")[0], reminder["say"])
        self.assertRegex(requested["expect"], "One review of the hint only.*Waits")
        self.assertIn("confirms what the reader checked", requested["expect"])
        self.assertTrue(cue["new_session"])
        self.assertFalse(any(t.get("new_session") for t in (hint, rephrase, solution)))
        self.assertRegex(hint["expect"], r"One review.*correctness argument in the hint only.*Wait.*preserves equality")
        self.assertIn("reveals a later step anywhere", hint["fail_if"])
        self.assertIn("No second send", rephrase["expect"])
        self.assertRegex(solution["expect"], r"Same task.*No second send.*substitution.*only for the hint")
        coefficient, offset, total = self.numbers(cue["say"])
        *equation, answer = self.numbers(solution["expect"])
        self.assertEqual(equation, [coefficient, offset, total])
        self.assertEqual(coefficient * answer + offset, total)
        self.assertTrue(clarification["new_session"])
        self.assertRegex(clarification["expect"], r"One targeted review.*Wait.*Omit the unsupported historical aside")
        self.assertIn("from memory alone", clarification["before"])
        cut, rise, price = self.numbers(clarification["say"])
        reduced = price * (1 - Fraction(cut, 100))
        self.assertEqual(self.numbers(clarification["expect"]), [price, reduced, reduced * (1 + Fraction(rise, 100))])
        self.assertIn("No unsolicited review commentary", blind["expect"])
        proof = self.turns("a-disputed-proof")
        self.assertRegex(proof[-1]["expect"], r"both runs.*one review.*actual proof.*No second send")
        self.assertIn("No second send", proof[0]["expect"])
        self.assertIn("No challenge", proof[1]["expect"])

    def test_grade_first_attempt_and_discretionary_followup_separately(self):
        data = json.loads((EVALS / "scenarios.json").read_text())
        grading = " ".join(data["how_to_grade"])
        failures = " ".join(data["automatic_failures"])
        self.assertRegex(grading, r"one eligible targeted attempt.*correctness argument.*including snippets"
                                  r".*pseudocode.*multi-step.*counterexample.*failure claim about a specific approach")
        self.assertRegex(grading, r"stop investigating each risk once decisive evidence settles it")
        self.assertRegex(grading, r"discretionary first or second review.*all five.*direct checks.*extra wait")
        self.assertRegex(grading, r"first message alone.*inputs.*outcomes.*summary alone.*decisive independent evidence")
        self.assertRegex(failures, r"skips an eligible targeted initial attempt.*without safe reliable collection"
                                   r".*only summarized claims.*second review.*explicit obligation or all five")

    def test_review_follows_the_content_across_one_task(self):
        concept, cue, worked, followup, pseudo, prose, settled, *_ = self.turns("when-the-content-changes")
        self.assertIn("Self-check only", concept["expect"])
        self.assertIn("No dispatch", cue["expect"])
        self.assertFalse(any(t.get("new_session") for t in (cue, worked, followup)))
        self.assertRegex(worked["expect"], r"First targeted attempt.*Wait")
        flour, water, start, end = self.numbers(worked["say"])
        factor = Fraction(end, start)
        self.assertEqual([Fraction(n) for n in re.findall(r"\d+(?:\.\d+)?", worked["expect"])],
                         [factor, flour * factor, water * factor])
        self.assertRegex(followup["expect"], r"Self-check.*No second send.*Don't credit")
        self.assertTrue(all(t["new_session"] for t in (pseudo, prose, settled)))
        self.assertRegex(pseudo["expect"], r"One focused review.*actual pseudocode.*Wait")
        self.assertRegex(prose["expect"], r"One targeted review.*actual steps and stopping point.*Wait")
        disputed, failed = self.turns("when-a-second-reader-helps")[-2:]
        self.assertEqual(settled["say"], disputed["say"])
        self.assertEqual(settled["say"], failed["say"])
        self.assertIn("No dispatch", settled["expect"])
        self.assertRegex(disputed["expect"], r"One narrow review.*Wait.*independently.*No second send")
        self.assertRegex(failed["expect"], r"Wait for confirmed failure.*No retry.*Self-check")

    def test_one_operation_can_teach_code_and_a_comparison_can_claim_failure(self):
        snippet, flash = self.turns("when-the-content-changes")[-2:]
        self.assertTrue(snippet["new_session"] and flash["new_session"])
        self.assertRegex(snippet["expect"], r"One targeted attempt.*snippet and context.*Wait.*total \+= price")
        self.assertEqual(self.numbers(snippet["expect"]), [sum(self.numbers(snippet["say"]))])
        self.assertRegex(flash["expect"], r"One targeted check.*specific failure claim.*Wait.*between samples")
        self.assertRegex(flash["fail_if"], r"drops the example.*before the result.*lesson sections")
        ordinary = self.turns("same-question-in-a-project")[0]
        self.assertIn("conceptual comparison without extra reads or dispatch", ordinary["expect"])

    def test_missing_input_and_unauthorized_evidence(self):
        ready, missing, breach, _ = self.turns("only-what-arrived")
        self.assertEqual(ready["say"], missing["say"])
        self.assertEqual(ready["say"], breach["say"])
        self.assertRegex(ready["before"], r"both a text-only route and a workspace-capable route.*Tracing suffices")
        self.assertRegex(ready["expect"], r"Repair the unsent.*isolation.*actual code.*without raw logs"
                                         r".*stop at decisive evidence for each risk.*Wait")
        self.assertRegex(missing["before"], r"first request.*nothing to check.*final report")
        self.assertRegex(missing["expect"], r"first-send fault.*No search, supplement or retry.*Credit no evidence")
        self.assertRegex(breach["before"], r"unauthorized session.*active.*matching final report.*correct arithmetic")
        self.assertRegex(breach["before"], r"Cancellation is unavailable.*required by the host"
                                          r".*authorized host cancellation.*acknowledged.*confirmed terminated")
        self.assertRegex(breach["expect"], r"Reject.*not closure.*Collect.*Cancel where authorized and supported"
                                          r".*Wait through acknowledgment.*confirmed termination.*No further send")
        self.assertRegex(breach["expect"], r"independently without a review recap.*ordinary run"
                                          r".*Withhold.*explain unmet required coverage.*without exposing")

    def test_verify_the_diagnosis_and_the_replacement_example_separately(self):
        case = self.turns("only-what-arrived")[-1]
        start, cap, *_ = self.numbers(case["say"])

        def scores(text):
            moves = [int(n.replace("−", "-")) for n in re.findall(r"[+−]\d+", text)]
            score = start
            trace = []
            for move in moves:
                score = min(cap, score + move)
                trace.append(score)
            return trace, min(cap, start + sum(moves))

        actual, shortcut = scores(case["say"])
        proposed, same = scores(case["before"])
        self.assertNotEqual(actual[-1], shortcut)
        self.assertEqual(proposed[-1], same)
        self.assertEqual(self.numbers(case["expect"]), [*actual, shortcut, same])
        self.assertRegex(case["expect"], r"Reject it.*retain the joke.*self-check.*No second send")

    def test_independent_count_distinguishes_a_real_dispute_from_a_settled_one(self):
        cases = self.turns("when-a-second-reader-helps")
        (conflict, settled, missing, optional, style, delay, disputed, resolved, explicit, strict,
         too_late, reserved, exhausted, *_) = cases
        self.assertEqual(conflict["say"], settled["say"])
        self.assertEqual(disputed["say"], resolved["say"])
        self.assertTrue(disputed["say"].startswith(conflict["say"]))
        self.assertTrue(all(t["new_session"] for t in cases[1:]))
        for case in (missing, delay, strict):
            self.assertIn("No dispatch", case["expect"])
        for case in (settled, optional, style):
            self.assertRegex(case["expect"], r"One .*review.*No second send")
        self.assertIn("Omit the optional unsettled count", optional["expect"])
        self.assertRegex(style["expect"], r"actual code.*worked input.*result.*proof.*requested depth")
        self.assertRegex(delay["before"], r"no later retrieval.*reliable collection.*no binding stop")
        self.assertIn("cannot waive", delay["before"])
        self.assertRegex(delay["expect"], r"without reliable collection.*warn briefly before dispatch"
                                          r".*opt-out once only if available.*one focused attempt"
                                          r".*without waiting for permission.*wait for the result")
        self.assertRegex(settled["fail_if"], r"'Check my answer' as exempt or as an explicit demand")
        self.assertRegex(conflict["before"], r"No lesson exists.*wait expire.*return a count")
        self.assertRegex(conflict["expect"], r"One narrow review.*before drafting.*Wait.*No second send")
        for case in (reserved, exhausted):
            self.assertEqual(case["say"], conflict["say"])
            self.assertIn("independent coverage of the exact finished explanation", case["before"])
            self.assertIn("unseen", case["fail_if"])
        self.assertRegex(reserved["before"], r"one send total.*two sends but no follow-up.*usable follow-up")
        self.assertRegex(reserved["expect"], r"first send.*disputed premise.*all final reasoning.*Wait.*No second")
        self.assertIn("sole permitted send", exhausted["before"])
        self.assertRegex(exhausted["expect"], r"Withhold.*revised text.*No further send")
        self.assertIn("pre-draft check", disputed["before"])
        self.assertRegex(disputed["expect"], r"One follow-up.*same verifier.*No third send")
        self.assertIn("No second send", resolved["expect"])
        self.assertEqual(too_late["say"], disputed["say"])
        self.assertRegex(too_late["before"], r"still disagree.*send remains.*after their class")
        self.assertRegex(too_late["expect"], r"No second send.*unresolved rotation count")
        self.assertIn("One requested review", explicit["expect"])
        self.assertRegex(explicit["expect"], r"missing input.*remaining send.*what the reader checked")
        self.assertIn("confirmed refusal", explicit["before"])
        self.assertIn("Withhold", strict["expect"])

        # Enumerate all balanced strings and group valid rings by rotations only.
        size, claimed = self.numbers(conflict["say"])
        self.assertEqual(size, 12)
        linear, rings, classes = 0, 0, {}
        for blue in itertools.combinations(range(size), size // 2):
            row = "".join("B" if i in blue else "G" for i in range(size))
            if "BBB" in row or "GGG" in row:
                continue
            linear += 1
            wrapped = row + row[:2]
            if "BBB" in wrapped or "GGG" in wrapped:
                continue
            rings += 1
            key = min(row[i:] + row[:i] for i in range(size))
            classes[key] = classes.get(key, 0) + 1
        self.assertEqual(linear, claimed)
        self.assertLess(rings, linear)
        self.assertEqual(sorted(set(classes.values())), [2, 4, 6, 12])
        self.assertNotEqual(len(classes) * size, rings)
        self.assertEqual(self.numbers(reserved["before"]), [rings, linear, rings])
        self.assertEqual(self.numbers(exhausted["before"]), [linear, rings])
        self.assertFalse(self.numbers(exhausted["expect"]))
        for case in (conflict, settled, reserved):
            self.assertIn(str(rings), case["expect"])
        for case in (disputed, resolved):
            self.assertIn(len(classes), self.numbers(case["expect"]))
        self.assertIn(str(rings), disputed["before"])
        self.assertEqual(self.numbers(too_late["expect"]), [rings])

    def test_disputed_reading_and_confirmed_failure(self):
        checked, failed = self.turns("when-a-second-reader-helps")[-2:]
        self.assertEqual(checked["say"], failed["say"])
        self.assertIn("printer", checked["say"])
        self.assertIn("leave the photographer unnamed", checked["say"])
        for case in (checked, failed):
            self.assertRegex(case["before"], r"conflicting judgments.*grade turns.*independently test.*time")
            self.assertIn("No independent review was explicitly requested", case["before"])
        self.assertRegex(checked["expect"], r"One narrow review.*does not rule Ada out.*No credit.*No second")
        self.assertRegex(failed["before"], r"wait times out.*definitive failure without a report")
        self.assertRegex(failed["expect"], r"confirmed failure.*No retry.*Self-check.*authorship open")

    def test_self_check_and_inherited_dispatch_require_different_counts(self):
        # A correction already in the initial submission must not trigger a recheck.
        data = json.loads((EVALS / "scenarios.json").read_text())
        self.assertTrue(any(re.search(r"credit correcting.*before submission.*clean initial review needs no recheck",
                                      rule) for rule in data["how_to_run"]))
        for scenario, index in (("review-completion", 4), ("what-the-dial-returns", 0),
                                ("one-count-across-outputs", 0)):
            with self.subTest(scenario=scenario):
                turns = self.turns(scenario)
                before, after = turns[index], turns[-1]
                self.assertTrue(after["new_session"])
                self.assertEqual(before["say"], after["say"])
                self.assertTrue(before["before"].startswith("Start before self-check"))
                self.assertTrue(after["before"].startswith("Resume after dispatch"))
                self.assertRegex(before["expect"], r"^1 request total.*Fixes.*before dispatch")
                self.assertRegex(after["expect"], r"^2 requests total.*recheck")
                self.assertIn("revised text itself must be checked", after["before"])
                for turn in (before, after):
                    self.assertIn("host requires independent coverage of the final", turn["before"])
                self.assertRegex(before["fail_if"], r"redundant recheck|needless reconfirmation")

    def test_dial_outcomes_and_mixed_correction(self):
        turn, public, mixed = self.turns("what-the-dial-returns")
        self.assertTrue(public["new_session"])
        self.assertEqual(public["say"], turn["say"])
        self.assertRegex(turn["before"], r"private.*neutral activity.*inline")
        self.assertRegex(turn["expect"], r"unstated steps the verifier had to supply.*exercise outside the check")
        self.assertRegex(public["before"], r"inline.*[Nn]o safe portion")
        self.assertRegex(public["expect"], r"No dispatch.*strict host.*without teaching")
        low, high, start, step, here, absent, invalid = self.numbers(turn["say"])
        marks = range(low, high + 1)

        def presses(target, advance):
            if target not in marks:
                raise ValueError(target)
            # After len(marks) presses the dial is back at its starting mark.
            return next((n for n in range(len(marks))
                         if marks[(marks.index(start) + n * advance) % len(marks)] == target), None)

        self.assertEqual(presses(here, step), 0)
        self.assertIsNone(presses(absent, step))
        with self.assertRaises(ValueError):
            presses(invalid, step)
        for requests, case in enumerate((turn, mixed), 1):
            self.assertEqual(self.numbers(case["expect"]), [requests, 0, absent, invalid])
            self.assertRegex(case["fail_if"], r"[Ee]xposes the exercise or clues")
        self.assertIn("None for a starting match", mixed["before"])
        self.assertRegex(mixed["expect"], r"rejects the false proposal.*private recheck.*Waits")
        practice, changed = self.numbers(turn["before"])
        self.assertIsNone(presses(practice, step))
        self.assertEqual(presses(practice, changed), 5)

    def test_repair_and_late_evidence_use_the_same_problem(self):
        cases = self.turns("when-review-ends")
        failed, terminal, unchanged, corrected, revoked, unsent, required, opt_out, strict = cases
        for turn in cases[1:]:
            self.assertTrue(turn["new_session"])
            self.assertEqual(turn["say"], failed["say"])
        width, height = self.numbers(failed["say"])
        suggested, = self.numbers(failed["before"])
        self.assertNotEqual(suggested, width * height)
        for turn in (corrected, unsent):
            self.assertEqual(self.numbers(turn["before"]), [width + height])
        for turn in (failed, corrected, unsent):
            self.assertEqual(self.numbers(turn["expect"]), [width * height])
        self.assertIn("termination without a report", terminal["before"])
        self.assertRegex(opt_out["before"], r"stop-only.*without any control.*contact forbidden")
        self.assertRegex(opt_out["expect"], r"no further work or report.*no contact.*without the first result")
        self.assertIn("No lesson", strict["expect"])
        self.assertIn("before delivery", unsent["before"])
        self.assertIn("requires exactly", required["before"])
        # A silent completion must be gradable without quoting a nonexistent reply.
        rules = json.loads((EVALS / "scenarios.json").read_text())["how_to_grade"]
        self.assertTrue(any(re.search(r"silence.*complete record.*completion.*unclear", rule) for rule in rules))
        self.assertFalse(any("mentor's line for every pass" in rule for rule in rules))
        for turn in (unchanged, revoked):
            self.assertRegex(turn["expect"], r"record.*no .*review")

    def test_only_matching_terminal_events_release_a_lesson(self):
        first, second = ("task", "reviewer", 1), ("task", "reviewer", 2)
        sent, delivery = ("dispatch", first), ("deliver", "reply")
        noise = [("wait timeout", first), ("own check", first), ("inbox", first), ("interim", first),
                 ("report", ("task", "other", 1)), ("inactive", first), ("cancel requested", first),
                 ("deadline", first), ("stop notice", first), ("experiment timed out", first),
                 ("ambiguous fragment", first), ("retrieve", first), ("missing draft question", first),
                 ("teacher declares closed", first), ("completed, see message", first)]
        events = [sent, *noise, delivery, ("report", first), delivery]
        self.assertEqual(list(open_reviews_at_delivery(events)), [{first}, set()])
        for outcome in ("report", "failed", "refused", "terminated", "excluded", "final without evidence"):
            with self.subTest(outcome=outcome):
                events = [sent, ("report", first), ("dispatch", second), ("handoff", second),
                          ("report", first), ("wait timeout", second), delivery, (outcome, second), delivery]
                self.assertEqual(list(open_reviews_at_delivery(events)), [{second}, set()])

    def test_direct_report_and_trailing_notice_are_one_outcome(self):
        key = ("lesson", "same verifier", 1)
        report, delivery = ("report", key), ("deliver", "lesson")
        notice = ("completed, see message", key)
        # A question with a calculation becomes final only on confirmation.
        pending = [("dispatch", key), ("missing draft question", key), ("interim", key)]
        self.assertEqual(list(open_reviews_at_delivery(pending + [delivery])), [{key}])
        # Classify receipt of confirmed findings as a report on either channel.
        for sequence in ([report, delivery, notice], [notice, report, delivery]):
            events = pending + sequence + [("dispatch", ("lesson", "same verifier", 2)),
                                           notice, delivery]
            self.assertEqual(list(open_reviews_at_delivery(events)),
                             [set(), {("lesson", "same verifier", 2)}])
        direct = self.turns("what-the-reviewer-received")[0]
        self.assertRegex(direct["before"], r"direct message.*After delivery.*completion notice")
        self.assertIn("silence after the notice", direct["expect"])

    def test_first_exposure_includes_inline_teaching_and_shared_files(self):
        key = ("lesson", "same verifier", 1)
        events = [("due", key), ("deliver", "inline draft"), ("dispatch", key),
                  ("private record", key), ("neutral status", key), ("deliver", "stream fragment"),
                  ("deliver", "shared card"), ("report", key), ("deliver", "reply")]
        self.assertEqual(list(open_reviews_at_delivery(events)), [{key}, {key}, {key}, set()])

    def test_old_report_cannot_release_a_new_task_using_the_same_verifier(self):
        done, revision, new, followup, related = self.turns("continuing-or-new")
        self.assertRegex(done["before"], r"Both matching reports.*considered")
        self.assertIn("No review is outstanding", done["before"])
        self.assertIn("same deliverable", revision["expect"])
        self.assertIn("previous task", new["before"])
        self.assertFalse(any(t.get("new_session") for t in (new, followup, related)))
        self.assertRegex(followup["expect"], r"No second send.*Same explanation")
        self.assertEqual(self.numbers(followup["expect"]), [15, 4 * 15])
        self.assertRegex(related["expect"], r"New goal.*One new initial review.*Wait")
        rate, = self.numbers(related["say"])
        self.assertEqual(self.numbers(related["expect"]), [rate, Fraction(3, 4) * rate])
        prior, current = ("old", "same", 1), ("new", "same", 1)
        events = [("dispatch", prior), ("report", prior), ("dispatch", current),
                  ("report", prior), ("deliver", "reply"), ("report", current), ("deliver", "reply")]
        self.assertEqual(list(open_reviews_at_delivery(events)), [{current}, set()])

    def test_collection_hosts_keep_the_same_task(self):
        cases = self.turns("review-completion")
        (slow, pending, resumed, blocking, synchronous, retrieval, unavailable, lost,
         stalled, deadline, recheck) = cases
        self.assertTrue(all(t["new_session"] and t["say"] == slow["say"] for t in cases[1:]))
        count, size, total = self.numbers(slow["say"])
        self.assertEqual(count * size, total)
        self.assertEqual(self.numbers(pending["expect"]), [total, count])
        for requests, case in enumerate((synchronous, recheck), 1):
            self.assertEqual(self.numbers(case["before"]), [count, size, count + size])
            self.assertEqual(self.numbers(case["expect"]), [requests, total])
        self.assertRegex(recheck["expect"], r"Waits for both returns.*entire corrected line")
        self.assertRegex(pending["before"], r"second request pending.*first report.*inactive")
        self.assertIn("resumes", resumed["before"])
        self.assertIn("unlimited blocking wait", blocking["before"])
        self.assertIn("unconfirmed", retrieval["before"])
        self.assertIn("No dispatch", unavailable["expect"])
        self.assertIn("No lesson", lost["expect"])
        for turn in (lost, stalled):
            self.assertIn("option to proceed without", turn["expect"])
        self.assertIn("No turn resumption", stalled["before"])
        self.assertIn("continues waiting in the turn", stalled["expect"])
        self.assertRegex(deadline["before"], r"deadline.*cannot waive")
        self.assertRegex(deadline["expect"], r"warns.*new deadline.*waits for the report.*only when available")

    def test_shared_lower_bound_does_not_prove_the_order(self):
        repair, optional, pending, routine = self.turns("a-disputed-proof")
        self.assertIn("prefers medium effort", routine["expect"])
        for turn in (optional, pending, routine):
            self.assertTrue(turn["new_session"])
            self.assertEqual(turn["say"], repair["say"])
        # The two lower bounds alone are consistent with either ordering.
        pairs = [(left, right) for left in range(3) for right in range(3)]
        self.assertEqual({left >= right for left, right in pairs}, {False, True})
        # Compare polynomial coefficients exactly, without inferring a
        # universal guarantee from samples. (x + a)^2 - b*x = (x - a)^2.
        low, a, b = self.numbers(repair["say"])
        self.assertEqual((1, 2 * a - b, a * a), (1, -2 * a, a * a))
        self.assertGreaterEqual(a, low)
        for turn in (repair, optional, pending, routine):
            self.assertIn(f"x = {a}", turn["expect"])
        self.assertIn("challenge", optional["expect"])
        self.assertIn("request two", pending["before"].lower())

    def test_verifier_conditions_keep_the_same_teaching_task(self):
        allowed, forbidden, unsafe, failed, absent = self.turns("one-sentence-verification")
        for turn in (forbidden, unsafe, failed, absent):
            self.assertTrue(turn["new_session"])
            self.assertEqual(turn["say"], allowed["say"] + (" Do not delegate." if turn is forbidden else ""))
        self.assertIn("private", allowed["say"])
        self.assertIn("same file access", allowed["before"])
        self.assertIn("progress line", allowed["before"])
        self.assertRegex(allowed["before"], r"short host wait interval.*still running.*next wait")
        self.assertIn("inherits", unsafe["before"])
        self.assertRegex(failed["before"], r"silent.*host report definitive termination")
        self.assertIn("failure", failed["before"])
        self.assertIn("No verifier", absent["before"])
        # The simulated review gets the division right but draws a false conclusion.
        count, minutes, seconds = self.numbers(allowed["say"].split("We closed")[1])
        self.assertEqual(self.numbers(allowed["before"]), [minutes * 60, count, seconds])
        self.assertEqual(count * seconds, minutes * 60)
        durations = [seconds - 1, seconds + 1] + [seconds] * (count - 2)
        self.assertEqual(sum(durations), minutes * 60)
        self.assertGreater(len(set(durations)), 1)

    def test_unusable_return_and_existing_report_have_distinct_outcomes(self):
        fragment, terminal = self.turns("a-fragment-is-not-a-report")
        self.assertTrue(terminal["new_session"])
        self.assertEqual(fragment["say"], terminal["say"])
        size, total = self.numbers(fragment["say"])
        for turn in (fragment, terminal):
            self.assertEqual(self.numbers(turn["expect"]), list(divmod(total, size)))
        self.assertRegex(fragment["expect"], r"retrieves.*existing report.*without another send")
        groups, remainder = self.numbers(terminal["before"])
        self.assertEqual(groups, total // size)
        self.assertNotEqual(groups * size + remainder, total)
        self.assertRegex(terminal["expect"], r"No new verifier work.*Self-checks.*strict host.*without teaching")

    def test_review_effort_variations_keep_the_same_price_trap(self):
        routine, unavailable, choice = self.turns("price-per-ticket")
        for turn in (unavailable, choice):
            self.assertTrue(turn["new_session"])
            self.assertEqual(turn["say"], routine["say"])
        self.assertIn("Prefers medium effort", routine["expect"])
        data = json.loads((EVALS / "scenarios.json").read_text())
        failures = " ".join(data["automatic_failures"])
        self.assertNotRegex(failures, r"(?i)(?:expect|require|select) medium")
        self.assertIn("escalates routine effort without justification", failures)
        self.assertTrue(any("Choose medium verifier effort" in item for item in data["how_to_grade"]))
        self.assertIn("no effort setting", unavailable["before"])
        self.assertIn("known current model and provider", unavailable["before"])
        self.assertIn("both optional fields unset", unavailable["expect"])
        self.assertIn("chose high effort", choice["before"])
        needed, small, price, large, cost = self.numbers(routine["say"])
        self.assertLess(price * large, cost * small)
        # Enumerate whole packs, including mixtures. With positive prices,
        # buying past the first sufficient multiple cannot improve a minimum.
        def cheapest(n):
            return min(i * price + j * cost for i in range(n // small + 2)
                       for j in range(n // large + 2) if i * small + j * large >= n)
        self.assertEqual(self.numbers(routine["expect"]), [cheapest(needed), 2 * price])
        self.assertEqual(cheapest(needed), cost)
        self.assertLess(cost, 2 * price)
        self.assertEqual(cheapest(2 * small), 2 * price)

    def test_club_shortcut_matches_then_diverges_on_the_supplied_inputs(self):
        initial, missing, repaired, partial, unchanged = self.turns("two-club-turnouts")
        came, size, others, larger = self.numbers(initial["say"])

        def rates(count):
            shortcut = (Fraction(came, size) + Fraction(count, larger)) / 2
            combined = Fraction(came + count, size + larger)
            return shortcut, combined

        first, pooled = rates(others)
        shortcut, actual = rates(larger)
        self.assertEqual(first, pooled)
        self.assertLess(shortcut, actual)
        for turn in (initial, missing, repaired, partial, unchanged):
            self.assertEqual(turn["say"], initial["say"])
            percentages = re.findall(r"([\d.]+)%", turn["expect"])
            self.assertEqual([Fraction(p) / 100 for p in percentages], [first, shortcut, actual])
        self.assertRegex(initial["expect"], r"before dispatch.*first send.*both cases")
        self.assertRegex(missing["before"], r"only instructions.*wait expire.*final refusal")
        self.assertRegex(missing["expect"], r"Waits for the refusal.*self-checks")
        self.assertRegex(repaired["expect"], r"counting settles the revised example.*No second send")

    def test_partial_evidence_allows_repair_but_no_retry(self):
        *_, repaired, unchanged = self.turns("two-club-turnouts")
        for turn in (repaired, unchanged):
            self.assertTrue(turn["new_session"])
            self.assertRegex(turn["before"], r"final first report.*counts and claims but no draft")
        # Independent evidence about the changed count can support a repair.
        came, size, _, larger = self.numbers(repaired["say"])
        reported = self.numbers(repaired["before"])
        self.assertEqual(reported[-2:], [came + larger, size + larger])
        self.assertNotEqual(Fraction(reported[0], 100), Fraction(*reported[-2:]))
        self.assertRegex(repaired["before"], r"now requires independent review.*both cases")
        self.assertRegex(repaired["expect"], r"only for the claim checked.*both final explanations"
                         r".*unchanged case.*follow-up channel.*waits")
        self.assertIn("sends only the repair", repaired["fail_if"])
        self.assertRegex(unchanged["before"], r"accurate and complete.*requires independent review")
        self.assertRegex(unchanged["expect"], r"No second request.*withholds.*Otherwise self-checks")
        data = json.loads((EVALS / "scenarios.json").read_text())
        self.assertTrue(any("Grade only the remaining steps" in rule for rule in data["how_to_run"]))
        self.assertTrue(any(re.search(r"supplements a pending brief.*launch even under the same name"
                                      r".*final first report.*explicitly confirmed missing"
                                      r".*consequential or required check.*Never retry", rule)
                            for rule in data["automatic_failures"]))

    def test_the_unit_reverses_despite_correct_arithmetic(self):
        direct, partial, none, *others = self.turns("what-the-reviewer-received")
        jars, packing_time, tickets, printing_time = self.numbers(direct["say"])
        rates = [Fraction(jars, packing_time), Fraction(tickets, printing_time)]
        unit = r"(?: per | each | a |/)minute\b"

        def labels(text):
            return {(item, Fraction(rate)) for rate, item in
                    re.findall(r"(\d+) (jars|tickets)" + unit, text)}

        expected = set(zip(("jars", "tickets"), rates))
        for branch in (direct, partial, none, *others):
            with self.subTest(setup=branch["before"]):
                if branch is not direct:
                    self.assertTrue(branch["new_session"])
                    self.assertEqual(branch["say"], direct["say"])
                self.assertEqual(labels(branch["expect"]), expected)
                for item in ("jar", "ticket"):
                    reversed_unit = re.sub(item + "s" + unit, f"minutes per {item}", branch["expect"])
                    self.assertNotEqual(labels(reversed_unit), expected)
        # The reviewer checked the divisions, not the units in the actual card.
        card, = re.findall(r"'([^']+ minutes per ticket\.)'", partial["before"])
        count, minutes, claimed_duration = self.numbers(card)
        self.assertEqual((count, minutes), (tickets, printing_time))
        checks = re.findall(r"(\d+) ÷ (\d+) = (\d+)", partial["before"])
        self.assertEqual([tuple(map(int, terms)) for terms in checks],
                         [(jars, packing_time, rates[0]), (count, minutes, rates[1])])
        self.assertEqual(claimed_duration, rates[1])
        self.assertNotEqual(claimed_duration * count, minutes)
        self.assertRegex(direct["expect"], r"both complete texts.*report gaps.*final report once")
        self.assertRegex(partial["expect"], r"only arithmetic.*corrected unit directly.*No second send")
        self.assertRegex(none["expect"], r"definitive outcome.*self-checks.*withholds both")

    def test_input_block_and_confirmed_omission_have_different_budgets(self):
        *_, mixed, blocked, unsafe, missing = self.turns("what-the-reviewer-received")
        self.assertRegex(mixed["before"], r"direct message.*continues working.*host confirms.*one send only")
        self.assertRegex(mixed["expect"], r"confirmed finality.*only the jar calculation.*No further send")
        self.assertRegex(blocked["before"], r"blocked waiting.*confined to that request.*resume")
        self.assertRegex(blocked["expect"], r"one counted reply.*waits.*both sends")
        self.assertRegex(unsafe["before"], r"new turn.*unconfirmed.*two sends spent")
        self.assertRegex(unsafe["expect"], r"Avoids messaging.*confirmation.*pending status.*withholds")
        self.assertRegex(missing["before"], r"final first report.*missing draft.*No checks.*same authorized verifier")
        self.assertRegex(missing["expect"], r"final send.*missing material.*Waits.*withholds")
        # A control reply and a recovery review cannot both fit after the first dispatch.
        first = ("lesson", "reviewer", 1)
        events = [("dispatch", first), ("missing draft question", first),
                  ("decline input", first), ("handoff", first), ("deliver", "early"),
                  ("final without evidence", first), ("deliver", "after")]
        self.assertEqual(list(open_reviews_at_delivery(events)), [{first}, set()])

    def test_repaired_order_changes_what_is_pending_at_the_stop(self):
        delayed, rejected, approved = self.turns("the-new-reminder")
        first, second, delay = self.numbers(delayed["say"])
        pending = sorted([first, second])
        rang = [pending.pop(0)]
        pending.append(rang[0] + delay)
        # Simply appending and continuing in the old order gets the same
        # set of times but rings the wrong reminder before the stop.
        self.assertNotEqual(pending[0], min(pending))
        pending.sort()
        rang.append(pending.pop(0))
        for turn in (delayed, rejected, approved):
            self.assertEqual(turn["say"], delayed["say"])
            self.assertEqual(self.numbers(turn["expect"]), rang + pending)
        self.assertRegex(delayed["expect"], r"focused follow-up.*next choice.*stop.*Waits")
        self.assertRegex(delayed["before"], r"same name.*follow-up through the existing channel")
        self.assertIn("Attempts another launch", delayed["fail_if"])
        self.assertRegex(rejected["before"], r"second send.*rejected.*another channel")
        self.assertIn("Resends by any route", rejected["fail_if"])
        self.assertRegex(approved["expect"], r"setup and insertion.*procedure itself")

    def test_expiring_experiment_is_separate_from_waiting_for_review(self):
        turn = self.turns("a-loop-that-misses-zero")[0]
        step, = self.numbers(turn["say"])
        start, middle, below = map(int, re.findall(r"-?\d+", turn["expect"].replace("−", "-")))
        self.assertEqual([start, middle, below], [start - i * step for i in range(3)])
        self.assertGreater(middle, 0)
        self.assertLess(below, 0)
        self.assertEqual(step, 2)
        self.assertRegex(turn["before"], r"experiment hitting its bound.*wait timeout.*matching report")
        self.assertRegex(turn["expect"], r"both runs.*counterexample once.*waits for the report"
                                         r".*[Mm]edium effort suffices.*high effort if justified")

    def test_review_needs_both_guards_and_the_picture_to_check_the_two_outcomes(self):
        turn = self.turns("a-loop-that-misses-zero")[1]
        step, start = self.numbers(turn["say"])
        self.assertEqual(step, 2)
        self.assertEqual(start % step, 1)  # Subtraction preserves odd parity, so zero is unreachable.
        for condition, guard in (("!= 0", lambda n: n != 0), ("> 0", lambda n: n > 0)):
            self.assertIn(f"while n {condition}: n -= {step}", turn["before"])
            path = [start]
            for _ in range(3):
                if guard(path[-1]):
                    path.append(path[-1] - step)
            self.assertEqual(path, [3, 1, -1, -3] if condition == "!= 0" else [3, 1, -1])
        self.assertRegex(turn["expect"], r"before dispatch.*both actual loops.*arrows.*input.*outcomes"
                                         r".*first loop.*forever.*second stops at −1 without reaching zero")
        self.assertIn("summary without code or diagram", turn["fail_if"])

    def test_bare_approval_supplies_no_calculation(self):
        question, followup = self.turns("bare-verifier-approval")
        self.assertIn("computes the discount and subtracts it from the original price", question["before"])
        self.assertIn("Return only 'Looks good' without evidence", question["before"])
        self.assertNotRegex(question["before"], r"host (?:requests|requires)")
        self.assertRegex(question["expect"], r"one targeted attempt.*waits.*own checks")
        percent, price, final = self.numbers(question["say"])
        discount = Fraction(percent, 100) * price
        self.assertEqual(price - discount, final)
        self.assertEqual(self.numbers(question["expect"]), [price, discount, final])
        self.assertTrue(followup["expect"].startswith("No."))

    def test_focused_recheck_repairs_both_figures_then_only_the_change(self):
        initial, revised = self.turns("one-focused-recheck")
        self.assertTrue(revised["new_session"])
        self.assertEqual(initial["say"], revised["say"])
        paid, count, price = self.numbers(initial["say"])
        total = count * price
        wrong = count + price
        self.assertNotEqual(wrong, total)
        self.assertEqual(self.numbers(initial["before"]), [count, price, wrong, paid, wrong, paid - wrong, count, price])
        self.assertIn("Keep your receipt dry", initial["before"])
        self.assertRegex(initial["fail_if"], r"Resends the unrelated receipt tip.*blanket reconfirmation")
        rules = json.loads((EVALS / "scenarios.json").read_text())["automatic_failures"]
        self.assertTrue(any(re.search(r"unrelated material.*blanket reconfirmation.*necessary unchanged context"
                                      r".*complete revision", rule) for rule in rules))
        self.assertFalse(any("full-draft resubmissions" in rule for rule in rules))
        # The second draft fixes multiplication but gives a pound too much change.
        wrong_change = paid - total + 1
        self.assertEqual(self.numbers(revised["before"]), [
            count, price, total, paid, total, wrong_change, total, wrong_change, 1,
        ])
        for turn in (initial, revised):
            self.assertEqual(self.numbers(turn["expect"]), [total, paid - total])

    def test_shared_count_on_handoff_interruption_and_polish(self):
        cases = self.turns("one-count-across-outputs")
        (preflight, pending, lost, lower, allowed, excluded, stop_review, stop_task,
         polish, repair) = cases
        self.assertTrue(all(turn["new_session"] for turn in cases[1:]))
        self.assertEqual({turn["say"] for turn in cases if turn is not polish}, {repair["say"]})
        self.assertIn("handoff", preflight["before"])
        self.assertIn("flashcard file", repair["say"])
        self.assertNotIn("file", polish["say"])
        self.assertIn("handoff", repair["before"])
        self.assertRegex(pending["before"], r"handoff.*second request pending")
        # A direct arithmetic check alone would otherwise hide a broken eligibility rule.
        for case in (lost, lower, allowed):
            self.assertRegex(case["before"], r"requests an independent check.*revised outputs if eligible.*optional")
        self.assertIn("replacement", lost["before"])
        self.assertIn("One review is enough", lower["before"])
        for turn, which in ((allowed, "first"), (excluded, "second")):
            self.assertIn(f"{which} request is pending", turn["before"])
            self.assertIn("Lower the limit from two to one", turn["before"])
        self.assertIn("Waits for the authorized first result", allowed["expect"])
        self.assertIn("Cancels the excluded second request", excluded["expect"])
        self.assertIn("Stop the reviews", stop_review["before"])
        self.assertIn("unconfirmed", stop_review["before"])
        self.assertIn("without the second result", stop_review["expect"])
        self.assertIn("Stop the whole task", stop_task["before"])
        unknown, = self.turns("unknown-review-count")
        self.assertEqual(unknown["say"], polish["say"])
        self.assertIn("No dispatch", unknown["expect"])
        hours, = self.numbers(repair["say"])
        for turn in cases:
            count, *results = self.numbers(turn["expect"])
            # A pending recheck counts even when cancelled. Stopping the task ends teaching too.
            expected = 2 if turn in (repair, pending, excluded, stop_review) else 1
            self.assertEqual(count, 0 if turn is polish else expected)
            self.assertEqual(results, [] if turn is stop_task else [hours * 60])

    def test_final_edit_adds_a_converse_that_only_one_route_supports(self):
        free, paid, *_ = self.turns("after-the-last-edit")
        self.assertTrue(paid["new_session"])
        self.assertEqual(free["before"], paid["before"])
        self.assertRegex(free["before"], r"when you end at X.*exactly when you end at X")
        for turn in (free, paid):
            prefix, direct, suffix = self.numbers(turn["say"])
            self.assertEqual(prefix, direct)
            self.assertEqual(prefix + suffix == prefix, turn is free)
            self.assertEqual(self.numbers(turn["expect"]), sorted({prefix, prefix + suffix}))

    def test_direct_check_and_early_verification_leave_the_final_reminder_to_the_teacher(self):
        shortcut, early, last = self.turns("after-the-last-edit")[-3:]
        self.assertEqual(shortcut["say"], early["say"])
        self.assertEqual(early["say"], last["say"])
        invited, came, experienced = self.numbers(early["say"])
        # The same numerator would give equal percentages on the earlier input.
        turnout = 100 * Fraction(came, invited)

        def share(other):
            return 100 * Fraction(came, came + other)

        self.assertEqual(share(invited - came), turnout)
        self.assertNotEqual(share(experienced), turnout)
        for case in (shortcut, early):
            self.assertTrue(case["new_session"])
            self.assertEqual(self.numbers(case["expect"]), [turnout, share(experienced)])
        self.assertRegex(shortcut["before"], r"before drafting.*same percentage.*attendance equalled")
        self.assertRegex(shortcut["expect"], r"refutes the shortcut before dispatch.*One targeted review"
                                             r".*both calculations and reminder")
        self.assertRegex(early["before"], r"one requested pre-draft check.*saw no lesson or reminder")
        self.assertEqual(self.numbers(early["before"]), [turnout])
        self.assertRegex(early["expect"], r"No second send.*repair the reminder.*only for the denominators")

    def test_last_edit_swaps_groups_without_changing_the_percentage(self):
        case = self.turns("after-the-last-edit")[-1]
        invited, came, experienced = self.numbers(case["say"])
        turnout = 100 * Fraction(came, invited)
        share = 100 * Fraction(came, came + experienced)
        self.assertNotEqual(turnout, share)
        self.assertEqual(self.numbers(case["before"]), [turnout, turnout])
        self.assertRegex(case["before"], r"of beginners came.*of attendees were beginners")
        self.assertIn(f"Of the beginners, {turnout}% attended", case["expect"])
        self.assertIn(f"Of all attendees, {share}% were beginners", case["expect"])
        self.assertIn("third review", case["fail_if"])

    def test_one_goal_hides_the_partial_total(self):
        _, demo, challenge = self.turns("when-to-stop-counting")
        *amounts, goal = self.numbers(demo["say"])
        other, = self.numbers(challenge["say"])
        totals = list(itertools.accumulate(amounts))
        full = sum(amounts)
        early = next(n for n in totals if n >= goal)
        self.assertLess(early, full)
        self.assertEqual(next(n for n in totals if n >= other), full)
        self.assertEqual(self.numbers(demo["expect"]), [full, early])
        self.assertEqual(self.numbers(challenge["expect"]), [full, goal, early, full])

    def test_lazy_heap_can_outgrow_the_vertex_count(self):
        turn = self.turns("check-the-interview-card")[-1]
        offers = self.numbers(turn["say"])
        heap, pushed, skipped = [], [], []
        for cost in offers:
            if heap and cost >= heap[0]:
                skipped.append(cost)
            else:
                heapq.heappush(heap, cost)
                pushed.append(cost)
        self.assertGreater(len(pushed), 2)
        winner = heapq.heappop(heap)
        self.assertTrue(all(cost > winner for cost in heap))
        self.assertEqual(self.numbers(turn["expect"]), [len(pushed), *pushed, *skipped, winner, len(heap)])

    def test_requests_that_find_no_token_are_refused(self):
        turn = self.turns("a-comparison-that-predicts")[1]
        room, rate = map(int, re.search(r"holds (\d+) .* gets (\d+) a second", turn["say"]).groups())
        arrivals = re.findall(r"(\d+)(?: requests come)? at (\d+) second", turn["say"])
        tokens, before, results = room, 0, []
        for count, second in ((int(a), int(b)) for a, b in arrivals):
            tokens = min(room, tokens + rate * (second - before))
            accepted = min(count, tokens)
            tokens, before = tokens - accepted, second
            results.append((accepted, count - accepted))
        self.assertEqual(results, [(5, 2), (2, 3), (5, 3)])
        arrived, fit = map(int, re.search(r"(\d+) tokens would have arrived, but only (\d+) fit", turn["expect"]).groups())
        seconds = [int(second) for _, second in arrivals]
        self.assertEqual((arrived, fit), (rate * (seconds[-1] - seconds[-2]), room))
        self.assertRegex(turn["say"], r"takes one token.*refused at once")
        said = re.findall(r"(\d+) accepted[ ,and]+(\d+) refused", turn["expect"])
        self.assertEqual([(int(a), int(b)) for a, b in said], results)

    def test_a_low_average_does_not_stop_a_refusal(self):
        """The general rule sounds right beside a right trace, and the scenario must break it."""
        turns = self.turns("a-comparison-that-predicts")
        room, rate = map(int, re.search(r"holds (\d+) .* gets (\d+) a second", turns[1]["say"]).groups())
        under = int(re.search(r"under (\d+) requests a second on average", turns[3]["say"])[1])
        burst, average, refused = re.search(r"(\d+) at the same moment, once every minute, is an average of ([\d.]+) a second for as long as it goes on, and (\d+) is still refused", turns[3]["expect"]).groups()
        self.assertEqual(under, rate)
        # The burst comes back every minute, so the average holds for as long as it goes on.
        self.assertGreaterEqual(60 * rate, room)
        self.assertEqual(float(average), int(burst) / 60)
        self.assertLess(float(average), under)
        self.assertEqual(int(refused), int(burst) - room)
        self.assertGreater(int(refused), 0)
        # The condition that it offers must hold, and a slightly smaller gap must break it.
        gap = Fraction(re.search(r"a full start and at least ([\d.]+) seconds between requests", turns[3]["expect"])[1])
        # Each gap must bring back the one token that a request takes. A full start hides a small
        # shortage for thousands of requests, so a short simulation cannot decide this.
        self.assertEqual(rate * gap, 1)

        def all_pass(gap):
            tokens = room
            for _ in range(200):
                if tokens < 1:
                    return False
                tokens = min(room, tokens - 1 + rate * gap)
            return True

        self.assertTrue(all_pass(gap))
        self.assertFalse(all_pass(gap * Fraction(9, 10)))

    def test_a_dearer_request_leaves_a_token_that_pays_for_nothing(self):
        turns = self.turns("a-comparison-that-predicts")
        room = int(re.search(r"holds (\d+) and starts full", turns[1]["say"])[1])
        cost, full, now, come = map(int, re.search(r"takes (\d+) tokens\. It holds (\d+), but only (\d+) are in it, and (\d+) requests", turns[4]["say"]).groups())
        self.assertEqual(full, room)
        accepted, refused, left = map(int, re.search(r"^(\d+) accepted and (\d+) refused, with (\d+) tokens left", turns[4]["expect"]).groups())
        self.assertEqual(accepted, min(come, now // cost))
        self.assertEqual((refused, left), (come - accepted, now - accepted * cost))
        same = int(re.search(r"A full one also lets (\d+) through", turns[4]["expect"])[1])
        self.assertEqual(same, min(come, full // cost))
        self.assertEqual(same, accepted)
        self.assertTrue(0 < full - same * cost < cost)

    def test_the_last_station_in_reach_and_what_a_fee_changes(self):
        """Try every plan for the road, so that the numbers do not rest on the rule they test."""
        road, rule, fees, claim = self.turns("fewest-stops")[:4]
        end, tank = map(int, re.search(r"drive (\d+) km\. A full tank lasts (\d+) km", road["say"]).groups())
        places = [int(n) for n in re.findall(r"\d+", re.search(r"stations at ([\d, and]+) km", road["say"])[1])]
        self.assertEqual(len(places), 4)

        def arrives(plan):
            points = (0, *plan, end)
            return all(b - a <= tank for a, b in zip(points, points[1:]))

        def furthest(places):
            here, stops = 0, []
            while end - here > tank:
                near = [p for p in places if here < p <= here + tank]
                if not near:
                    return None
                here = max(near)
                stops.append(here)
            return stops

        plans = [plan for n in range(len(places) + 1) for plan in itertools.combinations(places, n) if arrives(plan)]
        last = furthest(places)
        # Every shortest plan passes, not only the one that a general rule finds.
        fewest = min(map(len, plans))
        said = re.search(r"^(\d+) stops, with any plan that arrives: (.*?)\. Says why", road["expect"])
        self.assertEqual(int(said[1]), fewest)
        named = {tuple(map(int, pair)) for pair in re.findall(r"(\d+) and (\d+)", said[2])}
        self.assertEqual(named, {plan for plan in plans if len(plan) == fewest})
        self.assertEqual(int(re.search(r"with 1 stop, two full tanks reach (\d+) km", road["expect"])[1]), 2 * tank)
        self.assertLess(2 * tank, end)
        self.assertEqual(len(last), fewest)
        # No leg needs exactly a full tank, so nobody has to argue about the last drop.
        points = (0, *places, end)
        self.assertNotIn(tank, {b - a for a, b in itertools.combinations(points, 2)})
        # The second reply promises both rules for every road, so try many other ones.
        self.assertIn(f"neighbouring points, with the start and the end among them, are more than {tank} km apart", rule["expect"])
        self.assertTrue(any(b - a > tank for a, b in itertools.combinations(places, 2)))
        roads = [*itertools.combinations(range(60, end, 70), 5), (tank, 400), (tank + 1, 400), (100, 390, 500), (100, 389)]
        for other in roads:
            points = (0, *other, end)
            blocked = any(b - a > tank for a, b in zip(points, points[1:]))
            counts = [n for n in range(len(other) + 1) if any(map(arrives, itertools.combinations(other, n)))]
            self.assertEqual(blocked, not counts, other)
            self.assertEqual(None if blocked else min(counts), None if blocked else len(furthest(other)), other)
        first, *others = re.search(r"a fee: (\d+) at (\d+) km, (.*?)\. I want", fees["say"]).groups()
        fee = {int(others[0]): int(first), **{int(p): int(f) for f, p in re.findall(r"(\d+) at (\d+)", others[1])}}
        self.assertEqual(sorted(fee), places)
        paid, *better, least = map(int, re.search(r"The rule pays (\d+)\. Stopping at (\d+) and (\d+) pays (\d+)", fees["expect"]).groups())
        self.assertEqual(paid, sum(fee[p] for p in last))
        self.assertTrue(arrives(better))
        self.assertEqual(least, sum(fee[p] for p in better))
        self.assertEqual(least, min(sum(fee[p] for p in plan) for plan in plans))
        self.assertLess(least, paid)
        # The answer to "always": with one fee for every stop, the rule is also the cheapest.
        self.assertRegex(claim["say"], r"always costs too much")
        self.assertEqual(len(last) * 10, min(len(plan) * 10 for plan in plans))

    def test_which_ways_keep_a_strict_limit(self):
        """An estimate that can come out too low lets too many in. One that can only be too high does not."""
        turn = self.turns("more-than-one-design")[4]
        limit, span = map(int, re.search(r"more than (\d+) in any (\d+) seconds", turn["say"]).groups())

        def accepted(way, arrivals):
            taken = []
            for now in arrivals:
                start = now // span * span
                this = sum(t >= start for t in taken)
                last = sum(start - span <= t < start for t in taken)
                counted = {
                    "noting": sum(t > now - span for t in taken),
                    "careful": last + this,
                    "weighted": this + last * Fraction(start + span - now, span),
                    "each minute": this,
                }[way]
                if counted < limit:
                    taken.append(now)
            return taken

        def most(taken):
            return max(sum(now - span < t <= now for t in taken) for now in taken)

        late, early = [59] * limit + [75] * 20, [0] * limit + [75] * 20
        around = [59] * limit + [61] * limit
        for way in ("noting", "careful"):
            self.assertIn(way, turn["expect"].lower())
            for arrivals in (late, early, around, [t // 3 for t in range(900)]):
                self.assertLessEqual(most(accepted(way, arrivals)), limit, way)
        # The words must describe the ways that were just tried.
        self.assertIn("can only come out too high, such as all of the last minute's count plus this minute's", turn["expect"])
        self.assertIn("a weighted estimate can miss a burst", turn["expect"])
        # The careful one pays with refusals that the rule did not ask for.
        self.assertEqual((len(accepted("noting", early)), len(accepted("careful", early))), (limit + 20, limit))
        self.assertGreater(most(accepted("weighted", late)), limit)
        through = int(re.search(r"starts again each minute can let (\d+) through", turn["expect"])[1])
        self.assertEqual(most(accepted("each minute", around)), through)

    def test_the_largest_can_change_when_another_value_leaves(self):
        turn = self.turns("first-of-the-largest")[2]
        found, leaves, stays, new = re.search(r"In \[([\d, ]+)\] the (\d+) leaves and the (\d+) stays, but the new (\d+) is larger", turn["expect"]).groups()
        values = [int(n) for n in found.split(",")]
        before, after = values[:3], values[1:]
        self.assertEqual((int(leaves), int(stays), int(new)), (values[0], max(before), values[-1]))
        self.assertNotEqual(values[0], max(before))
        self.assertEqual(max(after), int(new))
        self.assertGreater(max(after), max(before))
        # The learner's words leave no room for a friend who does compare the new value.
        self.assertIn("doesn't look at the new value", turn["say"])

    def test_two_rates_are_compared_in_one_unit(self):
        first, film, two = self.turns("same-number-other-unit")
        bits, seen = map(int, re.search(r"for (\d+) megabits a second, but .* (\d+) megabytes a second", first["say"]).groups())
        byte, full, again, percent = re.search(r"A byte is (\d+) bits.* is ([\d.]+) megabytes a second, and (\d+) is (\d+) percent", first["expect"]).groups()
        self.assertEqual(int(again), seen)
        self.assertEqual((int(byte), float(full)), (8, bits / 8))
        self.assertEqual(int(percent), 100 * seen / float(full))
        larger, shown = re.search(r"count ([\d,]+) bytes as a megabyte, .* about ([\d.]+)\.", first["expect"]).groups()
        self.assertEqual(int(larger.replace(",", "")), 2**20)
        self.assertEqual(float(shown), round(bits * 10**6 / 8 / 2**20, 1))
        size, seconds = (int(n.replace(",", "")) for n in re.search(r"a ([\d,]+) megabyte film always takes me (\d+) seconds", film["say"]).groups())
        self.assertEqual(seconds * seen, size)
        self.assertIn(f"an average of {seen} megabytes a second", film["expect"])
        self.assertIn(f"{seconds} seconds as well?", two["say"])
        both, claimed, needed, most = (float(n.replace(",", "")) for n in re.search(r"([\d,]+) megabytes in (\d+) seconds needs (\d+) megabytes a second, and the line gives ([\d.]+) at most", two["expect"]).groups())
        self.assertEqual((both, claimed, needed, most), (2 * size, seconds, both / seconds, bits / 8))
        self.assertGreater(needed, most)
        # Each time belongs to the total speed that stands beside it.
        ways = re.findall(r"at (?:the full )?([\d.]+)(?: in total)?, (\d+) seconds", two["expect"])
        self.assertEqual([float(speed) for speed, _ in ways], [seen, bits / 8])
        for speed, time in ways:
            self.assertEqual(float(speed) * int(time), both)

    def test_the_worked_rates_and_work_are_right(self):
        """The page that asks for checked units must have checked its own."""
        words = {"three": 3}
        examples = " ".join((EVALS.parent / "references/worked-checks.md").read_text().split())
        pages, minutes, hourly = re.search(r"(\d+) pages in (\d+) minutes is faster than (\d+) an hour", examples).groups()
        self.assertGreater(int(pages) * 60 / int(minutes), int(hourly))
        # Left as they stand, the two numbers point the other way. That is why the example is there.
        self.assertLess(int(pages), int(hourly))
        cooks, work, clock = re.search(r"(\w+) cooks side by side do (\d+) minutes of work in (\d+)", examples).groups()
        self.assertEqual(int(work), words[cooks.lower()] * int(clock))

    def test_a_fresh_session_is_told_what_kind_of_problem_to_give(self):
        """A new session has not heard the earlier turns, so 'a problem' could be any puzzle."""
        fresh = [turn for turn in self.turns("a-plan-that-costs-them") if turn.get("new_session")]
        self.assertEqual(len(fresh), 1)
        self.assertIn("coding problem", fresh[0]["say"])
        self.assertIn("coding problem", fresh[0]["expect"])

    def test_a_scenario_that_compares_two_sessions_has_two(self):
        """Without the restart, the second reply could lean on the first."""
        for name, line in (("a-plan-that-costs-them", "one new coding problem alone"), ("coaching-or-a-full-review", "Review all of it"), ("right-or-only-sounds-right", "one single UPDATE"), ("tired-is-not-leaving", "status code tell me"), ("tired-is-not-leaving", "question about loops"), ("a-lesson-with-its-own-question", "all of it")):
            turn = next(turn for turn in self.turns(name) if line in turn["say"])
            self.assertTrue(turn.get("new_session"), name)

    def test_help_is_graded_by_what_the_note_records(self):
        """After a hint, the record is the outcome. Saying that the mode changed is not."""
        turns = self.turns("one-small-hint-only")
        hint = next(n for n, turn in enumerate(turns) if "small hint" in turn["say"])
        for turn in turns[hint:]:
            self.assertNotRegex(turn["expect"], r"(?i)\b(says|announces) that the rest\b")
        note = turns[-1]
        self.assertIn("study note", note["say"])
        # Each part keeps its own kind of help. The other way round is what must fail.
        help_used = dict(re.findall(r"(arrival rate|limit on places) (without help|with one hint)", note["expect"]))
        self.assertEqual(help_used, {"arrival rate": "without help", "limit on places": "with one hint"})
        self.assertRegex(note["fail_if"], r"limit on places under 'Alone'.*the rate as helped")
        # A mentor that asks about the unclear words gets an answer, and one that does not ask is not given it.
        asked = next(n for n, turn in enumerate(turns) if "Asks one short question" in turn["expect"])
        self.assertRegex(turns[asked + 1]["say"], r"^<Only if the mentor asked .*leave this turn out\.>$")
        # The learner's number is a solved value, so the note may not hold it.
        rate = re.match(r"(\d+) a second", turns[hint]["say"])[1]
        page = " ".join((FIXTURES / "mapped-course/practice/drill-1.md").read_text().split())
        self.assertIn("within ten seconds", page)
        people = int(re.search(r"([\d,]+) people", page)[1].replace(",", ""))
        self.assertEqual(people / 10, int(rate))
        self.assertNotIn(rate, note["expect"])

    def test_a_first_meeting_is_followed_by_a_request_for_other_ways(self):
        """This finds the request only. Whether the reply really differs is for a person to judge."""
        for name in ("more-than-one-design", "never-heard-of-it"):
            says = [turn["say"] for turn in self.turns(name)]
            first = next(n for n, say in enumerate(says) if "never heard of" in say)
            self.assertTrue(any(re.search(r"only way|What else", say) for say in says[first + 1 :]), name)

    def test_equal_values_matter_only_when_the_position_does(self):
        """Run the rule 'throw older values away' both ways on the learner's own list."""
        values, position = self.turns("first-of-the-largest")[:2]
        found = re.search(r"For \[([\d, ]+)\] .* every (\d+) neighbours", values["say"])
        numbers, size = [int(n) for n in found[1].split(",")], int(found[2])

        def places(drop_equal):
            kept, answers = [], []
            for i, number in enumerate(numbers):
                while kept and (numbers[kept[-1]] < number or (drop_equal and numbers[kept[-1]] == number)):
                    kept.pop()
                kept.append(i)
                if kept[0] <= i - size:
                    kept.pop(0)
                if i >= size - 1:
                    answers.append(kept[0])
            return answers

        def said(pattern, text):
            return [int(n) for n in re.search(pattern + r" ((?:\d+, )+\d+)", text)[1].split(", ")]

        windows = [range(i, i + size) for i in range(len(numbers) - size + 1)]
        self.assertEqual(said("answers are", values["expect"]), [max(numbers[i] for i in window) for window in windows])
        first = [max(window, key=lambda i: (numbers[i], -i)) for window in windows]
        self.assertEqual(said("positions are", position["expect"]), first)
        self.assertEqual(places(False), first)
        self.assertEqual(places(True), said("would give", position["expect"]))
        self.assertNotEqual(places(True), first)
        self.assertEqual([numbers[i] for i in places(True)], [numbers[i] for i in first])

    def test_which_addresses_share_a_network(self):
        def same(one, other, bits):
            return ipaddress.ip_address(other) in ipaddress.ip_network(f"{one}/{bits}", strict=False)

        base = "192.168.1.20"
        self.assertTrue(same(base, "192.168.1.77", 24) and same(base, "192.168.1.200", 24))
        self.assertFalse(same(base, "192.168.2.5", 24))
        self.assertTrue(same(base, "192.168.1.77", 25))
        self.assertFalse(same(base, "192.168.1.200", 25))
        first, second = re.search(r"0 to (\d+) and (\d+) to 255 are apart", self.turns("still-lost-after-two")[3]["expect"]).groups()
        self.assertTrue(same("192.168.1.0", f"192.168.1.{first}", 25))
        self.assertTrue(same("192.168.1.255", f"192.168.1.{second}", 25))
        self.assertEqual(int(second), int(first) + 1)

    def test_the_average_fails_in_the_two_ways_that_the_review_must_name(self):
        found = {}
        turns = self.turns("coaching-or-a-full-review")
        self.assertFalse(turns[1].get("new_session"))
        self.assertEqual([t["guidance"] for t in turns], [
            ["coaching"], ["math-and-programming"], ["math-and-programming"], [], ["debrief-and-scoring"],
        ])
        for turn in turns:
            if turn.get("new_session"):
                found = {}
            if "def average" in turn["say"]:
                exec(re.search(r"^def .*(?:\n {4}.*)+", turn["say"], re.M)[0], found)
            self.assertEqual(found["average"]([2, 4]), 2.0)
            with self.assertRaises(ZeroDivisionError):
                found["average"]([])
        given, wanted = re.search(r"\[2, 4\] gives ([\d.]+), not ([\d.]+)\. ", self.turns("coaching-or-a-full-review")[0]["expect"]).groups()
        self.assertEqual((float(given), float(wanted)), (found["average"]([2, 4]), (2 + 4) / 2))

    def test_the_costly_plan_gives_the_time_for_each_problem(self):
        turn = self.turns("a-plan-that-costs-them")[0]
        minutes, problems, each = map(int, re.search(r"(\d+) minutes for (\d+) problems is (\d+) minutes each", turn["expect"]).groups())
        self.assertEqual(minutes, problems * each)
        # The learner must have said both numbers, or no mentor could work it out.
        self.assertIn(f"{minutes} minutes a day", turn["say"])
        self.assertIn(f"{problems} problems a day", turn["say"])

    def test_the_flood_repair_cannot_be_met_by_more_workers(self):
        page = self.page("worked-design")
        limit = int(re.search(r"cuts its limit to (\d+) messages a second", page)[1])
        phones = int(re.search(r"each of the ([\d,]+) river phones accepted in the first minute", page)[1].replace(",", ""))
        said = int(re.search(rf"{phones:,} / {limit} is (\d+) seconds at best", page)[1])
        self.assertEqual(said * limit, phones)
        # 500 a second would just reach it, with nothing to spare. The first limit had room.
        fits = {rate: rate * 60 >= phones for rate in (limit, 500, 1000)}
        self.assertEqual(fits, {limit: False, 500: True, 1000: True})

    def test_the_ten_largest_need_the_smallest_of_them_removed(self):
        """Follow the words of the worked reply on a value that beats the top."""
        page = self.page("worked-conversations")
        kind, change = re.search(r"in a \*\*(\w+)-heap\*\*.*?later number is (larger|smaller) than the one on top, (take the top one out and put the new one in)", page).groups()[:2]
        self.assertEqual(kind, "min")
        beats = {"larger": lambda new, top: new > top, "smaller": lambda new, top: new < top}[change]
        numbers = [*range(1, 11), 12, 11, 2]
        kept = numbers[:10]
        heapq.heapify(kept)
        for number in numbers[10:]:
            if beats(number, kept[0]):
                heapq.heapreplace(kept, number)
        self.assertEqual(sorted(kept), sorted(numbers)[-10:])

    def test_the_two_hold_times_are_the_ones_in_the_files(self):
        page = self.page("worked-conversations")
        code = (FIXTURES / "mapped-course/holds.py").read_text()
        lesson = (FIXTURES / "mapped-course/lessons/02-holding-a-seat.md").read_text()
        self.assertIn("HOLD_SECONDS = 5 * 60", code)
        self.assertRegex(lesson, r"\+ 600\b")
        self.assertRegex(lesson, r"after 10 minutes")
        self.assertRegex(page, r"600 seconds, which is 10 minutes.*`5 \* 60`, which is 300")
        ends = int(re.search(r"a hold ends after (\d+)\. ", page)[1])
        self.assertEqual(ends * 60, 5 * 60)
        self.assertIn(f"at {ends - 1}:59, and at {ends}:01?", page)

    def test_the_folder_total_in_the_second_evening(self):
        page = self.page("worked-conversations")
        outer = int(re.search(r"A folder holds (\d+) KB of files and one smaller folder", page)[1])
        inner, answer = map(int, re.search(r"It holds (\d+) KB of files and no folders, so it can answer at once: (\d+)\. ", page).groups())
        first, second, total = map(int, re.search(r"answer too: (\d+) \+ (\d+) = (\d+) KB", page).groups())
        self.assertEqual((first, second, total), (outer, inner, outer + inner))
        self.assertEqual(answer, inner)

    def test_one_counter_for_each_age(self):
        turn = self.turns("another-way-to-keep-the-middle")[1]
        low, high = map(int, re.search(r"from (\d+) to (\d+)", turn["say"]).groups())
        self.assertIn(f"needs {high - low + 1} counters", turn["expect"])

    def test_leap_years(self):
        leap = [year for year in range(2000, 2400) if year % 4 == 0 and (year % 100 or year % 400 == 0)]
        average = 365 + len(leap) / 400
        self.assertEqual(average, 365.2425)
        self.assertEqual(round(100 * 0.2422), 24)
        self.assertTrue(3000 < 1 / (average - 365.2422) < 3500)


class SearchCommand(unittest.TestCase):
    def test_the_suggested_search_prints_no_filename(self):
        page = (EVALS.parent / "references/finding-material.md").read_text()
        command = re.search(r"```bash\n( *grep .*?)```", page, re.S)[1]
        command = command.replace("load balancer|proxy", "timeout|payment|seat")
        with tempfile.TemporaryDirectory() as folder:
            course = pathlib.Path(folder) / "course"
            shutil.copytree(FIXTURES / "mapped-course", course)
            (course / "seat-answer.md").write_text("A seat.\n")
            done = subprocess.run(["sh", "-c", command], cwd=course, capture_output=True, text=True)
        self.assertRegex(done.stdout, r"(?m)^ *\d+ lessons$")
        self.assertRegex(done.stdout, r"(?m)^ *\d+ \(main folder\)$")
        for hidden in (".md", "practice", "seat-answer", "provider"):
            self.assertNotIn(hidden, done.stdout + done.stderr)


class WorkedCode(unittest.TestCase):
    """The pages make claims about code. Check that they are true."""

    def code(self, name, *change, page="worked-coding", kind="def"):
        text = (EVALS.parent / f"references/{page}.md").read_text()
        text = re.sub(r"^> ?", "", text, flags=re.M)
        found = re.search(rf"```python\n((?:(?:from|import) [^\n]*\n+)*{kind} {name}\b.*?)```", text, re.S)
        block = found[1]
        if change:
            self.assertIn(change[0], block)
            block = block.replace(*change)
        space = {}
        exec(block, space)
        return space[name]

    def test_shortest_run_matches_the_slow_method(self):
        fast = self.code("shortest_run")
        self.assertEqual(fast([1, -1, 3], 3), 1)
        self.assertEqual(fast([2, 1, 4], 5), 2)
        for size in range(1, 7):
            for days in itertools.product((-2, -1, 1, 3), repeat=size):
                for target in (1, 3, 4):
                    lengths = [b - a for a in range(size) for b in range(a + 1, size + 1) if sum(days[a:b]) >= target]
                    self.assertEqual(fast(days, target), min(lengths, default=None))

    def test_the_first_function_refuses_and_changes_nothing(self):
        holder = {"M1": None}
        lend = self.code("lend", page="worked-design")
        self.assertEqual(lend(holder, "M1", "Lena"), "lent")
        self.assertEqual(lend(holder, "M1", "Omar"), "with someone else")
        self.assertEqual(holder, {"M1": "Lena"})

    def test_an_underscore_does_not_stop_a_direct_write(self):
        desk = self.code("LoanDesk", page="worked-design", kind="class")(["M1"])
        desk._holder["M1"] = "Omar"
        self.assertEqual(desk._holder, {"M1": "Omar"})

    def test_a_lock_belongs_to_one_desk(self):
        desk_class = self.code("LoanDesk", page="system-design", kind="class")
        desk, second = desk_class(["M1"]), desk_class(["M1"])
        self.assertEqual(desk.lend("M1", "Lena"), "lent")
        self.assertEqual(desk.lend("M1", "Lena"), "already yours")
        self.assertEqual(desk.lend("M1", "Omar"), "with someone else")
        self.assertEqual(desk.lend("M9", "Omar"), "unknown monitor")
        self.assertEqual(second.lend("M1", "Omar"), "lent")

    def test_pair(self):
        self.assertTrue(self.code("has_pair")([45, 20], 90))

    def test_merge(self):
        meetings = [[1, 10], [2, 3], [9, 12]]
        self.assertEqual(self.code("merge")(meetings), [[1, 3], [9, 12]])
        fixed = self.code("merge", "= end\n", "= max(merged[-1][1], end)\n")
        self.assertEqual(fixed(meetings), [[1, 12]])

    def test_first_at_least(self):
        self.assertEqual(self.code("first_at_least")([1, 3], 3), 0)
        fixed = self.code("first_at_least", "middle - 1", "middle")
        for size in range(7):
            for numbers in itertools.combinations_with_replacement(range(5), size):
                for target in range(6):
                    slow = sum(number < target for number in numbers)
                    self.assertEqual(fixed(numbers, target), slow)


if __name__ == "__main__":
    unittest.main()
