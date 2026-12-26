import contextlib
import csv
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from prepare_project import prepare


class BlindCopyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        project = Path(prepare("contract-lab", cls.root / "lab")["project"])
        cls.addClassCleanup(sys.modules.pop, "lab", None)
        for name in ("lab", "blind"):
            specification = importlib.util.spec_from_file_location(name, project / f"{name}.py")
            module = importlib.util.module_from_spec(specification)
            if name == "lab":
                sys.modules["lab"] = module
            specification.loader.exec_module(module)
            setattr(cls, name, module)
        cls.copy = cls.root / "shop"
        with contextlib.redirect_stdout(io.StringIO()):
            assert cls.blind.main(["make", str(cls.copy)]) == 0
        cls.key = json.loads((cls.root / "shop-key.json").read_text(encoding="utf-8"))

    def git(self, *arguments):
        return subprocess.run(["git", *arguments], cwd=self.copy, check=True, capture_output=True, text=True,
                              encoding="utf-8").stdout.strip()

    def test_every_change_is_there_once_and_none_gives_its_answer_away(self):
        scenarios = {item["id"]: item for item in self.lab.SCENARIOS}
        self.assertEqual(sorted(scenarios), sorted(self.key.values()))
        self.assertNotEqual(list(scenarios), list(self.key.values()))
        self.assertEqual(sorted([*self.key, "main"]), self.git("branch", "--format=%(refname:short)").splitlines())
        self.assertEqual({"Shop services", *self.key}, set(self.git("log", "--all", "--format=%s").splitlines()))
        files = self.git("ls-files").splitlines()
        self.assertFalse(set(files) & self.blind.HIDDEN)
        self.assertIn("payment-service/build.gradle.kts", files)
        for name, scenario_id in self.key.items():
            with self.subTest(change=name):
                changed = self.git("diff", "--name-only", "main", name).splitlines()
                self.assertEqual(sorted({edit["file"] for edit in scenarios[scenario_id]["edits"]}), changed)
        text = subprocess.run(["git", "grep", "-lE", r"(breaks|review|passes|look|rollout)/[a-z]+-|AFG-|ArchVerity",
                               *self.key, "main"], cwd=self.copy, capture_output=True, text=True).stdout
        self.assertEqual("", text)

    def score(self, answer):
        scenarios = {item["id"]: item for item in self.lab.SCENARIOS}
        sheet = self.root / "sheet.csv"
        with sheet.open("w", encoding="utf-8", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(self.blind.COLUMNS)
            for name, scenario_id in self.key.items():
                says, services = answer(scenarios[scenario_id])
                writer.writerow([name, says, ", ".join(services), "", ""])
        with contextlib.redirect_stdout(io.StringIO()):
            totals = self.blind.score(self.copy, sheet)
        return {kind: {result: len(found) for result, found in results.items()} for kind, results in totals.items()}

    def test_the_score_tells_the_right_answers_from_silence_and_from_noise(self):
        kinds = {"breaks": 26, "look": 10, "passes": 8, "review": 5, "rollout": 1}
        right = self.score(lambda item: (self.blind.WANTED[item["id"].split("/")[0]], item["expect"].get("consumers", [])))
        self.assertEqual({kind: {"right": count} for kind, count in kinds.items()}, right)
        silent = self.score(lambda item: ("safe", []))
        self.assertEqual({kind: {"right" if kind == "passes" else "missed": count} for kind, count in kinds.items()}, silent)
        noisy = self.score(lambda item: ("breaks", []))
        self.assertEqual({"breaks": {"partly": 26}, "look": {"partly": 10}, "passes": {"false alarm": 8},
                          "review": {"partly": 5}, "rollout": {"right": 1}}, noisy)


if __name__ == "__main__":
    unittest.main()
