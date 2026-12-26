#!/usr/bin/env python3
"""Contract lab: make one change, read the answer of ArchVerity, take the change back.

  python lab.py list [text]        the changes and the expected answers
  python lab.py apply <change>     make the change in the working tree
  python lab.py reset              put the working tree back (your edits go to a Git stash)
  python lab.py verify [text]      make every change in turn and compare the answers of the running IDE
  python lab.py branches           one Git branch per change, for Review a Branch

Needs Python 3.10+ and Git, no packages.
"""

import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCENARIOS = json.loads((ROOT / "scenarios.json").read_text(encoding="utf-8"))
ANSWERS = {
    "BREAKING": "Breaking",
    "UNKNOWN": "Needs review",
    "REVIEW REQUIRED": "No break",
    "NO PROVEN BREAKING CHANGE": "No break",
    "NO CONTRACT CHANGES": "No contract change",
}
# A project whose libraries are still downloading has no Kafka producer in the graph, so this change looks harmless.
CANARY = "breaks/kafka-topic"


class LabError(Exception):
    """A problem the user can solve; printed without a stack trace."""


def git(*arguments):
    result = subprocess.run(["git", "-c", "commit.gpgSign=false", "-c", "core.hooksPath=.git/no-demo-hooks",
                             "-c", "user.name=ArchVerity Demo Fixture", "-c", "user.email=demo@invalid.example",
                             *arguments], cwd=ROOT,
                            capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise LabError(result.stderr.strip() or "git " + " ".join(arguments) + " failed")
    return result.stdout.strip()


def find(name):
    matches = [item for item in SCENARIOS if item["id"] == name] or [item for item in SCENARIOS if name in item["id"]]
    if len(matches) != 1:
        names = ", ".join(item["id"] for item in matches) or "none, see: python lab.py list"
        raise LabError(f"'{name}' must name one change. Matches: {names}")
    return matches[0]


def edited(scenario, root=ROOT):
    """The new content of every file of a change; None deletes the file."""
    files = {}
    for edit in scenario["edits"]:
        path = root / edit["file"]
        if edit.get("delete"):
            if not path.is_file():
                raise LabError(f"{edit['file']} is missing")
            files[path] = None
        elif "create" in edit:
            if path.exists():
                raise LabError(f"{edit['file']} already exists")
            files[path] = edit["create"].encode("utf-8")
        else:
            data = files.get(path) or path.read_bytes()
            newline = b"\r\n" if b"\r\n" in data else b"\n"
            before = edit["find"].encode("utf-8").replace(b"\n", newline)
            if data.count(before) != 1:
                raise LabError(f"{edit['file']} is not in its original state. Run: python lab.py reset")
            files[path] = data.replace(before, edit["replace"].encode("utf-8").replace(b"\n", newline))
    return files


def write(files):
    for path, data in files.items():
        if data is None:
            path.unlink(missing_ok=True)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


def require_clean():
    if git("status", "--porcelain"):
        raise LabError("The working tree has changes. Run: python lab.py reset")


def expected(scenario):
    expect = scenario["expect"]
    text = ANSWERS[expect["decision"]]
    if expect.get("consumers"):
        text += ": " + ", ".join(expect["consumers"])
    if expect.get("rollout") == "NO_ORDER":
        text += ", and no deploy order is safe"
    if expect.get("notes"):
        text += ". Note: " + ", ".join(expect["notes"])
    return text


def show(text):
    group = None
    for scenario in SCENARIOS:
        if text and text.lower() not in (scenario["id"] + scenario["group"]).lower():
            continue
        if scenario["group"] != group:
            group = scenario["group"]
            print(f"\n{group}")
        print(f"  {scenario['id']:34}{expected(scenario)}")


def apply(name):
    scenario = find(name)
    require_clean()
    write(edited(scenario))
    print(f"{scenario['id']}: {scenario['title'].replace('`', '')}")
    print(f"Why it matters: {scenario['why'].replace('`', '')}")
    print(f"Expected answer: {expected(scenario)}")
    print("Look at Check > My Changes. If it still shows the previous answer: File > Reload All from Disk")
    print("Take it back: python lab.py reset")


def reset():
    if not git("status", "--porcelain"):
        print("Nothing to take back.")
        return
    git("stash", "push", "--include-untracked", "--quiet", "--message", "contract-lab")
    print("The project is back in its original state. Your edits are in: git stash list")


def branches():
    require_clean()
    existing = set(git("branch", "--format=%(refname:short)").splitlines())
    start = git("branch", "--show-current")
    created = 0
    for scenario in SCENARIOS:
        if scenario["id"] in existing:
            continue
        files = edited(scenario)
        git("switch", "--quiet", "--create", scenario["id"], start)
        try:
            write(files)
            git("add", "--all")
            git("commit", "--quiet", "--message", scenario["title"].replace("`", ""))
        finally:
            git("switch", "--quiet", start)
        created += 1
    print(f"{created} branches created, {len(SCENARIOS)} in total. The current branch is {start}.")


class Ide:
    """A minimal client of IDEA's MCP server; ArchVerity answers through it."""

    def __init__(self, port):
        self.url, self.session, self.number = f"http://127.0.0.1:{port}/stream", None, 0
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "contract-lab", "version": "1"}})
        except (urllib.error.URLError, OSError) as error:
            raise LabError(f"No MCP server at {self.url} ({error}). In IDEA open Settings > Tools > MCP Server, "
                           "enable it and pass its port with --port") from None
        self.request("notifications/initialized", {}, notify=True)
        tools = {tool["name"] for tool in self.request("tools/list", {}).get("tools", [])}
        missing = {"archverity_check_change", "archverity_findings"} - tools
        if missing:
            raise LabError(f"The IDE does not offer {', '.join(sorted(missing))}. ArchVerity needs an active Trial or Pro")

    def request(self, method, params, notify=False):
        message = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            self.number += 1
            message["id"] = self.number
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                   "IJ_MCP_SERVER_PROJECT_PATH": str(ROOT)}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        with self.opener.open(urllib.request.Request(self.url, json.dumps(message).encode(), headers), timeout=180) as reply:
            self.session = reply.headers.get("Mcp-Session-Id") or self.session
            body = reply.read().decode("utf-8")
        if notify:
            return {}
        lines = [line[5:] for line in body.splitlines() if line.startswith("data:")] or [body]
        for line in lines:
            answer = json.loads(line)
            if answer.get("id") == self.number:
                if "error" in answer:
                    raise LabError(f"{method}: {answer['error'].get('message')}")
                return answer.get("result", {})
        raise LabError(f"{method}: the IDE sent no answer")

    def tool(self, name, **arguments):
        result = self.request("tools/call", {"name": name, "arguments": {"project_root": str(ROOT), **arguments}})
        text = "\n".join(part.get("text", "") for part in result.get("content", []))
        try:
            return json.loads(text)
        except ValueError:
            raise LabError(f"{name}: {text[:300]}") from None

    def answer(self):
        check = self.tool("archverity_check_change", base_revision="HEAD")
        findings = self.tool("archverity_findings", limit=100).get("findings", [])
        named = check.get("breaking") or (check.get("unproven", []) if check.get("decision") == "UNKNOWN" else [])
        rules = {item["ruleId"] for item in findings} | {item.get("ruleId") for item in check.get("worthALook", [])}
        rules |= {rule for item in check.get("breaking", []) for rule in item.get("trace", {}).get("rules", [])}
        return {
            "decision": check.get("decision"),
            "consumers": sorted({item["consumerService"] for item in named if item.get("consumerService")}),
            "rollout": check.get("rollout", {}).get("decision"),
            "notes": sorted(rules - {None}),
        }


def differences(scenario, actual):
    expect, found = scenario["expect"], []
    if actual["decision"] != expect["decision"]:
        found.append(f"answer {ANSWERS.get(actual['decision'], actual['decision'])}")
    if "consumers" in expect and expect["consumers"] != actual["consumers"]:
        found.append(f"consumers {', '.join(actual['consumers']) or 'none'}")
    if expect.get("rollout") and expect["rollout"] != actual["rollout"]:
        found.append(f"deploy order {actual['rollout']}")
    missing = set(expect.get("rules", []) + expect.get("notes", [])) - set(actual["notes"])
    if missing:
        found.append(f"no {', '.join(sorted(missing))}")
    return found


def verify(text, port, report):
    require_clean()
    chosen = [item for item in SCENARIOS if not text or text.lower() in (item["id"] + item["group"]).lower()]
    if not chosen:
        raise LabError(f"No change matches '{text}'")
    ide = Ide(port)
    start = ide.answer()
    if start["decision"] != "NO CONTRACT CHANGES" or start["notes"]:
        raise LabError(f"The unchanged project must have no findings, the IDE reports {start}. "
                       "Wait until the Gradle import and indexing finish")

    def check(scenario):
        files = edited(scenario)
        original = {path: path.read_bytes() if path.is_file() else None for path in files}
        try:
            write(files)
            return ide.answer()
        finally:
            write(original)

    canary = next(item for item in SCENARIOS if item["id"] == CANARY)
    if differences(canary, check(canary)):
        raise LabError("IDEA does not see the libraries of the project yet, so its answers would be wrong. Run "
                       "'gradlew classes' in the project folder, then Reload All Gradle Projects in the Gradle tool window")
    results, started = [], time.monotonic()
    for scenario in chosen:
        actual = check(scenario)
        wrong = differences(scenario, actual)
        results.append({"change": scenario["id"], "matches": not wrong, "actual": actual})
        print(f"{'ok  ' if not wrong else 'DIFF'} {scenario['id']:34}{expected(scenario)}", flush=True)
        for line in wrong:
            print(f"       got: {line}")
    passed = sum(item["matches"] for item in results)
    print(f"\n{passed} of {len(results)} answers match, {time.monotonic() - started:.0f} s")
    if git("status", "--porcelain"):
        raise LabError("The working tree is not clean after the run")
    if report:
        Path(report).write_text(json.dumps({"passed": passed, "total": len(results), "results": results}, indent=2) + "\n",
                                encoding="utf-8", newline="\n")
    return passed == len(results)


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list").add_argument("text", nargs="?", default="")
    commands.add_parser("apply").add_argument("change")
    commands.add_parser("reset")
    commands.add_parser("branches")
    check = commands.add_parser("verify")
    check.add_argument("text", nargs="?", default="")
    check.add_argument("--port", type=int, default=64342, help="port of IDEA's MCP server (default 64342)")
    check.add_argument("--report", help="write the answers to this JSON file, outside the project")
    options = parser.parse_args(arguments)
    try:
        if options.command == "list":
            show(options.text)
        elif options.command == "apply":
            apply(options.change)
        elif options.command == "reset":
            reset()
        elif options.command == "branches":
            branches()
        else:
            return 0 if verify(options.text, options.port, options.report) else 1
    except LabError as error:
        print(f"lab: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
