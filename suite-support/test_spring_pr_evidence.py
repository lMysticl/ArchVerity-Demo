import re
import sys
import tempfile
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "projects/spring-pr-evidence"
sys.path.insert(0, str(LAB))
from materialize import git, make
from verify_spring_pr_result import status

BASE, HEAD, PEER = ("a" * 40, "b" * 40, "c" * 40)

def report():
    return {"analysisMode": "FRESH_ANALYSIS", "producer": "IntelliJ PSI",
            "base": {"provenance": {"commit": BASE}},
            "head": {"provenance": {"commit": HEAD}},
            "gate": {"baseIdentity": BASE, "headIdentity": HEAD, "complete": True, "passed": True, "status": "PASS",
                     "reviewReasons": [], "baseIncompleteReasons": [], "violations": [],
                     "headSnapshotGate": {"passed": True, "incompleteReasons": [], "violations": []}}}

class Acceptance(unittest.TestCase):
    def check(self, r, peer=PEER):
        return status(r, BASE, HEAD, PEER, peer)[0]

    def test_positive(self):
        self.assertEqual("PASS", self.check(report()))

    def test_break(self):
        r = report()
        r["gate"].update(status="FAIL", passed=False, violations=[{"verdict": "BREAKING"}])
        self.assertEqual("FAIL", self.check(r))

    def test_wrapper_failure_from_incomplete_base_or_head_is_not_checked(self):
        for which in ("base", "head"):
            with self.subTest(which=which):
                r = report()
                r["gate"].update(status="FAIL", passed=False)
                if which == "base":
                    r["gate"]["baseIncompleteReasons"] = ["snapshot is partial"]
                else:
                    r["gate"]["headSnapshotGate"].update(passed=False, incompleteReasons=["snapshot is partial"])
                self.assertEqual("NOT CHECKED", self.check(r))

    def test_completed_head_policy_violation_fails(self):
        r = report()
        r["gate"].update(status="FAIL", passed=False)
        r["gate"]["headSnapshotGate"].update(passed=False, violations=[{"severity": "ERROR"}])
        self.assertEqual("FAIL", self.check(r))

    def test_incomplete_evidence_remains_closed_even_if_a_violation_exists(self):
        r = report()
        r["gate"].update(status="FAIL", passed=False, complete=False, violations=[{"verdict": "UNKNOWN"}])
        self.assertEqual("NOT CHECKED", self.check(r))

    def test_missing_or_mismatched_peer(self):
        for peer in (None, "d" * 40):
            self.assertEqual("NOT CHECKED", self.check(report(), peer))

    def test_stale_and_unbound(self):
        r = report()
        r["analysisMode"] = "EXISTING_REPORT"
        self.assertEqual("NOT CHECKED", self.check(r))
        r = report()
        r["head"]["provenance"]["commit"] = BASE
        self.assertEqual("NOT CHECKED", self.check(r))
        r = report()
        r["gate"]["headIdentity"] = BASE
        self.assertEqual("NOT CHECKED", self.check(r))

    def test_partial_and_review(self):
        for override in ({"complete": False}, {"status": "REVIEW_REQUIRED"}, {"passed": False}):
            r = report()
            r["gate"].update(override)
            self.assertEqual("NOT CHECKED", self.check(r))

class SpringRepositoryFixture(unittest.TestCase):
    def test_two_repositories_and_three_provider_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "example"
            ids = make(root)
            provider, consumer = root / "payments", root / "orders"
            self.assertNotEqual(git(provider, "rev-parse", "--show-toplevel"),
                                git(consumer, "rev-parse", "--show-toplevel"))
            self.assertEqual(ids["provider_base"], git(provider, "rev-parse", "baseline"))
            self.assertEqual(ids["provider_breaking"], git(provider, "rev-parse", "breaking"))
            self.assertEqual(ids["provider_compatible"], git(provider, "rev-parse", "compatible"))
            git(provider, "switch", "breaking")
            self.assertEqual(ids["provider_breaking"], git(provider, "rev-parse", "HEAD"))
            git(provider, "switch", "compatible")
            self.assertEqual(ids["provider_compatible"], git(provider, "rev-parse", "HEAD"))
            endpoint = "src/main/java/demo/PaymentController.java"
            old = git(provider, "show", f"{ids['provider_base']}:{endpoint}")
            broken = git(provider, "show", f"{ids['provider_breaking']}:{endpoint}")
            compatible = git(provider, "show", f"{ids['provider_compatible']}:{endpoint}")
            for code, post, put in ((old, True, False), (broken, False, True), (compatible, True, True)):
                self.assertEqual(post, '@PostMapping("/payments")' in code)
                self.assertEqual(put, '@PutMapping("/payments")' in code)
            old_call = git(consumer, "show", f"{ids['orders_peer']}:src/main/java/demo/OrdersClient.java")
            self.assertIn('payments.post().uri("/payments")', old_call.splitlines()[5])
            self.assertEqual(ids['orders_peer'], git(consumer, "rev-parse", "HEAD"))
            with self.assertRaises(FileExistsError):
                make(root)

    def test_the_provider_owns_the_address_the_consumer_calls(self):
        # Without server.port and the alias ArchVerity 7.4.0 found 2 services and 0 links in this lab.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "example"
            make(root)
            client = (root / "orders/src/main/java/demo/OrdersClient.java").read_text(encoding="utf-8")
            port = re.search(r'RestClient\.create\("http://localhost:(\d+)"\)', client)[1]
            for branch in ("baseline", "breaking", "compatible"):
                config = git(root / "payments", "show", f"{branch}:src/main/resources/application.properties")
                self.assertIn(f"server.port={port}", config.splitlines())
            self.assertIn(f'aliases: ["localhost:{port}"]', (root / ".archflow.yml").read_text(encoding="utf-8"))
            for module in ("orders", "payments"):
                self.assertIn(f"<module>{module}</module>", (root / "pom.xml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
