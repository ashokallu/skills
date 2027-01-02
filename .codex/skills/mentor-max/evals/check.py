#!/usr/bin/env python3
"""Check routing.json, or score which skills real sessions loaded.

    python3 evals/check.py                          check the cases
    python3 evals/check.py results.jsonl            both skills installed
    python3 evals/check.py results.jsonl --companion
                                                    archived unconditional loading experiment
    python3 evals/check.py results.jsonl --alone    only mentor-max installed

Exit codes: 0 every run right, 1 some run wrong, 2 evidence missing or
input that can't be used. This never calls a model, and it trusts the records.
"""

import collections
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILLS = {"mentor-max", "mentor"}
RUNS = 3
WRONG, INCOMPLETE = 1, 2


class BadRecord(Exception):
    pass


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


CALL = {"id": is_text, "say": is_text, "why": is_text}
CASE = {
    "id": is_text,
    "say": is_text,
    "expect": lambda value: is_text(value) and value in SKILLS | {"none"},
    "before": lambda value: isinstance(value, list) and value and all(map(is_text, value)),
    "both_only": lambda value: isinstance(value, bool),
    "fixture": lambda value: is_text(value) and re.fullmatch(r"[\w-]+", value),
    "note": is_text,
}


def well_formed(item, fields, required):
    return (isinstance(item, dict) and required <= set(item) <= set(fields)
            and all(fields[key](value) for key, value in item.items()))


def load_cases(data=None):
    data = data or json.loads((HERE / "routing.json").read_text(encoding="utf8"))
    groups, problems = [], []
    for name, fields, required in (("cases", CASE, {"id", "say", "expect"}), ("judgment_calls", CALL, set(CALL))):
        groups.append([item for item in data[name] if well_formed(item, fields, required)])
        problems += [f"malformed entry in {name}: {json.dumps(item)[:80]}" for item in data[name]
                     if item not in groups[-1]]
    cases, unscored = groups
    ids = collections.Counter(case["id"] for case in cases + unscored)
    prompts = collections.Counter((case["say"], *case.get("before", [])) for case in cases + unscored)
    problems += [f"repeated id: {name}" for name, count in ids.items() if count > 1]
    problems += [f"repeated prompt: {key[0]}" for key, count in prompts.items() if count > 1]
    return {case["id"]: case for case in cases}, {case["id"] for case in unscored}, problems


def names(run, field, alone):
    value = run[field]
    if not isinstance(value, list) or not all(isinstance(name, str) for name in value):
        raise BadRecord(f"'{field}' must be a list of skill names")
    allowed = {"mentor-max"} if alone else SKILLS
    if not set(value) <= allowed:
        raise BadRecord(f"'{field}' can list only {sorted(allowed)}")
    return set(value)


def verdict(expect, loaded, active):
    """Judge the skills loaded for this reply. With none, judge those still in use."""
    using = loaded or active
    if expect == "none":
        return "false start" if using else "right"
    if using == {expect}:
        return "right"
    if not using:
        return "missed"
    return "both loaded" if expect in using else "wrong skill"


def load_steps(run, loaded, alone):
    """Return the recorded load order, checked against 'loaded'."""
    steps = run["steps"]
    if not isinstance(steps, list) or not all(steps):
        raise BadRecord("'steps' must be a list of non-empty lists")
    found = [names({"steps": step}, "steps", alone) for step in steps]
    if set().union(*found) != loaded:
        raise BadRecord("'steps' must name the same skills as 'loaded'")
    return steps


def companion_verdict(loaded, active, steps):
    """Judge a deep reply when mentor-max should lead and read mentor once."""
    using = loaded | active
    if "mentor-max" not in using:
        return "wrong skill" if using else "missed"
    if "mentor" not in using:
        return "companion missing"
    if "mentor" in active & loaded or sum(map(len, steps or [])) > len(loaded):
        return "repeated load"
    if loaded == SKILLS:
        if steps is None:
            return "unknown"  # Two loads without their order prove neither story.
        if steps != [["mentor-max"], ["mentor"]]:
            return "both loaded"
    return "right"


def score(lines, cases, unscored, alone=False, companion=False):
    """Return the exit code and a report. Raise BadRecord for a line that can't be read."""
    due = {name: case for name, case in cases.items() if not ((alone or companion) and case.get("both_only"))}
    results, notes = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    hosts, trials = set(), set()
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            run = json.loads(line)
            if not isinstance(run, dict) or not {"id", "host", "trial", "loaded"} <= set(run):
                raise BadRecord("each record needs id, host, trial and loaded")
            if set(run) - {"id", "host", "trial", "loaded", "active", "late", "steps"}:
                raise BadRecord("unknown field")
            name, host = run["id"], run["host"]
            if not isinstance(name, str) or (name not in cases and name not in unscored):
                raise BadRecord(f"unknown case {name}")
            if not is_text(host) or not is_text(run["trial"]):
                raise BadRecord("host must name the app and model, and trial must name the session")
            host, trial = host.strip(), run["trial"].strip()
            if (host, trial) in trials:
                raise BadRecord(f"repeated trial {trial!r} on {host!r}")
            trials.add((host, trial))
            if not isinstance(run.get("late", False), bool):
                raise BadRecord("'late' must be true or false")
            follow_up = cases.get(name, {}).get("before")
            active = names(run, "active", alone) if "active" in run else set()
            if active and not follow_up:
                raise BadRecord(f"{name} starts a fresh session, so 'active' must be empty")
            if run["loaded"] is None:
                result = "unknown"
            else:
                loaded = names(run, "loaded", alone)
                steps = load_steps(run, loaded, alone) if "steps" in run else None
                if follow_up and "active" not in run:
                    raise BadRecord(f"{name} is a follow-up, so record 'active' too")
                if name in unscored:
                    result = "+".join(sorted(loaded | active)) or "nothing"
                else:
                    expect = cases[name]["expect"]
                    if companion and expect == "mentor-max":
                        result = companion_verdict(loaded, active, steps)
                    else:
                        result = verdict("none" if alone and expect == "mentor" else expect, loaded, active)
                    if result == "right" and run.get("late"):
                        result = "loaded late"
        except (BadRecord, json.JSONDecodeError) as error:
            raise BadRecord(f"line {number}: {error}") from None
        if name in unscored:
            notes[name][result] += 1
        elif name in due:
            hosts.add(host)
            results[host, name].append(result)

    report, wrong, missing = [], False, not hosts
    for host in sorted(hosts):
        tally = collections.Counter()
        for name in due:
            counts = collections.Counter(results[host, name])
            tally += counts
            usable = sum(counts.values()) - counts["unknown"]
            faults = {key: count for key, count in counts.items() if key not in ("right", "unknown")}
            if faults:
                wrong = True
                report.append(f"{host} | {name}: right {counts['right']} of {usable}, {faults}")
            if counts["unknown"]:
                missing = True
                report.append(f"{host} | {name}: {counts['unknown']} unknown")
            if usable < RUNS:
                missing = True
                report.append(f"{host} | {name}: {usable} usable of {RUNS} runs needed")
        report.append(f"{host} | total: {dict(tally)}")
    report += [f"not scored | {name}: {dict(counts)}" for name, counts in sorted(notes.items())]
    if wrong:
        report.append("FAILED: some runs were wrong" + (", and evidence is missing" if missing else ""))
        return WRONG, report
    if missing:
        report.append("INCOMPLETE: this can't show that routing works")
        return INCOMPLETE, report
    report.append("PASSED: every recorded run was right")
    return 0, report


def describe(cases):
    print("Cases:", dict(collections.Counter(case["expect"] for case in cases.values())))
    header = (HERE.parent / "SKILL.md").read_text(encoding="utf8").split("---\n")[1]
    description = " ".join(header.split("description: >-")[1].split())
    quoted = [phrase.lower() for phrase in re.findall(r'"([^"]+)"', description)]
    fresh = [case["say"].lower() for case in cases.values()
             if case["expect"] == "mentor-max" and "before" not in case]
    unquoted = [say for say in fresh if not any(phrase in say for phrase in quoted)]
    uncued = [say for say in unquoted if not re.search(r"detail|depth|deep|thorough", say)]
    print(f"Description: {len(description)} characters.")
    print(f"Opening depth prompts: {len(fresh)}. Without a phrase quoted in the description: "
          f"{len(unquoted)}. Also without detail, depth, deep or thorough: {len(uncued)}.")


def main(args):
    alone, companion = "--alone" in args, "--companion" in args
    paths = [arg for arg in args if arg not in ("--alone", "--companion")]
    if len(paths) > 1 or (alone and companion) or ((alone or companion) and not paths):
        print(__doc__)
        return INCOMPLETE
    cases, unscored, problems = load_cases()
    if problems:
        print(*problems, sep="\n")
        return INCOMPLETE
    if not paths:
        describe(cases)
        return 0
    try:
        lines = pathlib.Path(paths[0]).read_text(encoding="utf8").splitlines()
        code, report = score(lines, cases, unscored, alone, companion)
    except (BadRecord, OSError, UnicodeDecodeError) as error:
        print(error)
        return INCOMPLETE
    print(*report, sep="\n")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
