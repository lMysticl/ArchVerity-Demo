"""Report-only acceptance check; consume a trusted same-job analyze-impact result."""
import argparse
import json
import re
import sys
from pathlib import Path

COMMIT = re.compile(r"[0-9a-f]{40}")

def status(result, base, head, peer_expected, peer_observed):
    if not all(isinstance(x, str) and COMMIT.fullmatch(x) for x in (base, head, peer_expected)):
        return "NOT CHECKED", "Expected immutable Git identities required"
    if peer_observed != peer_expected:
        return "NOT CHECKED", "Consumer revision missing or mismatched"
    if not isinstance(result, dict) or result.get("analysisMode") != "FRESH_ANALYSIS" or result.get("producer") != "IntelliJ PSI":
        return "NOT CHECKED", "No fresh IntelliJ analysis; saved report is evidence only"
    for label, expected in (("base", base), ("head", head)):
        artifact = result.get(label)
        provenance = artifact.get("provenance") if isinstance(artifact, dict) else None
        if not isinstance(provenance, dict) or provenance.get("commit") != expected:
            return "NOT CHECKED", f"{label} commit missing or mismatched"
    gate = result.get("gate")
    if not isinstance(gate, dict) or gate.get("baseIdentity") != base or gate.get("headIdentity") != head:
        return "NOT CHECKED", "Unbound report identities"
    head_gate = gate.get("headSnapshotGate")
    if (gate.get("complete") is not True or not isinstance(head_gate, dict)
            or gate.get("baseIncompleteReasons") != [] or head_gate.get("incompleteReasons") != []
            or gate.get("reviewReasons") != []):
        return "NOT CHECKED", "Incomplete or unresolved analysis; inspect base, head and impact evidence"
    violations, head_violations = gate.get("violations"), head_gate.get("violations")
    if not isinstance(violations, list) or not isinstance(head_violations, list):
        return "NOT CHECKED", "Missing policy evidence"
    if gate.get("status") == "FAIL" and gate.get("passed") is False and (violations or head_violations):
        return "FAIL", "Completed analysis found a policy violation; inspect impact and head violations"
    if (gate.get("status") != "PASS" or gate.get("passed") is not True or head_gate.get("passed") is not True
            or violations or head_violations):
        return "NOT CHECKED", "Missing or inconsistent policy decision"
    return "PASS", "Fresh complete analysis with expected source and separately verified consumer revision"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("result", type=Path)
    p.add_argument("--base", required=True)
    p.add_argument("--head", required=True)
    p.add_argument("--peer-expected", required=True)
    p.add_argument("--peer-observed", help="Set from CI's verified consumer checkout and import scope, not a PR string")
    a = p.parse_args()
    try:
        result = json.loads(a.result.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        result = None
    label, reason = status(result, a.base, a.head, a.peer_expected, a.peer_observed)
    print(json.dumps({"result": label, "reason": reason}))
    return {"PASS": 0, "FAIL": 1, "NOT CHECKED": 2}[label]

if __name__ == "__main__":
    sys.exit(main())
