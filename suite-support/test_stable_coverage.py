import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import check_stable_coverage as target


class StableCoverageTests(unittest.TestCase):
    def test_exact_frozen_current_counts_but_no_live_claims(self):
        result = target.check()
        self.assertEqual(127, result["registered"])
        self.assertEqual(62, result["legacy_capabilities"])
        self.assertEqual("NOT_ASSERTED", result["consumer_runs"])
        self.assertFalse(result["source_compared"])

    def test_missing_new_recipe_fails(self):
        real_read = target.read
        def missing(path):
            value = real_read(path)
            if path.name == "stable_coverage.json":
                del value["entries"]["mcp:archverity_review_pr"]
            return value
        with patch.object(target, "read", side_effect=missing):
            with self.assertRaisesRegex(ValueError, "Coverage counts changed"):
                target.tables()

    def test_an_observation_needs_an_entry_and_a_run_record_of_its_version(self):
        real_read = target.read
        for change, message in ((lambda v: v["observed"].update({"mcp:archverity_unknown": "seen"}), "without a registered entry"),
                                (lambda v: v.update(version="7.5.0"), "run record of the same version")):
            def altered(path, change=change):
                value = real_read(path)
                if path.name == "stable_coverage.json":
                    change(value)
                return value
            with self.subTest(message=message), patch.object(target, "read", side_effect=altered):
                with self.assertRaisesRegex(ValueError, message):
                    target.tables()

    def test_missing_fixture_fails(self):
        real_read = target.read
        def broken(path):
            value = real_read(path)
            if path.name == "stable_coverage.json":
                value["entries"]["mcp:archverity_review_pr"]["fixtures"] = ["projects/MISSING.md"]
            return value
        with patch.object(target, "read", side_effect=broken):
            with self.assertRaisesRegex(ValueError, "Missing or external fixture"):
                target.tables()


class StableSourceGuardTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "gradle.properties").write_text("pluginVersion=7.4.0\n", encoding="utf-8")

    @staticmethod
    def reply(stdout):
        return SimpleNamespace(stdout=stdout)

    def test_wrong_source_tree_fails(self):
        with patch.object(target.subprocess, "run", side_effect=[self.reply("wrong"), self.reply("pinned")]):
            with self.assertRaisesRegex(ValueError, "not the pinned main tree"):
                target.tables(plugin_source=self.root)

    def test_dirty_tracked_source_fails(self):
        with patch.object(target.subprocess, "run", side_effect=[
                self.reply("same"), self.reply("same"), self.reply(" M docs/changed.md")]):
            with self.assertRaisesRegex(ValueError, "tracked tree is dirty"):
                target.tables(plugin_source=self.root)

    def test_same_count_registration_id_replacement_fails(self):
        rows = target.tables()[1]
        actual = {}
        for id in rows:
            group, name = id.split(":", 1)
            actual.setdefault(group, set()).add(name)
        actual["mcp"].remove("archverity_review_pr")
        actual["mcp"].add("archverity_replaced")
        loader = SimpleNamespace(exec_module=lambda module: None)
        with patch.object(target.subprocess, "run", side_effect=[
                    self.reply("same"), self.reply("same"), self.reply("")]), \
             patch.object(target.importlib.util, "spec_from_file_location", return_value=SimpleNamespace(loader=loader)), \
             patch.object(target.importlib.util, "module_from_spec", return_value=SimpleNamespace(registered=lambda _: actual)):
            with self.assertRaisesRegex(ValueError, "Stable registration drift"):
                target.tables(plugin_source=self.root)


if __name__ == "__main__":
    unittest.main()
