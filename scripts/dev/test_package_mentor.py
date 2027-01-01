#!/usr/bin/env python3
"""Check what each Mentor package holds: python3 scripts/dev/test_package_mentor.py

It unpacks the built ZIPs into a temporary folder and runs both packaged
helpers on a small course. It installs nothing and changes no package.
"""

import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
LESSON = """# Queues

A queue holds work until a worker is free.

## Check yourself

What happens when every worker is busy?

<details>
<summary>Compare your answer</summary>

SECRET

</details>
"""


def load_packager():
    spec = importlib.util.spec_from_file_location("package_mentor", ROOT / "scripts/dev/package-mentor.py")
    module = importlib.util.module_from_spec(spec)
    previous, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


packager = load_packager()


class Packages(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        self.lesson = self.folder / "lesson.md"
        self.lesson.write_text(LESSON)
        (self.folder / "README.md").write_text("# Course\n\n[Queues](lesson.md)\n\n[The drill](drill.md)\n")

    def unpack(self, name):
        target = self.folder / name
        with zipfile.ZipFile(ROOT / "dist" / f"{name}.zip") as bundle:
            bundle.extractall(target)
        skill, = target.rglob("SKILL.md")
        return skill.parent

    def run_helper(self, skill, name, *args):
        done = subprocess.run([sys.executable, "-I", "-B", skill / "scripts" / name, *args],
                              capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("SECRET", done.stdout)
        return done.stdout

    def use_helpers(self, skill):
        self.assertEqual({p.relative_to(skill).as_posix() for p in (skill / "scripts").iterdir()}, packager.HELPERS["mentor"])
        route = self.run_helper(skill, "question_map.py", "-v", "show=route", self.folder / "README.md")
        self.assertEqual(route.splitlines()[0], "lesson.md (Queues)")
        self.assertNotIn("drill", route)
        self.assertIn("A queue holds work", self.run_helper(skill, "question_map.py", "-v", "show=study", self.lesson))
        course = self.folder / "course"
        course.mkdir(exist_ok=True)
        page = course / "page.md"
        page.write_text(LESSON)
        scoring = course / "scoring.md"
        scoring.write_text("# Scoring\n\nOne point.\n")
        check = ("fingerprint.py", "--scoring", scoring, course, page)
        first = self.run_helper(skill, *check)
        self.assertEqual(self.run_helper(skill, *check), first)
        page.write_text(LESSON.replace("free", "ready"))
        self.assertNotEqual(self.run_helper(skill, *check), first)

    def test_both_helpers_work_from_every_edition_that_has_them(self):
        self.use_helpers(ROOT / "plugins/mentor/skills/mentor")
        for name in ("mentor-claude", "mentor-antigravity"):
            with self.subTest(name):
                self.use_helpers(self.unpack(name))

    def test_a_missing_or_extra_helper_stops_the_build(self):
        folders = {"references": ".md", "examples": ".md", "scripts": ".py"}
        for change in ("fingerprint.py", "question_map.py", "extra"):
            with self.subTest(change):
                source = self.folder / change.replace(".", "-")
                shutil.copytree(ROOT / ".agents/skills/mentor", source)
                if change == "extra":
                    (source / "scripts/extra.py").write_text("")
                else:
                    (source / "scripts" / change).unlink()
                files = packager.source_files(source, folders)
                with self.assertRaisesRegex(ValueError, "must ship"):
                    packager.packages(files, "mentor", ROOT / "plugins/mentor")

    def test_markdown_only_editions_say_what_to_do(self):
        for name in ("mentor-chatgpt", "mentor-gemini"):
            with self.subTest(name):
                skill = self.unpack(name)
                self.assertFalse((skill / "scripts").exists())
                self.assertIn(packager.NO_HELPERS, (skill / "SKILL.md").read_text(encoding="utf-8"))

    def test_mentor_max_needs_no_helper_of_its_own(self):
        for platform in ("claude", "antigravity", "chatgpt", "gemini"):
            with self.subTest(platform):
                skill = self.unpack(f"mentor-max-{platform}")
                self.assertEqual({p.relative_to(skill).as_posix() for p in skill.rglob("*") if p.is_file()},
                                 {"SKILL.md", "references/review.md", "references/why-x-exists.md",
                                  "references/why-ndc.md", "examples/one-request.md",
                                  "examples/one-way-to-teach.md", "examples/two-walls.md"})

    def test_all_four_samples_ship_with_each_skill(self):
        source = ROOT / ".agents/skills/mentor/examples"
        for skill in ("mentor", "mentor-max"):
            for platform in ("claude", "antigravity", "chatgpt", "gemini"):
                with self.subTest(skill=skill, platform=platform):
                    root = self.unpack(f"{skill}-{platform}")
                    for name in ("why-ndc.md", "one-request.md", "one-way-to-teach.md", "two-walls.md"):
                        folder = "references" if skill == "mentor-max" and name == "why-ndc.md" else "examples"
                        self.assertEqual((root / folder / name).read_bytes(), (source / name).read_bytes())

    def test_why_x_exists_ships_in_both_skills_on_every_platform(self):
        lane = "references/why-x-exists.md"
        expected = (ROOT / ".agents/skills/mentor" / lane).read_bytes()
        for skill in ("mentor", "mentor-max"):
            for platform in ("claude", "antigravity", "chatgpt", "gemini"):
                with self.subTest(skill=skill, platform=platform):
                    self.assertEqual((self.unpack(f"{skill}-{platform}") / lane).read_bytes(), expected)

    def test_a_page_cannot_name_a_missing_helper_in_silence(self):
        page, helper = b"Run `scripts/question_map.py` first.", "scripts/question_map.py"
        with self.assertRaisesRegex(ValueError, "question_map"):
            packager.check_helpers({"SKILL.md": page}, "Test", ())
        packager.check_helpers({"SKILL.md": page, helper: b""}, "Test", {helper})
        packager.check_helpers({"SKILL.md": page + packager.NO_HELPERS.encode() + b", ask."}, "Test", ())

    def test_versions_and_copies_agree(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        listed = {plugin["name"]: plugin["version"] for plugin in market["plugins"]}
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for skill, title in (("mentor", "Mentor"), ("mentor-max", "Mentor Max")):
            source = ROOT / ".agents/skills" / skill
            version = re.search(r'^  version: "([^"]+)"$', (source / "SKILL.md").read_text(encoding="utf-8"), re.M)[1]
            self.assertEqual(listed[skill], version)
            self.assertIn(f"[{title} v{version}]", readme)
            self.assertIn(version, (ROOT / "plugins" / skill / "README.md").read_text(encoding="utf-8"))
            files = {p.relative_to(source): p.read_bytes() for p in source.rglob("*") if p.is_file()}
            for runtime in (".claude", ".codex"):
                copy = ROOT / runtime / "skills" / skill
                self.assertEqual({p.relative_to(copy): p.read_bytes() for p in copy.rglob("*") if p.is_file()}, files)


if __name__ == "__main__":
    unittest.main()
