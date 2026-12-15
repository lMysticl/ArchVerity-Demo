import unittest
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


if __name__ == "__main__":
    unittest.main()
