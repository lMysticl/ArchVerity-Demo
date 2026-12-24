"""Write the table of changes in the contract-lab README from scenarios.json; --check only compares."""

import argparse
import json
from itertools import groupby
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "projects/contract-lab"
START, END = "<!-- changes:start -->", "<!-- changes:end -->"


def answer(scenario):
    expect, kind = scenario["expect"], scenario["id"].split("/")[0]
    names = ", ".join(expect.get("consumers", []))
    if kind == "breaks":
        return f"**Breaks** {names}"
    if kind == "review":
        return f"**Needs review** for {names}"
    if kind == "look":
        return "Note " + ", ".join(f"`{rule}`" for rule in expect["notes"])
    return "No break, **no deploy order is safe**" if kind == "rollout" else "No break"


def table(scenarios):
    lines = []
    for group, items in groupby(scenarios, key=lambda item: item["group"]):
        lines += ["", f"### {group}", "", "| Change | What is edited | Why it matters | Answer of 7.5.1 |", "| --- | --- | --- | --- |"]
        lines += [f"| `{item['id']}` | {item['title']} | {item['why']} | {answer(item)} |" for item in items]
    return "\n".join(lines + [""])


def rendered(text, scenarios):
    before, rest = text.split(START)
    return before + START + "\n" + table(scenarios) + "\n" + END + rest.split(END)[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    readme = LAB / "README.md"
    text = readme.read_text(encoding="utf-8")
    expected = rendered(text, json.loads((LAB / "scenarios.json").read_text(encoding="utf-8")))
    if options.check:
        if text != expected:
            raise SystemExit("The table is outdated. Run: python suite-support/update_contract_lab.py")
        print("contract-lab table: PASS")
    else:
        readme.write_text(expected, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
