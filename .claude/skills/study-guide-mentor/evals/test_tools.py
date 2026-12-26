"""Check the helper scripts on copies of the fixtures, the scenario
file, and the code and commands shown in the references.

Run it from any folder: python3 -B evals/test_tools.py
It writes only to a temporary folder, and removes it afterwards.
"""

import itertools
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

EVALS = pathlib.Path(__file__).resolve().parent
SCRIPTS = EVALS.parent / "scripts"
FIXTURES = EVALS / "fixtures"


def run(*command):
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


class QuestionMap(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder)

    def ask(self, page, show=""):
        code, out = run("awk", "-v", f"show={show}", "-f", SCRIPTS / "question_map.awk", page)
        # A crash also hides every answer, so it must not pass as a refusal.
        self.assertEqual(code == 1, out.startswith("UNSAFE: "), out)
        self.assertIn(code, (0, 1), out)
        return out

    def everything(self, page, later=True):
        """Return all text that any use of the script could show.

        Without "later", leave out the mode that releases a change on purpose.
        """
        count = len(page.read_text().splitlines())
        lines = range(1, count + 1)
        shows = ["", "opening"] + [f"{mode}{n}" for mode in ("", "drill:", "later:")[: 3 if later else 2] for n in lines]
        with ThreadPoolExecutor(8) as pool:
            return "\n".join(pool.map(lambda show: self.ask(page, show), shows))

    def page(self, text):
        path = self.folder / "page.md"
        path.write_text(text)
        return path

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
        change = next(number for number, kind in kinds.items() if kind == "later part")
        self.assertIn(f"[stopped before line {change}: later part]", opening)
        due = self.ask(page, f"later:{change}")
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
                self.assertIn("LATER", self.ask(page, f"later:{number}"))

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
        self.assertNotRegex(self.ask(closed), "Drill|ZEBRA")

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
        self.assert_incomplete()


class Scenarios(unittest.TestCase):
    def test_every_voice_quality_is_described_and_used(self):
        page = (EVALS.parent / "references/worked-conversations.md").read_text()
        section = page.split("## What good teaching sounds like")[1].split("\n## ")[0]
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
        self.assertLessEqual(len(data["first_set"]), 11)
        for item in data["scenarios"]:
            self.assertTrue(item["fixture"] is None or (FIXTURES / item["fixture"]).is_dir())
            for turn in item["turns"]:
                self.assertTrue(turn["say"] and turn["expect"])

    def test_a_note_is_asked_for_before_it_is_pasted(self):
        pasted = 0
        for item in json.loads((EVALS / "scenarios.json").read_text())["scenarios"]:
            for number, turn in enumerate(item["turns"]):
                if "<the mentor's note>" in turn["say"]:
                    pasted += 1
                    self.assertTrue(turn.get("new_session"), item["id"])
                    self.assertRegex(item["turns"][number - 1]["say"], r"(?i)\bnote\b", item["id"])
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

    def test_code_in_the_learners_lines_runs(self):
        code, holder = self.learner_code(), {}
        self.assertEqual(code["lend"](holder, "M1", "Lena"), "lent")
        self.assertEqual(code["lend"](holder, "M1", "Omar"), "taken")
        self.assertEqual(holder, {"M1": "Lena"})
        self.assertEqual(code["shortest"]([2, 1, 4], 5), 2)
        for size in range(1, 6):
            for days in itertools.product((-2, -1, 1, 3), repeat=size):
                for need in (1, 3, 4):
                    lengths = [b - a for a in range(size) for b in range(a + 1, size + 1) if sum(days[a:b]) >= need]
                    self.assertEqual(code["shortest"](days, need), min(lengths, default=None))


class Guidance(unittest.TestCase):
    """Rules that failed in live lessons must stay easy to meet in time."""

    def read(self, name):
        return (EVALS.parent / name).read_text()

    def test_the_safe_route_comes_before_any_other_section(self):
        first = self.read("SKILL.md").split("\n## ")[1]
        self.assertTrue(first.startswith("Before your first tool call"))
        link = "references/finding-material.md#read-without-spoiling-the-answer"
        self.assertIn(link, first)
        self.assertIn("never open, preview", first)
        self.assertIn("no longer blind", first)
        self.assertIn("Show me", first)
        self.assertIn("\n## Read without spoiling the answer\n", self.read("references/finding-material.md"))

    def test_no_page_lets_private_output_excuse_opening_the_file(self):
        for name in ("SKILL.md", "references/finding-material.md", "references/practice-and-mocks.md"):
            self.assertNotRegex(self.read(name), r"(?i)(tool|tools'|your) output is (known to be )?private|known to be private")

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
        head = (EVALS.parent / "SKILL.md").read_text().split("\n---\n")[0]
        self.description = " ".join(head.split("description: >-")[1].split())

    def test_the_description_fits_and_leads_with_explaining(self):
        self.assertLessEqual(len(self.description), 1024)
        text = self.description.lower()
        self.assertLess(text.index("explain"), 100)
        self.assertLess(text.index("explain"), text.index("mock"))

    def test_the_lists_are_clear(self):
        start, stay, first = (self.triggers[name] for name in ("should_start", "should_not_start", "first"))
        self.assertEqual(len(start + stay), len(set(start + stay)))
        self.assertLessEqual(set(first), set(start + stay))
        self.assertTrue(set(first) & set(stay))
        self.assertTrue(all(len(pair) == 2 for pair in self.triggers["near_pairs"]))
        # The prompt that failed in a real app is run first, and taught in full.
        scenarios = json.loads((EVALS / "scenarios.json").read_text())["scenarios"]
        self.assertIn(first[0], start)
        self.assertIn(first[0], [item["turns"][0]["say"] for item in scenarios])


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
        section = text.split("\n## A funny lesson on shortest paths\n")[1]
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
        rows = re.findall(r"^\| (.+?) \| (\d+) \| (locked|open) \|$", lesson, re.M)
        # The table shows the board after the second lock.
        shown = {place: int(time) for place, time, _ in rows}
        self.assertEqual(shown, boards[1])
        self.assertEqual([place for place, _, state in rows if state == "locked"], list(done)[:2])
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

        wrong, right = locked(fares, "Home")[0], cheapest(fares, "Home")
        self.assertEqual(self.locks(prose[2], fares), wrong)
        answers = re.search(r"answered (-?\d+), and the true cheapest is (-?\d+)", prose[2])
        place = min(wrong, key=lambda name: right[name][0] - wrong[name])
        self.assertEqual(tuple(map(int, answers.groups())), (wrong[place], right[place][0]))
        self.assertNotEqual(*answers.groups())
        pays = int(re.search(r"pays (\d+) instead", prose[2])[1])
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

    def test_the_opening_is_compact(self):
        opening = self.lesson.split("**Mentor:**")[1].split("**Learner:**")[0]
        self.assertLessEqual(len(re.findall(r"[\w']+", opening)), 220)

    def test_each_turn_asks_at_most_one_question(self):
        for turn in self.lesson.split("**Mentor:**")[1:]:
            self.assertLessEqual(turn.split("**Learner:**")[0].count("?"), 1)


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
