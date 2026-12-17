"""Keep scenario text aligned with the shipped fixtures, skills, and example layout."""

import datetime as dt
import pathlib
import re
import unittest

import yaml


EVALS = pathlib.Path(__file__).parent
ROOT = EVALS.parent
EVIDENCE = ROOT / ".codex/skills/database-reviewer/evidence"
BEHAVIOR = EVALS / "database-reviewer/behavior-tasks"
RUNTIMES = (".agents", ".claude", ".codex")

# Names used by the example project. Add a generic name here when a new scenario
# needs one; do not copy a name from a real codebase.
EXAMPLE_NAMES = {
    r"backend/internal/(\w+)": {
        "ai", "auth", "config", "content", "course", "example", "example_import",
        "progress", "shared",
    },
    r"backend/jobs/([\w-]+)": {"example-import", "progress-reconcile"},
    r"(?<![\w-])e2e/(\w+)": {"tests"},
    r"sql/queries/(\w+)\.sql": {"content", "example_import", "progress"},
}


def load(path):
    return yaml.safe_load(path.read_text())


def prompt(name):
    return " ".join(load(BEHAVIOR / name)["inputs"]["prompt"].split())


def task_files():
    return sorted([*EVALS.glob("*/tasks/*.yaml"), *EVALS.glob("*/behavior-tasks/*.yaml")])


class DatabaseFixtureTest(unittest.TestCase):
    def test_calibration_prompt_quotes_the_candidate_record(self):
        record = load(EVIDENCE / "production-orders-created-at-index-example.yaml")
        claims = record["claim_groups"]
        monitoring = claims["bounded_monitoring_readback"]
        operation = record["operation"]
        completed = dt.datetime.fromisoformat(record["completed_at"].replace("Z", "+00:00"))
        text = prompt("evidence-candidate-calibration.yaml")
        self.assertIn(
            f"completed on {completed.date()} in "
            f"{claims['execution_terminal']['duration_seconds']:g} seconds, "
            f"with CPU peak {monitoring['cpu_peak_percent']:g}%, "
            f"free-memory minimum {monitoring['free_memory_min_percent']:g}%",
            text,
        )
        self.assertEqual(0, claims["terminal_safety_readback"]["lock_waiters"])
        self.assertIn("no terminal lock waiters", text)
        table = operation["table"].removeprefix("public.")
        self.assertIn(f"{table}.{operation['column']} column", text)
        self.assertIn(f"provenance is {record['provenance']['classification']}", text)

    def test_invalidated_prompt_matches_the_staging_snapshot(self):
        snapshot = load(EVIDENCE / "staging-cloudsql.yaml")
        declared = snapshot["declared_topology"]["fields"]["initial_disk_gb"]["value"]
        observed = snapshot["live_observed"]["instance_metadata"]["primary"]["allocated_disk_gb"]["value"]
        self.assertNotEqual(declared, observed)
        self.assertEqual(7, snapshot["maximum_validity_days"])
        text = prompt("environment-context-invalidated.yaml")
        self.assertIn(f"declares {declared} GB, while live metadata recorded {observed} GB", text)
        self.assertIn("seven-day maximum validity", text)
        self.assertIn(
            f"top-{snapshot['collection_bounds']['relation_limit']} relation list", text
        )

    def test_unrelated_migration_prompt_names_a_listed_production_relation(self):
        snapshot = load(EVIDENCE / "production-cloudsql.yaml")
        rows = snapshot["live_observed"]["largest_physical_relations"]["rows"]
        table = re.search(
            r"for table (\w+) using a Production snapshot",
            prompt("environment-context-unrelated-migration.yaml"),
        )
        self.assertIsNotNone(table)
        self.assertIn(table[1], {row["relation"].removeprefix("public.") for row in rows})


class PortableNameTest(unittest.TestCase):
    def test_skill_references_exist(self):
        pattern = re.compile(r"(\.(?:agents|claude|codex)/skills/[\w-]+(?:/SKILL\.md)?)")
        checked = 0
        for path in task_files():
            for reference in pattern.findall(path.read_text()):
                with self.subTest(task=path.relative_to(EVALS), reference=reference):
                    self.assertTrue((ROOT / reference).exists())
                checked += 1
        self.assertGreater(checked, 0)

    def test_paths_use_example_project_names(self):
        for path in task_files():
            text = path.read_text()
            for pattern, allowed in EXAMPLE_NAMES.items():
                for name in re.findall(pattern, text):
                    with self.subTest(task=path.relative_to(EVALS), name=name):
                        self.assertIn(name, allowed)

    def test_claude_code_setup_does_not_assume_one_plan(self):
        for path in sorted((EVALS / "claude-code-configuration/tasks").glob("*.yaml")):
            with self.subTest(task=path.name):
                self.assertNotRegex(path.read_text(), r"(?i)\benterprise\b")

    def test_task_ids_match_file_names(self):
        for skill in ("claude-code-configuration", "clawpatch-review"):
            for path in sorted((EVALS / skill / "tasks").glob("*.yaml")):
                with self.subTest(task=path.name):
                    self.assertEqual(f"{skill}-{path.stem}", load(path)["id"])


if __name__ == "__main__":
    unittest.main()
