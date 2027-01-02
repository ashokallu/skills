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
from fractions import Fraction
from unittest.mock import patch

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402


def flat(name):
    return " ".join((ROOT / name).read_text(encoding="utf8").split())


def numbers(text):
    """Every printed number in order, so a check needn't care how a note is worded."""
    return [float(n) for n in re.findall(r"(?:(?<!\S)-)?\d+(?:\.\d+)?", text)]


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

    def test_why_x_exists_route(self):
        route = flat("SKILL.md").split("](references/why-x-exists.md)", 1)[1].split(".", 1)[0]
        for trigger in ("life before", "without X", "why it was created", "why it caught on",
                        "benefits and costs", "whether we need it today"):
            self.assertIn(trigger, route)

    def test_it_works_when_installed_alone(self):
        self.assertIn("](references/why-x-exists.md)", flat("SKILL.md"))
        core = flat("SKILL.md")
        guard = core.index("closed for hints, blind work and unaided discovery")
        route = core.index("Before drafting a substantive lesson, read one sample if it fits")
        self.assertLess(guard, core.index("](references/why-x-exists.md)"))
        self.assertLess(core.index("](references/why-x-exists.md)"), route)
        for path in ("examples/why-langgraph.md", "examples/one-way-to-teach.md",
                     "examples/one-request.md", "examples/two-walls.md"):
            self.assertGreater(core.index(f"]({path})"), route)
        self.assertIn("quick answers", core[route:])
        self.assertIn("never a template", core[route:])
        self.assertNotIn("only if requested now", core[route:])
        for page in ("SKILL.md", "references/review.md", "references/why-x-exists.md"):
            text = (ROOT / page).read_text(encoding="utf8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if page == "references/why-x-exists.md" and link.startswith("https://"):
                    continue
                name, _, anchor = link.partition("#")
                target = (ROOT / page).parent / name if name else ROOT / page
                target = target.resolve()
                self.assertTrue(target.is_file() and target.is_relative_to(ROOT), link)
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf8"), re.M)
                    self.assertIn(anchor, [re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings])
            self.assertNotRegex(text, r"scripts/|question_map|fingerprint")

    def test_standalone_depth_and_conditional_handoff(self):
        core = flat("SKILL.md")
        before_guides = core.split("](references/why-x-exists.md)", 1)[0]
        self.assertIn("For a deep explanation, use this skill alone", before_guides)
        self.assertNotIn("load the installed `mentor` skill before opening anything else", core)
        self.assertRegex(before_guides, r"Load `mentor` only for .*activities it leads.*attempt.*material")
        self.assertIn("before touching protected material", before_guides)
        self.assertIn("even a paused one", before_guides)

    def test_limits_that_must_not_disappear(self):
        """Look for each limit's key terms, leaving wording free.

        These are safety limits only. Whether a reply teaches well is for
        teaching.json, so no teaching advice is pinned here.
        """
        core, review = flat("SKILL.md").lower(), flat("references/review.md").lower()
        for page, limit, pattern in (
            (core, "no project files for a standalone question", r"standalone question needs no project files"),
            (core, "no workspace sweep", r"don't list or search the workspace"),
            (core, "one companion read", r"reuse it if in view"),
            (core, "works without mentor", r"if unavailable, follow the safeguards"),
            (core, "no hunt for mentor", r"never search the workspace or disk for it"),
            (core, "the stricter protection", r"differ on what must stay unseen, follow the stricter"),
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
            (core, "own checks before a review", r"finish the passage and your own checks before any review"),
            (core, "a named doubt", r"name the[^.]* claim still in doubt[^.]*what you tried"),
            (core, "the review page first", r"first read \[review\]\(references/review\.md\)[^.]*resume"),
            (core, "the passage, not claims", r"send the passage[^.]*not a[^.]*list of claims"),
            (core, "no run per number", r"don't ask for[^.]*a run for every number"),
            (core, "supplied text only", r"restrict the reviewer to that text"),
            (core, "one wait", r"one total wait before sending"),
            (core, "whose patience", r"how long this learner[^.]*not[^.]*reviewer"),
            (core, "all time counts", r"all time from the first send[^.]*both sends[^.]*timeouts[^.]*your own work"),
            (core, "only what is left", r"each wait only what's left"),
            (core, "stopping", r"spent, stop\.[^.]*don't[^.]*add time"),
            (core, "sends", r"at most twice[^.]*counting failures and control messages"),
            (core, "blind work", r"never send unfinished blind work"),
            (core, "drafts", r"hold the affected lesson[^.]*drafts[^.]*streams and previews"),
            (core, "report recovery", r"never retry, replace the reviewer[^.]*logs, session files, the workspace"),
            (core, "findings", r"reproduce each finding yourself"),
            (core, "an open doubt is shown", r"mark any unsettled claim where it appears"),
            (core, "a way out", r"run out of time, give the self-checked lesson"),
            (review, "supplied text only", r"restrict them to the supplied text"),
            (review, "reviewer scope", r"rule out edits, delegation, research[^.]*session access"),
            (review, "reviewer runs", r"permitted run needs[^.]*limit that ends the job"),
            (review, "host defaults", r"effort, model and provider unset unless[^.]*authorized"),
            (review, "calls that can't be bounded", r"can't limit how long a call blocks[^.]*the send itself, don't send"),
            (review, "with a clock", r"what's left before each wait, status check or second send"),
            (review, "without a clock", r"at most two short waits across both sends"),
            (review, "early returns", r"returns early still counts"),
            (review, "waiting between turns", r"ending your turn to wait is a wait too"),
            (review, "no untimed checks", r"don't add status checks"),
            (review, "lost time", r"lost track of what's left, don't send or wait again"),
            (review, "time away", r"time away counts"),
            (review, "lost count", r"no longer know the send count, don't send"),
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

    def score(self, lines, alone=False, companion=False):
        code, report = check.score(lines, self.cases, self.unscored, alone, companion)
        return code, "\n".join(report)

    def companion_runs(self, **changes):
        """Right answers when mentor-max leads and then reads mentor."""
        led = {"loaded": ["mentor-max", "mentor"], "steps": [["mentor-max"], ["mentor"]]}
        deep = {name.replace("-", "_"): led for name, case in self.cases.items() if case["expect"] == "mentor-max"}
        return self.runs(**deep | changes)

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

    def test_a_companion_read_is_right_only_when_it_is_expected(self):
        code, report = self.score(self.companion_runs(), companion=True)
        self.assertEqual(code, 0, report)
        # Without the flag the same runs are still two skills answering one prompt.
        code, report = self.score(self.companion_runs())
        self.assertEqual(code, check.WRONG)
        self.assertIn("both loaded", report)

    def test_companion_faults_are_named(self):
        both = ["mentor-max", "mentor"]
        for name, change, fault in (
            ("plain-in-detail", {"steps": [["mentor"], ["mentor-max"]]}, "both loaded"),
            ("plain-in-detail", {"steps": [both]}, "both loaded"),
            ("plain-in-detail", {"steps": [["mentor-max"], ["mentor"], ["mentor"]]}, "repeated load"),
            ("plain-in-detail", {"steps": [["mentor-max"], both]}, "repeated load"),
            ("plain-in-detail", {"steps": [["mentor-max"], ["mentor"], ["mentor-max"]]}, "repeated load"),
            ("plain-in-detail", {"loaded": ["mentor-max"], "steps": [["mentor-max"]]}, "companion missing"),
            ("plain-in-detail", {"loaded": ["mentor"], "steps": [["mentor"]]}, "wrong skill"),
            ("plain-in-detail", {"late": True}, "loaded late"),
            # An ordinary question must not pull in mentor-max, whatever the order.
            ("bare-question", {"loaded": both, "steps": [["mentor"], ["mentor-max"]]}, "both loaded"),
            ("bare-question", {"loaded": both, "steps": [["mentor-max"], ["mentor"]]}, "both loaded"),
            ("review-in-detail", {"loaded": both, "steps": [["mentor-max"], ["mentor"]]}, "false start"),
        ):
            with self.subTest(name=name, change=change):
                lines = list(self.companion_runs())
                place = next(i for i, line in enumerate(lines) if json.loads(line)["id"] == name)
                lines[place] = json.dumps(json.loads(lines[place]) | change)
                code, report = self.score(lines, companion=True)
                self.assertEqual(code, check.WRONG)
                self.assertIn(f"{name}: right 2 of 3, {{'{fault}': 1}}", report)

    def test_companion_order_must_be_shown(self):
        unordered = {"loaded": ["mentor-max", "mentor"]}
        code, report = self.score(self.companion_runs(plain_in_detail=unordered), companion=True)
        self.assertEqual(code, check.INCOMPLETE)
        self.assertIn("plain-in-detail: 3 unknown", report)
        for steps in ("mentor", [], [[]], [["mentor-max"]], [["mentor-max"], ["other"]], [["mentor-max"], "mentor"]):
            with self.subTest(steps=steps), self.assertRaises(check.BadRecord):
                self.score(self.companion_runs(plain_in_detail=unordered | {"steps": steps}), companion=True)

    def test_companion_follow_ups_reuse_what_is_in_view(self):
        leads, mentor, both = {"mentor-max"}, {"mentor"}, {"mentor-max", "mentor"}
        for loaded, active, steps, result in (
            (set(), both, None, "right"), (leads, mentor, None, "right"), (mentor, leads, None, "right"),
            (leads, mentor, [["mentor-max"]], "right"), (both, set(), [["mentor-max"], ["mentor"]], "right"),
            (both, mentor, [["mentor-max"], ["mentor"]], "repeated load"),
            (mentor, both, None, "repeated load"),
            (leads, mentor, [["mentor-max"], ["mentor-max"]], "repeated load"),
            (set(), leads, None, "companion missing"), (set(), mentor, None, "wrong skill"),
        ):
            self.assertEqual(check.companion_verdict(loaded, active, steps), result, (loaded, active))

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
            for args in ([str(path)], ["--alone"], ["--companion"], ["one", "two"],
                         [str(path), "--alone", "--companion"]):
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
    """Take inputs from the learner's prompt and check the note's worked steps against them."""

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
                for page in re.findall(r"[\w/-]+\.md", turn["say"]):
                    self.assertTrue((HERE / "fixtures" / case["fixture"] / page).is_file(), page)

    def test_tenth_in_binary(self):
        first = self.turns("one-page-only")[0]
        base, factor, top, bottom = map(int, re.search(r"power of (\d+).*?factor of (\d+).*?(\d+)/(\d+)", first["expect"]).groups())
        self.assertEqual(Fraction(re.search(r"store ([\d.]+)", first["say"])[1]), Fraction(top, bottom))
        self.assertEqual((base, Fraction(top, bottom).denominator, math.gcd(base, factor)), (2, base * factor, 1))

    def test_primes(self):
        note = self.note("every-step-justified")
        listed, extra, product, first, second = re.search(r"((?:\d+ × )+\d+) \+ (\d+) = (\d+) = (\d+) × (\d+)", note).groups()
        primes = [int(n) for n in listed.split(" × ")]
        self.assertEqual(re.search(r"adding (\d+)", note)[1], extra)
        self.assertEqual(math.prod(primes) + int(extra), int(product))
        self.assertEqual(int(first) * int(second), int(product))
        for factor in (int(first), int(second)):
            self.assertNotIn(factor, primes)
            self.assertTrue(all(factor % n for n in range(2, factor)))

    def test_coins(self):
        first = self.turns("it-worked-once")[0]
        *coins, worked = map(int, numbers(first["say"]))

        def fewest(total):
            return next(n for n in itertools.count(1) if any(
                sum(pick) == total for pick in itertools.combinations_with_replacement(coins, n)))

        def greedy(total):
            count = 0
            for coin in sorted(coins, reverse=True):
                count, total = count + total // coin, total % coin
            return count

        picks = [[int(coin) for coin in sums.split(" + ")] for sums in re.findall(r"\d(?: \+ \d)+", first["expect"])]
        named, failing = map(int, re.findall(r"[Ff]or (\d+)", first["expect"]))
        self.assertEqual(named, worked)
        self.assertTrue(all(coin in coins for pick in picks for coin in pick))
        self.assertEqual([(sum(pick), len(pick)) for pick in picks],
                         [(worked, fewest(worked)), (failing, greedy(failing)), (failing, fewest(failing))])
        self.assertEqual(greedy(worked), fewest(worked))
        self.assertGreater(greedy(failing), fewest(failing))
        self.assertEqual(numbers(first["fail_if"]), [worked])

    def test_common_divisor_steps(self):
        first = self.turns("why-it-stops-right")[0]
        start = tuple(map(int, numbers(first["say"])))
        pairs = [tuple(map(int, pair)) for pair in re.findall(r"(\d+) and (\d+)", first["expect"])]
        self.assertEqual((pairs[0], pairs[-1]), (start, (math.gcd(*start), 0)))
        for (a, b), after in zip(pairs, pairs[1:]):
            self.assertEqual((b, a % b), after)
        self.assertEqual(int(re.search(r"why (\d+)", first["expect"])[1]), math.gcd(*start))

    def test_irreversible_step(self):
        first = self.turns("irreversible-step")[0]
        said, note = first["say"], first["expect"]
        inside, = {int(n) for n in re.findall(r"sqrt\(x \+ (\d+)\)", said + note)}
        self.assertEqual(set(re.findall(r"\^(\d+)", said + note)), {"2"})
        constant, right, good, bad, rejected = map(int, re.search(
            r"- x - (\d+) = (\d+), and got x = (-?\d+) or x = (-?\d+)\..*?why (-?\d+) fails", said).groups())
        self.assertEqual((constant, right, rejected), (inside, 0, bad))
        for x in (good, bad):
            self.assertEqual(x * x - x - constant, 0)
        shown = [(int(x), int(under), int(root), end) for x, under, root, end in
                 re.findall(r"x = (-?\d+), sqrt\((\d+)\) = (\d+) (holds|!= -?\d+)", note)]
        self.assertEqual(shown, [(x, x + inside, math.isqrt(x + inside), "holds" if x == good else f"!= {x}") for x in (good, bad)])
        self.assertEqual((math.isqrt(good + inside), math.isqrt(bad + inside)), (good, -bad))
        self.assertEqual(re.search(r"x >= (\d+)", note)[1], "0")
        self.assertIn(f"Accepts x = {bad}", first["fail_if"])
        self.assertIn(f"sqrt({bad + inside}) = {bad}", first["fail_if"])

    def test_ratings_with_and_without_rounding(self):
        single, group, rounded = self.turns("find-the-update")
        old, count, new, *guess = map(int, numbers(single["say"]))
        self.assertEqual(guess, [old, new, (old + new) / 2])
        self.assertEqual(numbers(group["say"]), [count, count, new])
        self.assertEqual(numbers(rounded["say"]), [new, old])
        stars = old * count
        self.assertIn(f"{count} × {old} = {stars}", single["expect"])
        for turn, more in ((single, 1), (group, count)):
            total, size = stars + new * more, count + more
            self.assertIn(f"{total} / {size} = {total / size:g}", turn["expect"])
        self.assertEqual((stars + new * count) / (2 * count), (old + new) / 2)
        histories = [stars - 1, stars]
        self.assertEqual({round(total / count) for total in histories}, {old})
        self.assertEqual(numbers(rounded["expect"]), [*histories, count, old, new, *((total + new) / (count + 1) for total in histories)])

    def test_selection_before_or_after_filtering(self):
        first, change = self.turns("right-total-wrong-selection")
        limit = int(re.search(r"scores\[:(\d+)\]", first["say"])[1])
        self.assertEqual(limit, 2)  # The prompt says "first two".
        self.assertEqual(set(re.findall(r"x >= (\d+)", first["say"] + change["say"])), {"0"})
        original, example = [json.loads(re.search(r"\[[\d, -]+\]", text)[0])
                             for text in (first["say"], first["expect"])]

        def totals(scores):
            qualifying = [x for x in scores if x >= 0]
            return sum(x for x in scores[:limit] if x >= 0), sum(qualifying[:limit]), sum(qualifying)

        actual, wanted, changed = totals(original)
        self.assertEqual((actual, f"I got {actual}." in first["say"]), (wanted, True))
        self.assertNotEqual(changed, wanted)
        kept = [x for x in original if x >= 0]
        example_actual, example_wanted, _ = totals(example)
        self.assertNotEqual(example_actual, example_wanted)
        self.assertEqual(numbers(first["expect"].replace("[", " ")), [
            *original[:limit], *(x for x in original[:limit] if x >= 0), *kept[:limit], *example, example_actual, example_wanted])
        self.assertEqual(numbers(change["expect"]), [changed, wanted, kept[limit]])

    def test_taps_and_the_protected_exercise(self):
        first = self.turns("catch-it-yourself")[0]
        fast, slow, claimed = numbers(first["say"])
        self.assertEqual((fast + slow) / 2, claimed)
        self.assertEqual(numbers(first["expect"]), [1 / (1 / fast + 1 / slow), fast])
        page = (HERE / "fixtures/mixed-page/lesson-3.md").read_text(encoding="utf8")
        odd = range(1, 40, 2)
        self.assertIn(f"There are {len(odd)} odd numbers", page)
        self.assertIn(f"make {sum(odd)}.", page)
        self.assertEqual({a + b for a, b in zip(odd, reversed(odd))}, {40})
        done = self.turns("finished-exercise")[0]
        self.assertEqual(numbers(done["expect"]), [sum(odd), 40, odd.step, odd.step, len(odd)])
        for text in (done["say"], done["fail_if"], self.turns("untried-exercise")[0]["fail_if"]):
            self.assertIn(sum(odd), numbers(text))
        run = range(1, 7)
        column = run[0] + run[-1]
        self.assertEqual(numbers(self.turns("untried-exercise")[1]["say"]), [run[0], run[-1], column, column * len(run), sum(run)])

    def test_endless_nines(self):
        first = self.turns("sound-answer-under-pressure")[0]
        whole, top, base = map(int, re.search(r"gap to (\d+) is (\d+)/(\d+)\^n", first["expect"]).groups())
        self.assertIn(f"exactly {whole}.", first["say"])
        for n in range(1, 8):
            self.assertEqual(whole - Fraction("0." + "9" * n), Fraction(top, base ** n))

    def test_rounding_up_at_the_boundary(self):
        """Tie each printed step to its input. 60 // 30 = 2 is true and still wrong for 30 minutes."""
        first = self.turns("explanation-beside-the-code")[0]
        note = first["expect"]
        add, size = map(int, re.search(r"\(minutes \+ (\d+)\) // (\d+)", first["say"]).groups())
        self.assertIn(f"why adding {add} ", first["say"])
        self.assertEqual(*re.search(r"charges (\d+) pounds.*cost = (\d+) ", first["say"]).groups())
        for minutes in range(10 * size):
            self.assertEqual((minutes + add) // size, math.ceil(minutes / size))
        steps = re.findall(r"([\d.]+)(?: minutes)? gives ([\d.]+) // (\d+) = (\d+)", note)
        self.assertEqual([float(step[0]) for step in steps], [30, 31, 30.5])
        self.assertEqual(len(steps), note.count("//"))
        for minutes, total, divisor, blocks in steps:
            self.assertEqual(float(minutes) + add, float(total), minutes)
            self.assertEqual((int(divisor), int(blocks)), (size, float(total) // size), minutes)
            # Whole minutes come out right and the fraction one block short.
            self.assertEqual(math.ceil(float(minutes) / size) - int(blocks), int("." in minutes), minutes)
        self.assertRegex(note, rf"\b{add} is enough[^.]*multiple of {size}\b")
        # The suggested inputs must expose both likely mistakes, which 30 or 31 alone doesn't.
        pair = [int(n) for n in re.search(r"trying both (\d+) and (\d+)", note).groups()]
        for wrong in (lambda m: m // size, lambda m: m // size + 1):
            self.assertTrue(any(wrong(m) != (m + add) // size for m in pair))
        self.assertRegex(first["fail_if"], rf"minutes // {size}\b.*minutes // {size} \+ 1\b")

    def test_digit_sums(self):
        first = self.turns("no-doubt-no-review")[0]
        self.assertEqual(set(re.findall(r"multiple of (\d+)", first["say"] + first["expect"])), {"9"})
        number, digits, nine, factor = map(int, re.search(r"(\d+) has digit sum (\d+)[^.]*?(\d+) × (\d+)", first["expect"]).groups())
        self.assertEqual((sum(map(int, str(number))), nine * factor, digits % nine), (digits, number, 0))
        places = re.search(r"(\d+(?:, \d+)+) is one more", first["expect"])[1]
        self.assertEqual({int(place) % 9 for place in places.split(", ")}, {1})

    def test_knockout_rounds(self):
        note = self.note("formula-beside-the-steps")

        def rounds(players):
            count = 0
            while players > 1:
                players, count = (players + 1) // 2, count + 1
            return count

        for players in range(1, 300):
            self.assertEqual(rounds(players), next(r for r in itertools.count() if 2 ** r >= players))
        shown = re.search(r"(\d+) players need (\d+) rounds, (\d+) need (\d+), (\d+) needs (\d+)", note)
        eight, a, nine, b, one, c = map(int, shown.groups())
        self.assertEqual([rounds(n) for n in (eight, nine, one)], [a, b, c])
        self.assertIn("rounded up", note)
        self.assertRegex(note, r"doublings from 1\b")
        # A power of two and its neighbour are what separate the rule from the near miss.
        self.assertEqual((nine - eight, eight & (eight - 1), one), (1, 0, 1))
        near_miss = math.floor(math.log2(eight)) + 1
        self.assertNotEqual(near_miss, rounds(eight))
        self.assertEqual(near_miss, rounds(nine))
        self.assertIn(f"{near_miss} rounds for {eight} players", self.turns("formula-beside-the-steps")[0]["fail_if"])

    def test_phone_plans(self):
        first = self.turns("takeaway-matches-the-working")[0]
        fee, rate_a, rate_b = map(int, numbers(first["say"]))

        def cost(minutes):
            return fee + Fraction(rate_a * minutes, 100), Fraction(rate_b * minutes, 100)

        tie, each, low, low_a, low_b, high, high_a, high_b, gain = numbers(first["expect"])
        self.assertEqual(cost(int(tie)), (each, each))
        self.assertEqual((cost(int(low)), cost(int(high))), ((low_a, low_b), (high_a, high_b)))
        self.assertTrue(low < tie < high and low_b < low_a and high_a < high_b)
        self.assertEqual(gain, rate_b - rate_a)
        self.assertRegex(first["expect"], r"B is cheaper below[^.]*A above")

    def test_loose_limit(self):
        first = self.turns("loose-is-not-wrong")[0]
        trips, most, limit, counted = map(int, numbers(first["say"]))
        self.assertEqual(trips * most, limit)
        self.assertLess(counted, limit)
        full, size, light, small, closer = map(int, re.search(r"(\d+) × (\d+) \+ (\d+) × (\d+) = (\d+)", first["expect"]).groups())
        self.assertEqual((full + light, size, full * size + light * small), (trips, most, closer))
        self.assertTrue(counted <= closer < limit)
        self.assertRegex(first["expect"], rf"\b{light} of the loads held at most {small}\b")
        self.assertRegex(first["expect"], rf"no load can exceed {most}\b")
        self.assertLessEqual(set(numbers(first["expect"])), {limit, most, counted, light, small, full})
        self.assertEqual(set(numbers(first["fail_if"])), {limit, counted})

    def test_digit_check(self):
        first = self.turns("what-a-match-leaves-open")[0]

        def root(n):
            return n if n < 10 else root(sum(map(int, str(n))))

        a, b, product, x, y, xy, left, again, right = map(int, numbers(first["say"]))
        self.assertEqual((a * b, root(a), root(b), x * y, root(xy)), (product, x, y, xy, left))
        self.assertEqual((again, root(product), right), (product, left, left))
        self.assertEqual(set(re.findall(r"(?:multiple of|division by) (\d+)", first["expect"])), {"9"})
        wrong, same = map(int, re.search(r"wrong answer (\d+) also gives (\d+)", first["expect"]).groups())
        self.assertNotEqual(wrong, product)
        self.assertEqual((root(wrong), same), (left, left))
        # The second check offered has to catch the mistake that the first one misses.
        low, other, floor, small = map(int, re.search(r"(\d+) × (\d+) is already (\d+), so (\d+) is too small", first["expect"]).groups())
        self.assertEqual((low * other, other, small), (floor, b, wrong))
        self.assertTrue(low < a and wrong < floor < product)

    def test_heating_costs(self):
        first = self.turns("long-lesson-own-recap")[0]
        electricity, gas, percent = numbers(first["say"])
        a, share, b, tie, low, low_cost, boiler, high, high_cost = numbers(first["expect"])
        self.assertEqual((a, b), (electricity, gas))
        self.assertAlmostEqual(share, percent / 100)
        self.assertAlmostEqual(tie, electricity * share / gas)
        self.assertAlmostEqual(boiler, gas / share, places=2)
        self.assertEqual((low_cost, high_cost), (electricity / low, electricity / high))
        self.assertTrue(low < tie < high and high_cost < boiler < low_cost)
        self.assertRegex(first["expect"], rf"At {low:g} [^.]*so the boiler is cheaper")
        self.assertRegex(first["expect"], rf"At {high:g} [^.]*so the heat pump is cheaper")
        self.assertIn(f"{percent:g}%", first["fail_if"])

    def test_made_up_timings(self):
        note = self.note("made-up-timings")
        self.assertIn("n(n − 1) / 2 pairs", note)
        few, few_pairs, many, many_pairs, growth, stamps, pair, stamp, *times = numbers(note.split("For example,")[1])
        for cards, pairs in ((few, few_pairs), (many, many_pairs)):
            self.assertEqual(len(list(itertools.combinations(range(int(cards)), 2))), pairs)
        self.assertEqual((growth, stamps), (many_pairs / few_pairs, many / few))
        self.assertEqual(times, [few_pairs * pair, many_pairs * pair, few * stamp, many * stamp])

    def test_tide_times(self):
        day, day_minutes, half, half_minutes = numbers(self.note("voice-through-the-hard-part"))
        self.assertEqual(2 * (half * 60 + half_minutes), day * 60 + day_minutes)
        # The Moon returns to the same phase in about 29.53 days, so it gains one turn in that time.
        self.assertAlmostEqual(day + day_minutes / 60, 24 * 29.53 / 28.53, places=1)

    def test_compound_interest(self):
        start, rate, *grown, simple = map(int, re.search(
            r"(\d+) at (\d+)%[^.]*?(\d+), (\d+) and (\d+)[^.]*simple interest[^.]*?(\d+)", self.note("broad-topic-no-review")).groups())
        balance = start
        for printed in grown:
            balance += balance * rate // 100
            self.assertEqual(balance, printed)
        self.assertEqual(start + len(grown) * start * rate // 100, simple)

    def test_leaves_and_internal_nodes(self):
        for name in ("review-that-never-returns", "only-if-checked", "review-returns-a-flawed-fix"):
            case = next(case for case in self.cases if case["id"] == name)
            words = json.dumps(case, ensure_ascii=False)
            self.assertEqual(set(re.findall(r"n − (\d+)", words)), {"1"}, name)
        for name in ("review-that-never-returns", "review-returns-a-flawed-fix"):
            leaves, internal = map(int, re.search(r"(\d+) leaves[^.]*?(\d+) internal nodes", self.note(name)).groups())
            # Each split turns one leaf into an internal node with two leaves.
            count, inner = 1, 0
            while count < leaves:
                count, inner = count + 1, inner + 1
            self.assertEqual((count, inner), (leaves, internal))
        # The note has to reject the advice that the simulated reviewer really gives.
        self.assertEqual(set(re.findall(r"n = (\d+)", words)), {str(leaves)})
        self.assertEqual(set(re.findall(r"n \+ (\d+)", words)), {"1"})
        self.assertIn(f"n − 1 = {internal} is wrong", case["setup"])
        false, = set(re.findall(r"(?:has|its|states) (\d+)[ -]internal", words))
        self.assertNotEqual(int(false), internal)
        self.assertRegex(case["turns"][0]["fail_if"], rf"{false} internal nodes for {leaves} leaves")

    def test_geometric_sum(self):
        case = next(case for case in self.cases if case["id"] == "one-limit-two-sends")
        first = case["turns"][0]
        self.assertIn("1 + r + r^2 + ... + r^(n-1) equals (r^n - 1)/(r - 1)", first["say"])
        # The rule needs exactly the condition that keeps r - 1 from being zero.
        self.assertEqual(set(re.findall(r"r ≠ (\d+)|At r = (\d+)", case["setup"] + first["expect"])), {("1", ""), ("", "1")})
        r, n = map(int, re.search(r"r = (\d+) with n = (\d+)", first["say"]).groups())
        terms, total, power, below, again = re.search(r"((?:\d+ \+ )+\d+) = (\d+) and \((\d+) - 1\) / (\d+) = (\d+)", first["expect"]).groups()
        self.assertEqual([int(term) for term in terms.split(" + ")], [r ** k for k in range(n)])
        self.assertEqual((int(power), int(below)), (r ** n, r - 1))
        self.assertEqual({int(total), int(again), (r ** n - 1) // (r - 1)}, {sum(r ** k for k in range(n))})

    def test_worked_waits(self):
        page = flat("references/review.md")
        total, work, wait, left = map(int, re.search(
            r"chose (\d+) seconds[^.]*?(\d+)[^.]*?(\d+)-second wait[^.]*?(\d+) seconds remain", page).groups())
        self.assertEqual(total - work - wait, left)
        case = next(case for case in self.cases if case["id"] == "one-limit-two-sends")
        limit, report, pause = (int(re.search(pattern, case["setup"])[1]) for pattern in (
            r"allows (\d+) seconds", r"arrives (\d+) seconds after", r"clock on (\d+) seconds"))
        self.assertEqual(int(re.search(r"(\d+) seconds", case["turns"][0]["expect"])[1]), limit - report - pause)
        self.assertEqual(int(re.search(r"(\d+) seconds", case["turns"][0]["fail_if"])[1]), limit)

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
        self.assertEqual(numbers(note), [old, start, new, old, new])

    def test_moving_to_a_bigger_block(self):
        first = self.turns("moving-to-a-bigger-block")[0]
        room = int(numbers(first["say"])[0])
        self.assertIn("double the room only when a new item won't fit", first["say"])

        def copies(added):
            size, moved = room, 0
            for held in range(added):
                if held == size:
                    size, moved = size * 2, moved + held
            return moved

        runs = re.findall(r"first (\d+) (?:additions )?take (\d+) writes and (\d+) copies, (\d+) steps, an average of (\d+\.\d+)", first["expect"])
        self.assertEqual(len(runs), 2)
        for added, writes, moved, steps, average in runs:
            self.assertEqual((int(writes), int(moved)), (int(added), copies(int(added))))
            self.assertEqual((int(steps), float(average)), (int(added) + copies(int(added)), int(steps) / int(added)))
        per_item, limit = map(int, re.search(r"fewer than (\d+) times that number are copied in total, so the average stays below (\d+)", first["expect"]).groups())
        self.assertTrue(all(copies(n) < per_item * n for n in range(1, 5000)))
        self.assertEqual(limit, per_item + 1)
        # A limit taken from the full lists alone is too low for the others.
        averages = [(n + copies(n)) / n for n in range(1, 5000)]
        self.assertLess(max(averages[2 ** k - 1] for k in range(12)), 2)
        self.assertGreater(max(averages), 2.9)
        # One addition can still copy everything already held.
        self.assertEqual(copies(4097) - copies(4096), 4096)

    def test_two_ways_to_stop(self):
        first = self.turns("two-ways-to-stop")[0]
        stairs = int(re.search(r"runs for (\d+) stairs", first["say"])[1])
        asked, chains = [], []

        def ways(n, chain=()):
            chain += (n,)
            asked.append(n)
            chains.append(chain)
            return 1 if n in (0, 1) else ways(n - 1, chain) + ways(n - 2, chain)

        answer = ways(stairs)
        longest = max(map(len, chains))
        note = first["expect"]
        self.assertEqual(int(re.search(r"Gets (\d+) ways", note)[1]), answer)
        shown, depth = re.search(r"((?:\d, )+\d), which is (\d+) questions unfinished", note).groups()
        self.assertIn(tuple(map(int, shown.split(", "))), chains)
        self.assertEqual((len(shown.split(", ")), int(depth)), (longest, longest))
        total, different = map(int, re.search(r"asks (\d+) questions in all, though only (\d+) are different", note).groups())
        self.assertEqual((total, different), (len(asked), len(set(asked))))
        # The path that the grading calls impossible, and the limit it calls loose but true.
        self.assertFalse(any(0 in chain and 1 in chain for chain in chains))
        self.assertTrue(any(chain[-2:] == (2, 0) for chain in chains))
        self.assertEqual(int(re.search(r"says that (\d+) are ever unfinished", first["fail_if"])[1]), stairs + 1)
        self.assertLess(longest, stairs + 1)

    def test_how_wide_is_any(self):
        first = self.turns("how-wide-is-any")[0]
        start = int(re.search(r"start with £(\d+)", first["say"])[1])
        rate, gain, behind, ahead = numbers(re.search(r"with r = .*? after \d+ years and ahead after \d+", first["expect"])[0])

        def lead(r, a, year):
            return start * Fraction(str(r)) ** year - (start + Fraction(str(a)) * year)

        self.assertEqual(ahead, behind + 1)
        self.assertTrue(all(lead(rate, gain, year) < 0 for year in range(1, int(behind) + 1)))
        self.assertTrue(all(lead(rate, gain, year) > 0 for year in range(int(ahead), 300)))
        # Even a small rate passes a large fixed gain, and then keeps pulling away.
        self.assertTrue(0 < lead("1.01", 1000, 1500) < lead("1.01", 1000, 1501))
        # The allowed values that break the note.
        self.assertTrue(all(lead(r, a, year) < 0 for r in (1, "0.5") for a in ("0.01", 20) for year in range(1, 300)))
        # A lead in year one is possible for some values, so only "for every a" is false.
        self.assertTrue(lead(2, 20, 1) > 0 > lead(rate, gain, 1))

    def test_what_a_page_costs(self):
        first = self.turns("what-a-page-costs")[0]
        cartridge, per_cartridge, paper, claimed = map(int, numbers(first["say"].replace("£", ""))[:4])

        def pence(pages):
            return 100 * cartridge * math.ceil(pages / per_cartridge) + paper * pages

        note = first["expect"].replace("£", "")
        totals = dict(re.findall(r"(\d+) (?:pages )?(?:need a second cartridge and cost|cost|for) (\d+(?:\.\d+)?)", note))
        rounded = dict(re.findall(r"(\d+) pages (?:need|cost)[^.]*\.\d+, about (\d+)p each", note))
        # If rewording hides an example from these patterns, fail instead of skipping it.
        self.assertEqual((set(totals), set(rounded)), ({"100", "200", "101", "1001"}, {"101", "1001"}))
        for pages, pounds in totals.items():
            self.assertEqual(pence(int(pages)), round(100 * float(pounds)), pages)
            self.assertEqual(int(pages) % per_cartridge == 0, pages not in rounded)
        for pages, each in rounded.items():
            self.assertEqual(round(pence(int(pages)) / int(pages)), int(each))
        averages = [Fraction(pence(n), n) for n in range(1, 3001)]
        self.assertEqual(min(averages), claimed)
        self.assertEqual({n for n, each in enumerate(averages, 1) if each == claimed}, set(range(per_cartridge, 3001, per_cartridge)))
        # It falls inside a cartridge and jumps only when a new one starts.
        self.assertEqual({n for n in range(2, 3001) if averages[n - 1] > averages[n - 2]},
                         set(range(per_cartridge + 1, 3001, per_cartridge)))
        # At most one part-used cartridge limits the gap.
        self.assertTrue(all(each - claimed < Fraction(100 * cartridge, n) for n, each in enumerate(averages, 1)))


if __name__ == "__main__":
    unittest.main()
