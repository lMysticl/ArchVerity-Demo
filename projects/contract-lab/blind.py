#!/usr/bin/env python3
"""Blind copy of the contract lab: the same 50 changes for any reviewer, without the answers.

  python blind.py make <folder> [--seed 1]     a Git repository with main and change-01 … change-50
  python blind.py score <folder> <sheet.csv>   compare a filled sheet with the known answers

The copy has no README, scenarios or lab script, the branches are numbered in a shuffled order and the commit
messages say nothing. The key and an empty sheet are written next to the folder, never into it.
Needs Python 3.10+ and Git, no packages.
"""

import argparse
import csv
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

import lab

HIDDEN = {"README.md", "scenarios.json", "lab.py", "blind.py"}
SKIPPED = {".git", ".gradle", ".idea", ".kotlin", "build", "out", "__pycache__"}
COLUMNS = ["change", "says", "services", "place", "minutes"]
# breaks: another service or the running version stops working. unsure: it may, the code does not prove it.
# defect: the contract holds, the change has another problem. safe: nothing to say.
SAYS = ("breaks", "unsure", "defect", "safe")
WANTED = {"breaks": "breaks", "rollout": "breaks", "review": "unsure", "look": "defect", "passes": "safe"}


def git(folder, *arguments):
    subprocess.run(["git", "-c", "commit.gpgSign=false", "-c", "core.hooksPath=.git/no-demo-hooks",
                    "-c", "user.name=Contract Lab", "-c", "user.email=lab@invalid.example", *arguments],
                   cwd=folder, check=True, capture_output=True, text=True, encoding="utf-8")


def make(folder, seed):
    folder = Path(folder).resolve()
    if folder.exists():
        raise lab.LabError(f"{folder} already exists")
    if folder.is_relative_to(lab.ROOT):
        raise lab.LabError("Choose a folder outside the lab")
    shutil.copytree(lab.ROOT, folder, ignore=lambda _, names: [name for name in names if name in HIDDEN | SKIPPED])
    git(folder, "init", "--quiet", "--initial-branch=main")
    git(folder, "add", "--all")
    git(folder, "commit", "--quiet", "--message", "Shop services")
    order = list(lab.SCENARIOS)
    random.Random(seed).shuffle(order)
    key = {}
    for number, scenario in enumerate(order, 1):
        name = f"change-{number:02}"
        files = lab.edited(scenario, folder)
        git(folder, "switch", "--quiet", "--create", name, "main")
        lab.write(files)
        git(folder, "add", "--all")
        git(folder, "commit", "--quiet", "--message", name)
        git(folder, "switch", "--quiet", "main")
        key[name] = scenario["id"]
    key_file(folder).write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8", newline="\n")
    with sheet_file(folder).open("w", encoding="utf-8", newline="") as sheet:
        writer = csv.writer(sheet)
        writer.writerow(COLUMNS)
        writer.writerows([name, "", "", "", ""] for name in key)
    print(f"{len(key)} branches in {folder}. Key: {key_file(folder).name}. Sheet to fill: {sheet_file(folder).name}")


def key_file(folder):
    return folder.with_name(folder.name + "-key.json")


def sheet_file(folder):
    return folder.with_name(folder.name + "-sheet.csv")


def judge(scenario, says, services):
    """What one answer is worth. Naming fewer services than break, or being surer than the code allows, is partly right."""
    wanted, consumers = WANTED[scenario["id"].split("/")[0]], set(scenario["expect"].get("consumers") or [])
    if says == wanted:
        return "right" if consumers <= services else "partly"
    if wanted == "safe":
        return "false alarm"
    return "missed" if says == "safe" else "partly"


def score(folder, sheet):
    key = json.loads(key_file(Path(folder).resolve()).read_text(encoding="utf-8"))
    scenarios = {item["id"]: item for item in lab.SCENARIOS}
    with open(sheet, encoding="utf-8-sig", newline="") as source:
        rows = {row["change"]: row for row in csv.DictReader(source)}
    missing = sorted(set(key) - set(rows))
    if missing:
        raise lab.LabError(f"The sheet has no row for {', '.join(missing)}")
    totals = {}
    for name, scenario_id in key.items():
        says = rows[name]["says"].strip().lower()
        if says not in SAYS:
            raise lab.LabError(f"{name}: 'says' must be one of {', '.join(SAYS)}")
        services = {item.strip() for item in rows[name]["services"].replace(";", ",").split(",") if item.strip()}
        result = judge(scenarios[scenario_id], says, services)
        kind = scenario_id.split("/")[0]
        totals.setdefault(kind, {}).setdefault(result, []).append(scenario_id)
    for kind in ("breaks", "rollout", "review", "passes", "look"):
        results = totals.get(kind, {})
        print(f"{kind:8} " + ", ".join(f"{result} {len(results[result])}" for result in
                                       ("right", "partly", "missed", "false alarm") if result in results))
        for result in ("partly", "missed", "false alarm"):
            for scenario_id in results.get(result, []):
                print(f"           {result}: {scenario_id}")
    return totals


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    maker = commands.add_parser("make")
    maker.add_argument("folder")
    maker.add_argument("--seed", type=int, default=1)
    scorer = commands.add_parser("score")
    scorer.add_argument("folder")
    scorer.add_argument("sheet")
    options = parser.parse_args(arguments)
    try:
        make(options.folder, options.seed) if options.command == "make" else score(options.folder, options.sheet)
    except lab.LabError as error:
        print(f"blind: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
