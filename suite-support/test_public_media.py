import copy
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from check_public_tree import (ROOT, MEDIA_PATHS, check_current_media, check_historical_still, check_media,
                               checked_index_paths)


class PublicMediaBoundaryTest(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "suite-support/public_media.json").read_text(encoding="utf-8"))
        self.relative = "docs/media/first-result-3.0.4.mp4"
        self.data = (ROOT / self.relative).read_bytes()

    def test_inspected_recording_and_poster_are_accepted(self):
        for relative in MEDIA_PATHS:
            with self.subTest(path=relative):
                check_media(relative, (ROOT / relative).read_bytes(), self.manifest)

    def test_another_video_cannot_be_admitted_by_expanding_the_manifest(self):
        changed = copy.deepcopy(self.manifest)
        changed["files"]["docs/media/unreviewed.mp4"] = changed["files"][self.relative]
        with self.assertRaisesRegex(ValueError, "Unreviewed media path"):
            check_media("docs/media/unreviewed.mp4", self.data, changed)

    def test_changed_recording_bytes_are_rejected(self):
        for relative in MEDIA_PATHS:
            with self.subTest(path=relative):
                data = (ROOT / relative).read_bytes()
                modified = data[:-1] + bytes([data[-1] ^ 1])
                with self.assertRaisesRegex(ValueError, "Unreviewed media bytes"):
                    check_media(relative, modified, self.manifest)

    def test_even_reviewed_bytes_cannot_bypass_the_public_size_limit(self):
        large = b"x" * 2_000_001
        for relative in MEDIA_PATHS:
            with self.subTest(path=relative):
                changed = copy.deepcopy(self.manifest)
                changed["files"][relative] = {"bytes": len(large), "sha256": hashlib.sha256(large).hexdigest()}
                with self.assertRaisesRegex(ValueError, "large staged artifact"):
                    check_media(relative, large, changed)


class CurrentMediaBoundaryTest(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "suite-support/current_media.json").read_text(encoding="utf-8"))

    def test_every_reviewed_file_passes_and_every_file_is_reviewed(self):
        folder = ROOT / "docs/media/7.4.0"
        self.assertEqual({item.relative_to(ROOT).as_posix() for item in folder.rglob("*") if item.is_file()}, set(self.manifest["files"]))
        for relative in self.manifest["files"]:
            with self.subTest(path=relative):
                check_current_media(relative, (ROOT / relative).read_bytes(), self.manifest)

    def test_changed_unknown_or_outside_media_is_rejected(self):
        relative = "docs/media/7.4.0/breaking-change.gif"
        data = (ROOT / relative).read_bytes()
        with self.assertRaisesRegex(ValueError, "current media bytes"):
            check_current_media(relative, data + b"x", self.manifest)
        with self.assertRaisesRegex(ValueError, "current media path"):
            check_current_media("docs/media/7.4.0/other.gif", data, self.manifest)
        self.manifest["files"]["docs/media/other.gif"] = self.manifest["files"][relative]
        with self.assertRaisesRegex(ValueError, "current media path"):
            check_current_media("docs/media/other.gif", data, self.manifest)
        with self.assertRaisesRegex(ValueError, "Invalid current media"):
            check_current_media(relative, b"MZ" + data, self.manifest)


class HistoricalStillsBoundaryTest(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "suite-support/historical_stills.json").read_text(encoding="utf-8"))
        self.path = "docs/media/marketplace-gallery/demo-missing-priority.png"
        self.data = (ROOT / self.path).read_bytes()

    def test_exact_still_passes(self):
        check_historical_still(self.path, self.data, self.manifest)

    def test_changed_or_untracked_stills_fail(self):
        with self.assertRaisesRegex(ValueError, "Unreviewed historical still bytes"):
            check_historical_still(self.path, self.data + b"x", self.manifest)
        with self.assertRaisesRegex(ValueError, "Unreviewed historical still path"):
            check_historical_still("docs/media/new.png", self.data, self.manifest)

    def test_new_video_not_accepted_as_historical_still(self):
        alternate = "docs/media/unreviewed.mp4"
        self.manifest["files"][alternate] = self.manifest["files"][self.path]
        with self.assertRaisesRegex(ValueError, "Invalid historical still"):
            check_historical_still(alternate, self.data, self.manifest)


class PublicIndexModesTest(unittest.TestCase):
    def test_git_modes_reject_symlink_even_with_windows_symlink_checkout_disabled(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            def git(*args, input=None):
                return subprocess.check_output(["git", *args], cwd=root, input=input).strip()
            git("init", "-q")
            git("config", "core.symlinks", "false")
            blob = git("hash-object", "-w", "--stdin", input=b"some-other-still.png").decode()
            git("update-index", "--add", "--cacheinfo", f"120000,{blob},approved.png")
            git("checkout-index", "-a")
            self.assertFalse((root / "approved.png").is_symlink())
            with self.assertRaisesRegex(ValueError, "Non-regular or unmerged"):
                checked_index_paths(root)


if __name__ == "__main__":
    unittest.main()
