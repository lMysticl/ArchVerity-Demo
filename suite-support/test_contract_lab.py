import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from prepare_project import ROOT, prepare
from update_contract_lab import LAB, rendered

ANSWER_BY_PREFIX = {
    "breaks": {"BREAKING"},
    "review": {"UNKNOWN"},
    "passes": {"NO PROVEN BREAKING CHANGE", "NO CONTRACT CHANGES"},
    "rollout": {"REVIEW REQUIRED"},
    "look": {"NO CONTRACT CHANGES", "NO PROVEN BREAKING CHANGE", "UNKNOWN"},
}


def load(project):
    specification = importlib.util.spec_from_file_location(f"lab_{abs(hash(str(project)))}", project / "lab.py")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class FakeIde(BaseHTTPRequestHandler):
    """Answers like the plugin: recognises the change by the content of the files."""

    states = ()
    libraries = True
    wrong = ()

    def log_message(self, *arguments):
        pass

    def current(self):
        # One change can contain the files of another, so the largest match wins.
        matches = [(len(files), index, scenario) for index, (scenario, files) in enumerate(self.states)
                   if all((path.read_bytes() if path.is_file() else None) == data for path, data in files.items())]
        return max(matches)[2] if matches else None

    def answer(self, tool):
        scenario = self.current()
        if scenario is None or not self.libraries:
            return {"findings": []} if tool == "archverity_findings" else {"decision": "NO CONTRACT CHANGES"}
        expect = scenario["expect"]
        if tool == "archverity_findings":
            return {"findings": [{"ruleId": rule} for rule in expect.get("rules", []) + expect.get("notes", [])]}
        decision = "NO CONTRACT CHANGES" if scenario["id"] in self.wrong else expect["decision"]
        named = [{"consumerService": name} for name in expect.get("consumers", [])]
        return {"decision": decision, "breaking": named if decision == "BREAKING" else [],
                "unproven": named if decision == "UNKNOWN" else [], "rollout": {"decision": expect.get("rollout", "ORDER")}}

    def do_POST(self):
        message = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if message["method"] == "tools/list":
            result = {"tools": [{"name": "archverity_check_change"}, {"name": "archverity_findings"}]}
        elif message["method"] == "tools/call":
            result = {"content": [{"type": "text", "text": json.dumps(self.answer(message["params"]["name"]))}]}
        else:
            result = {}
        body = f"data: {json.dumps({'jsonrpc': '2.0', 'id': message.get('id'), 'result': result})}\n\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class ContractLabTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.result = prepare("contract-lab", Path(cls.folder.name) / "lab")
        cls.project = Path(cls.result["project"])
        cls.lab = load(cls.project)

    def run_lab(self, *arguments):
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            code = self.lab.main(list(arguments))
        return code, output.getvalue(), errors.getvalue()

    def verify(self, *arguments, libraries=True, wrong=()):
        handler = type("Handler", (FakeIde,), {
            "states": [(item, self.lab.edited(item)) for item in self.lab.SCENARIOS], "libraries": libraries, "wrong": wrong})
        server = HTTPServer(("127.0.0.1", 0), handler)
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            return self.run_lab("verify", *arguments, "--port", str(server.server_port))
        finally:
            server.shutdown()

    def clean(self):
        return self.lab.git("status", "--porcelain") == ""

    def test_the_name_of_a_change_states_the_answer(self):
        names = [item["id"] for item in self.lab.SCENARIOS]
        self.assertEqual(len(names), len(set(names)))
        for item in self.lab.SCENARIOS:
            with self.subTest(change=item["id"]):
                expect, prefix = item["expect"], item["id"].split("/")[0]
                self.assertIn(expect["decision"], ANSWER_BY_PREFIX[prefix])
                self.assertEqual(prefix in ("breaks", "review"), bool(expect.get("consumers")))
                self.assertEqual(prefix == "look", bool(expect.get("notes")))
                self.assertNotIn("|", item["title"] + item["why"])

    def test_every_change_applies_and_has_its_branch(self):
        self.assertEqual(len(self.lab.SCENARIOS), self.result["branches"])
        for item in self.lab.SCENARIOS:
            with self.subTest(change=item["id"]):
                changed = self.lab.git("diff", "--name-only", "main", item["id"]).splitlines()
                self.assertEqual(sorted({edit["file"] for edit in item["edits"]}), changed)
                self.assertEqual("1", self.lab.git("rev-list", "--count", f"main..{item['id']}"))

    def test_apply_and_reset_keep_the_edits_in_a_stash(self):
        code, output, _ = self.run_lab("apply", "breaks/db-not-null")
        self.assertEqual(0, code)
        self.assertIn("Breaking: payment-service", output)
        self.assertFalse(self.clean())
        code, _, errors = self.run_lab("apply", "breaks/http-route")
        self.assertEqual(2, code)
        self.assertIn("lab.py reset", errors)
        self.assertEqual(0, self.run_lab("reset")[0])
        self.assertTrue(self.clean())
        self.assertIn("V2__channel.sql", self.lab.git("stash", "show", "--include-untracked", "--name-only"))
        self.assertIn("Nothing", self.run_lab("reset")[1])

    def test_an_ambiguous_or_unknown_name_is_explained(self):
        self.assertIn("passes/http-route-expand", self.run_lab("apply", "http-route")[2])
        self.assertIn("lab.py list", self.run_lab("apply", "missing")[2])

    def test_verify_accepts_the_known_answers_and_restores_the_files(self):
        code, output, errors = self.verify()
        self.assertEqual((0, ""), (code, errors), [line for line in output.splitlines() if not line.startswith("ok")])
        self.assertIn(f"{len(self.lab.SCENARIOS)} of {len(self.lab.SCENARIOS)} answers match", output)
        self.assertTrue(self.clean())

    def test_verify_reports_a_different_answer(self):
        code, output, _ = self.verify("grpc", wrong=("breaks/grpc-streaming",))
        self.assertEqual(1, code)
        self.assertIn("DIFF breaks/grpc-streaming", output)
        self.assertIn("answer No contract change", output)
        self.assertTrue(self.clean())

    def test_verify_stops_while_the_ide_does_not_see_the_libraries(self):
        code, output, errors = self.verify(libraries=False)
        self.assertEqual((2, ""), (code, output))
        self.assertIn("gradlew classes", errors)
        self.assertTrue(self.clean())

    def test_verify_without_an_ide_names_the_setting(self):
        code, _, errors = self.run_lab("verify", "--port", "9")
        self.assertEqual(2, code)
        self.assertIn("MCP Server", errors)

    def test_windows_line_endings_are_kept(self):
        source = self.project / "payment-service/src/main/java/shop/payments/PaymentStatus.java"
        original = source.read_bytes()
        try:
            source.write_bytes(original.replace(b"\n", b"\r\n"))
            changed = self.lab.edited(self.lab.find("breaks/http-enum-value"))[source]
            self.assertEqual(changed.count(b"\n"), changed.count(b"\r\n"))
            self.assertIn(b"DECLINED,\r\n    REFUNDED\r\n", changed)
        finally:
            source.write_bytes(original)

    def test_the_guide_lists_exactly_the_shipped_changes(self):
        text = (LAB / "README.md").read_text(encoding="utf-8")
        self.assertEqual(rendered(text, json.loads((LAB / "scenarios.json").read_text(encoding="utf-8"))), text)
        self.assertIn(f"{len(self.lab.SCENARIOS)} changes with known answers", text)

    def test_the_prepared_guide_shows_its_picture_and_links(self):
        text = (self.project / "README.md").read_text(encoding="utf-8")
        self.assertIn("](https://raw.githubusercontent.com/lMysticl/ArchVerity-Demo/main/docs/media/7.4.0/figures/contract-lab.png)", text)
        self.assertIn("](https://github.com/lMysticl/ArchVerity-Demo/blob/main/docs/evidence/release-7.4.0-20261223/README.md#contract-lab)", text)
        self.assertNotIn("](../../", text)

    def test_the_runner_starts_as_a_script(self):
        result = subprocess.run([sys.executable, "-B", "lab.py", "list", "kafka"], cwd=self.project, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("breaks/kafka-topic", result.stdout)
        self.assertTrue((ROOT / "projects/contract-lab/.archflow.yml").is_file())


if __name__ == "__main__":
    unittest.main()
