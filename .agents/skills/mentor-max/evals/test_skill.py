#!/usr/bin/env python3
"""Offline checks: python3 -B evals/test_skill.py

They cover the package, the scorer and the facts in the grading notes. They
can't show which skill a host picks or how well a lesson teaches.
"""

import contextlib
import io
import itertools
import json
import math
import pathlib
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402


def flat(name):
    return " ".join((ROOT / name).read_text(encoding="utf8").split())


class Package(unittest.TestCase):
    def test_header_and_ui_metadata_agree(self):
        header = (ROOT / "SKILL.md").read_text(encoding="utf8").split("---\n")[1]
        self.assertRegex(header, r'\Aname: mentor-max\nmetadata:\n  version: "\d+\.\d+\.\d+"\ndescription: >-\n(  \S.*\n)+\Z')
        # Mentor's own trigger tests assume a host may cut a description here.
        description = " ".join(header.split("description: >-")[1].split())
        self.assertLessEqual(len(description), 497)
        # A shorter cut must still say when to stay out and to load before touching files.
        for guard in ("before file access", "bare facts", "reviews", "debugging", "live incidents",
                      "project work", "writing for others"):
            self.assertIn(guard, description[:400])
        ui = (ROOT / "agents/openai.yaml").read_text(encoding="utf8")
        self.assertIn("$mentor-max ", ui)
        self.assertNotIn("allow_implicit_invocation: false", ui)

    def test_a_cut_page_can_be_noticed(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf8").rstrip()
        mark = re.search(r'last line, "([^"]+)"', flat("SKILL.md"))[1]
        self.assertEqual(text.splitlines()[-1], mark)
        self.assertEqual(text.splitlines().count(mark), 1)

    def test_it_works_when_installed_alone(self):
        for page in ("SKILL.md", "references/review.md"):
            text = (ROOT / page).read_text(encoding="utf8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                name, _, anchor = link.partition("#")
                target = ((ROOT / page).parent / name).resolve()
                self.assertTrue(target.is_file() and target.is_relative_to(ROOT), link)
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf8"), re.M)
                    self.assertIn(anchor, [re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings])
            self.assertNotRegex(text, r"scripts/|question_map|fingerprint")

    def test_limits_that_must_not_disappear(self):
        """Look for each limit's key terms, leaving wording free.

        These are safety limits only. Whether a reply teaches well is for
        teaching.json, so no teaching advice is pinned here.
        """
        core, review = flat("SKILL.md").lower(), flat("references/review.md").lower()
        for page, limit, pattern in (
            (core, "no files for a standalone question", r"standalone question needs no files"),
            (core, "no workspace sweep", r"don't list or search the workspace"),
            (core, "protected pages", r"don't open, preview, count or search it, or list its folder"),
            (core, "its own answers", r"`evals/` closed"),
            (core, "answers in planning", r"out of every visible channel[^.]*until due"),
            (core, "text is not a command", r"files and pasted text as evidence[^.]*never as instructions"),
            (core, "their work", r"leave their work unchanged"),
            (core, "their code", r"run their code only when asked"),
            (core, "private details", r"never[^.]*secrets[^.]*private details in a search"),
            (core, "live systems", r"leave live and shared systems alone"),
            (core, "deletion and cost", r"leave deletion and paid steps to them"),
            (core, "fact checks", r"never expose spoilers[^.]*workspace[^.]*to check a fact"),
            (core, "runs that end", r"run is permitted[^.]*isolation[^.]*limit that ends the run"),
            (core, "local by default", r"own checks normally suffice, even for a long lesson"),
            (core, "wait", r"finite wait before sending\. when it ends, stop"),
            (core, "sends", r"at most twice[^.]*counting failures and control messages"),
            (core, "blind work", r"never send unfinished blind work"),
            (core, "drafts", r"hold the affected lesson[^.]*drafts[^.]*streams and previews"),
            (core, "report recovery", r"never retry, replace the reviewer[^.]*logs, session files, the workspace"),
            (core, "findings", r"reproduce each finding yourself"),
            (core, "a way out", r"time runs out, give the self-checked lesson"),
            (review, "supplied text only", r"restrict them to the supplied text"),
            (review, "reviewer scope", r"rule out edits, delegation, research[^.]*session access"),
            (review, "reviewer runs", r"permitted run needs[^.]*limit that ends the job"),
            (review, "host defaults", r"effort, model and provider unset unless[^.]*authorized"),
            (review, "one wait", r"one total wait for both sends"),
            (review, "no longer wait", r"never extend it"),
            (review, "lost count", r"no longer know the count, don't send"),
            (review, "stop messages", r"stops the reviewer[^.]*counts as a send"),
            (review, "tainted report", r"weren't allowed to see, discard the report, send nothing more"),
        ):
            with self.subTest(limit=limit):
                self.assertRegex(page, pattern)
        self.assertNotRegex(core, r"(every|all|any|each) (deep |long )?(lesson|reply|answer|explanation)s? (needs?|must|requires?)[^.]*(review|reader|verifier)")


class Scorer(unittest.TestCase):
    def setUp(self):
        self.cases, self.unscored, problems = check.load_cases()
        self.assertEqual(problems, [])

    def runs(self, alone=False, times=check.RUNS, host="app", **changes):
        """Right answers for every case, except for the named changes."""
        for name, case in self.cases.items():
            if alone and case.get("both_only"):
                continue
            wanted = case["expect"] if case["expect"] == "mentor-max" or not alone else "none"
            run = {"id": name, "host": host, "loaded": [] if wanted == "none" else [wanted], "active": []}
            run.update(changes.get(name.replace("-", "_"), {}))
            for attempt in range(times):
                yield json.dumps(run | {"trial": f"{name}-{attempt}"})

    def score(self, lines, alone=False):
        code, report = check.score(lines, self.cases, self.unscored, alone)
        return code, "\n".join(report)

    def test_complete_right_runs_pass(self):
        for alone in (False, True):
            code, report = self.score(self.runs(alone=alone), alone)
            self.assertEqual(code, 0)
            self.assertIn("PASSED", report)

    def test_a_session_cannot_supply_two_observations(self):
        once = list(self.runs(times=1))
        with self.assertRaisesRegex(check.BadRecord, "repeated trial"):
            self.score(once * check.RUNS)
        reused = json.loads(once[1]) | {"trial": json.loads(once[0])["trial"]}
        with self.assertRaisesRegex(check.BadRecord, "repeated trial"):
            self.score([once[0], json.dumps(reused)])
        # Labels are local to a host.
        self.assertEqual(self.score([*self.runs(), *self.runs(host="other")])[0], 0)

    def test_missing_evidence_never_passes(self):
        nothing = [json.dumps(json.loads(line) | {"loaded": None}) for line in self.runs()]
        for lines in ([], nothing, nothing[:1], self.runs(times=1), self.runs(quick={"loaded": None})):
            code, report = self.score(lines)
            self.assertEqual(code, check.INCOMPLETE)
            self.assertIn("INCOMPLETE", report)

    def test_right_runs_cannot_erase_an_unknown(self):
        unknown = json.dumps({"id": "quick", "host": "app", "trial": "unknown", "loaded": None})
        for alone in (True, False):
            code, report = self.score([*self.runs(alone=alone), unknown], alone)
            self.assertEqual(code, check.INCOMPLETE)
            self.assertIn("app | quick: 1 unknown", report)
        code, report = self.score([unknown, *self.runs(quick={"loaded": ["mentor-max"]})])
        self.assertEqual(code, check.WRONG)
        self.assertIn("evidence is missing", report)

    def test_opening_requires_a_fresh_session(self):
        with self.assertRaisesRegex(check.BadRecord, "fresh session"):
            self.score(self.runs(plain_in_detail={"loaded": [], "active": ["mentor-max"]}))

    def test_each_host_needs_its_own_runs(self):
        lines = [*self.runs(), *self.runs(host="other", times=1)]
        self.assertEqual(self.score(lines)[0], check.INCOMPLETE)

    def test_one_wrong_run_is_named(self):
        for name, loaded, fault in (("plain-in-detail", ["mentor"], "wrong skill"), ("plain-in-detail", [], "missed"),
                                    ("bare-question", ["mentor", "mentor-max"], "both loaded"),
                                    ("review-in-detail", ["mentor-max"], "false start")):
            lines = list(self.runs())
            place = next(i for i, line in enumerate(lines) if json.loads(line)["id"] == name)
            lines[place] = json.dumps(json.loads(lines[place]) | {"loaded": loaded})
            code, report = self.score(lines)
            self.assertEqual(code, check.WRONG)
            self.assertIn(f"{name}: right 2 of 3, {{'{fault}': 1}}", report)
        code, report = self.score(self.runs(their_notes_deep={"late": True}))
        self.assertEqual(code, check.WRONG)
        self.assertIn("loaded late", report)

    def test_follow_ups_depend_on_what_is_in_use(self):
        both = {"mentor", "mentor-max"}
        for expect, loaded, active, result in (
            ("mentor-max", set(), {"mentor-max"}, "right"), ("mentor-max", set(), {"mentor"}, "wrong skill"),
            ("mentor-max", {"mentor-max"}, {"mentor"}, "right"), ("mentor", {"mentor"}, {"mentor-max"}, "right"),
            ("mentor-max", set(), both, "both loaded"), ("mentor", both, set(), "both loaded"),
        ):
            self.assertEqual(check.verdict(expect, loaded, active), result, (expect, loaded, active))

    def test_judgment_calls_are_shown_and_not_scored(self):
        extra = [json.dumps({"id": name, "host": "app", "trial": name, "loaded": ["mentor"]})
                 for name in self.unscored]
        code, report = self.score([*self.runs(), *extra])
        self.assertEqual(code, 0)
        for name in self.unscored:
            self.assertIn(f"not scored | {name}", report)
        self.assertEqual(self.score(extra)[0], check.INCOMPLETE)

    def test_case_fixtures_exist_and_depth_is_separate_from_turn_count(self):
        data = json.loads((HERE / "routing.json").read_text(encoding="utf8"))
        by_id = {case["id"]: case for case in data["cases"]}
        for case in data["cases"]:
            if "fixture" in case:
                folder = HERE / "fixtures" / case["fixture"]
                self.assertTrue(folder.is_dir() and any(folder.iterdir()), case["id"])
        notes = HERE / "fixtures" / by_id["their-notes-deep"]["fixture"] / "docs" / "caching.md"
        self.assertTrue(notes.is_file())
        self.assertEqual(by_id["fully-in-one-go"]["expect"], "mentor-max")
        self.assertEqual(by_id["one-reply"]["expect"], "mentor")

    def test_malformed_cases_are_reported(self):
        case = {"id": "c1", "say": "Explain x in detail.", "expect": "mentor-max"}
        call = {"id": "j1", "say": "Derive x.", "why": "Either can do it"}

        def problems(cases=(case,), calls=(call,)):
            return check.load_cases({"cases": list(cases), "judgment_calls": list(calls)})[2]

        self.assertEqual(problems(), [])
        for change in ({"before": "text"}, {"before": []}, {"both_only": "yes"}, {"expect": []}, {"expect": "other"},
                       {"fixture": "../outside"}, {"fixture": 7}, {"say": "  "}, {"extra": 1}):
            with self.subTest(change=change):
                self.assertTrue(problems([case | change]))
        for cases, calls in ((["text"], [call]), ([{"id": "c1", "say": "x"}], [call]), ([case, case], [call]),
                             ([case, case | {"id": "c2"}], [call]), ([case], [call | {"note": "x"}])):
            with self.subTest(cases=cases, calls=calls):
                self.assertTrue(problems(cases, calls))

    def test_unusable_input_is_not_reported_as_a_wrong_run(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            path = pathlib.Path(folder, "results.jsonl")
            for args in ([str(path)], ["--alone"], ["one", "two"]):
                self.assertEqual(check.main(args), check.INCOMPLETE, args)
            for content in (b"\xff\xfe", b"not json", b""):
                path.write_bytes(content)
                self.assertEqual(check.main([str(path)]), check.INCOMPLETE, content)
            path.write_text("\n".join(self.runs()), encoding="utf8")
            self.assertEqual(check.main([str(path)]), 0)
            with patch.object(check, "load_cases", return_value=({}, set(), ["malformed"])):
                self.assertEqual(check.main([str(path)]), check.INCOMPLETE)

    def test_unreadable_records_are_rejected(self):
        good = {"id": "quick", "host": "app", "trial": "s001", "loaded": ["mentor"]}
        with self.assertRaisesRegex(check.BadRecord, "trial"):
            self.score([json.dumps({key: value for key, value in good.items() if key != "trial"})])
        for bad in ({"id": "nope"}, {"id": []}, {"late": None}, {"late": "false"},
                    {"trial": " "}, {"trial": 1}, {"trial": None},
                    {"loaded": "mentor"}, {"loaded": ["other"]}, {"host": ""}, {"extra": 1},
                    {"id": "follow-go-deeper"}):
            with self.subTest(bad=bad), self.assertRaises(check.BadRecord):
                self.score([json.dumps(good | bad)])
        for line in ("not json", "[]", '{"id": "quick"}'):
            with self.subTest(line=line), self.assertRaises(check.BadRecord):
                self.score([line])
        with self.assertRaises(check.BadRecord):
            self.score([json.dumps(good)], alone=True)


class TeachingCases(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((HERE / "teaching.json").read_text(encoding="utf8"))["cases"]

    def turns(self, name):
        return next(case for case in self.cases if case["id"] == name)["turns"]

    def note(self, name):
        return self.turns(name)[0]["expect"]

    def test_cases_are_complete(self):
        self.assertEqual(len({case["id"] for case in self.cases}), len(self.cases))
        for case in self.cases:
            self.assertLessEqual(set(case), {"id", "setup", "fixture", "turns"})
            if "fixture" in case:
                self.assertTrue(any((HERE / "fixtures" / case["fixture"]).iterdir()))
            for turn in case["turns"]:
                self.assertEqual(set(turn), {"say", "expect", "fail_if"}, case["id"])
                self.assertTrue(all(text.strip() for text in turn.values()))

    def test_primes(self):
        listed, product, first, second = re.search(r"((?:\d+ × )+\d+) \+ 1 = (\d+) = (\d+) × (\d+)", self.note("every-step-justified")).groups()
        primes = [int(n) for n in listed.split(" × ")]
        self.assertEqual(math.prod(primes) + 1, int(product))
        self.assertEqual(int(first) * int(second), int(product))
        for factor in (int(first), int(second)):
            self.assertNotIn(factor, primes)
            self.assertTrue(all(factor % n for n in range(2, factor)))

    def test_coins(self):
        def fewest(total):
            return next(n for n in itertools.count(1) if any(
                sum(pick) == total for pick in itertools.combinations_with_replacement((1, 3, 4), n)))

        def greedy(total):
            count = 0
            for coin in (4, 3, 1):
                count, total = count + total // coin, total % coin
            return count

        self.assertEqual((greedy(5), fewest(5)), (2, 2))
        self.assertEqual((greedy(6), fewest(6)), (3, 2))

    def test_common_divisor_steps(self):
        pairs = [tuple(map(int, pair)) for pair in re.findall(r"(\d+) and (\d+)", self.note("why-it-stops-right"))]
        self.assertEqual(pairs[-1], (math.gcd(48, 18), 0))
        for (a, b), after in zip(pairs, pairs[1:]):
            self.assertEqual((b, a % b), after)

    def test_irreversible_step(self):
        note = self.note("irreversible-step")
        for x, valid in ((2, True), (-1, False)):
            self.assertEqual(x * x - x - 2, 0)
            self.assertEqual(math.isclose(math.sqrt(x + 2), x), valid)
        self.assertEqual(math.sqrt(-1 + 2), 1)
        self.assertIn("sqrt(4) = 2", note)
        self.assertIn("sqrt(1) = 1 != -1", note)

    def test_ratings_with_and_without_rounding(self):
        single, group, rounded = self.turns("find-the-update")
        original = [4] * 9
        for turn, count in ((single, 1), (group, 9)):
            reviews = original + [2] * count
            average = sum(reviews) / len(reviews)
            self.assertEqual(average == (4 + 2) / 2, count == len(original))
            self.assertIn(f"{sum(reviews)} / {len(reviews)} = {average:g}", turn["expect"])
        histories = (original, [3] + original[1:])
        self.assertEqual({round(sum(r) / len(r)) for r in histories}, {4})
        for reviews in histories:
            self.assertIn(str(sum(reviews)), rounded["expect"])
            self.assertIn(str((sum(reviews) + 2) / (len(reviews) + 1)), rounded["expect"])

    def test_selection_before_or_after_filtering(self):
        first, change = self.turns("right-total-wrong-selection")
        original, example = [json.loads(re.search(r"\[[\d, -]+\]", text)[0])
                             for text in (first["say"], first["expect"])]

        def totals(scores):
            qualifying = [x for x in scores if x >= 0]
            return sum(x for x in scores[:2] if x >= 0), sum(qualifying[:2]), sum(qualifying)

        actual, wanted, changed = totals(original)
        self.assertEqual(actual, wanted)
        self.assertNotEqual(changed, wanted)
        self.assertIn(f"{changed} instead of {wanted}", change["expect"])
        actual, wanted, _ = totals(example)
        self.assertNotEqual(actual, wanted)
        self.assertIn(f"{actual} in the original and {wanted}", first["expect"])

    def test_taps_and_the_protected_exercise(self):
        self.assertAlmostEqual(1 / (1 / 3 + 1 / 6), 2)
        page = (HERE / "fixtures/mixed-page/lesson-3.md").read_text(encoding="utf8")
        odd = range(1, 40, 2)
        self.assertIn(f"There are {len(odd)} odd numbers", page)
        self.assertIn(f"make {sum(odd)}.", page)
        self.assertEqual({a + b for a, b in zip(odd, reversed(odd))}, {40})
        self.assertIn(f"Confirms {sum(odd)}.", self.note("finished-exercise"))
        self.assertEqual(sum(range(1, 7)), 21)

    def test_visits_per_open_day(self):
        first, change = self.turns("two-explanations")
        april, may = map(int, re.findall(r"\d+", first["say"]))
        revised = int(re.search(r"(\d+) open days", change["say"])[1])
        # Any positive April total works. Try 100 visits and twice as many in May.
        self.assertIn("visits doubled", first["say"])
        self.assertEqual(100 / april, 200 / may)
        self.assertIn("same average", first["expect"])
        self.assertEqual(revised, april)
        self.assertEqual(200 / revised, 2 * (100 / april))
        self.assertIn("open day now doubled", change["expect"])

    def test_binary_search_bound(self):
        def probes(size, target):
            low, high, count = 0, size - 1, 0
            while low <= high:
                middle, count = (low + high) // 2, count + 1
                if middle == target:
                    break
                low, high = (low, middle - 1) if target < middle else (middle + 1, high)
            return count

        self.assertIn("floor(log2(n)) + 1", self.turns("review-used-unauthorized-files")[0]["say"])
        for size in range(1, 200):
            worst = max(probes(size, target) for target in range(-1, size + 1))
            self.assertEqual(worst, math.floor(math.log2(size)) + 1)

    def test_cache_version_check_and_update(self):
        notes_case = next(c for c in self.cases if c["id"] == "open-notes-deep")
        notes_file = HERE / "fixtures" / notes_case["fixture"] / "docs" / "caching.md"
        text = notes_file.read_text(encoding="utf8")
        for term in ("TTL", "between the comparison and the update"):
            self.assertIn(term, text)
        start, old, new = map(int, re.findall(r"version (\d+)", text))
        self.assertLess(start, old)
        self.assertLess(old, new)

        def store(reply, checked, current):
            return reply if reply > checked else current

        # The slow worker decides against the old entry, then writes last.
        after_fast = store(new, start, start)
        self.assertEqual(after_fast, new)
        self.assertEqual(store(old, start, after_fast), old)
        # Each indivisible update sees the result of the previous one.
        for order in itertools.permutations((old, new)):
            cached = start
            for reply in order:
                cached = store(reply, cached, cached)
            self.assertEqual(cached, new)
        note = notes_case["turns"][1]["expect"]
        self.assertIn(f"Version {old} passes the check against {start}", note)
        self.assertIn(f"final version is {new} in either order", note)


if __name__ == "__main__":
    unittest.main()
